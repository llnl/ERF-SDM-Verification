"""! @file reduction.py
@brief Reducing the output of one run to the metrics of its case.

Each case directory holds reduce.py with a function reduce(run_dir, log_path) (the run
directory and the screen output of the run) that returns a dictionary from metric name to a
NumPy array (0-d for a scalar, 1-d for a profile, a time series or a spectrum). A curve metric
comes with its coordinate under the key named in its case.yaml entry (for example z for a
profile). This module loads that function, adds the workflow's own entries from the screen
output (SDM time per step, peak memory), checks the result against case.yaml, and writes one
.npz file per run. It also holds the readers that the case reducers share.
"""

import importlib.util
import re
from pathlib import Path

import numpy as np

from .config import loadCase
from .logScan import scanLog

## Prefix of the profiler regions counted as SDM time, unless a case names its own.
SDM_REGION_PREFIXES = ("SuperDroplet",)

## Prefix of the entries that the workflow adds; case metrics may not use it.
WORKFLOW_PREFIX = "_"


def loadCaseModule(case_dir, name):
  """! @brief A Python module of a case directory.
  @param case_dir case directory
  @param name module name (reduce or plot)
  @return the module
  """
  path = Path(case_dir) / f"{name}.py"
  if not path.is_file():
    raise FileNotFoundError(f"{path}: the case has no {name}.py")
  spec = importlib.util.spec_from_file_location(f"{name}_{Path(case_dir).name}", path)
  module = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(module)
  return module


def loadReducer(case_dir):
  """! @brief The reduce function of a case.
  @param case_dir case directory
  @return the function reduce(run_dir, log_path)
  """
  return loadCaseModule(case_dir, "reduce").reduce


def stepCount(log_path):
  """! @brief Number of coarse time steps in the screen output.
  @param log_path log file
  @return count of "Coarse STEP" lines
  """
  pattern = re.compile(r"Coarse STEP\s+\d+\s+ends")
  with Path(log_path).open(errors="replace") as handle:
    return sum(1 for line in handle if pattern.search(line))


def workflowEntries(log_path, prefixes=SDM_REGION_PREFIXES):
  """! @brief SDM time per step and peak memory from the screen output.
  @param log_path log file
  @param prefixes profiler-region prefixes counted as SDM time
  @return dictionary of 0-d arrays
  """
  summary = scanLog(log_path)
  entries = {}
  steps = stepCount(log_path)
  sdm_time = sum(t for name, t in summary.region_times.items() if name.startswith(tuple(prefixes)))
  if steps > 0 and sdm_time > 0:
    entries["_sdm_seconds_per_step"] = np.array(sdm_time / steps)
  if summary.memory_mb:
    entries["_peak_memory_mb"] = np.array(max(summary.memory_mb.values()))
  return entries


def reduceRun(case_dir, run_dir, log_path, out_path):
  """! @brief Reduce one run and write its metrics.
  @param case_dir case directory
  @param run_dir run directory
  @param log_path screen-output file of the run
  @param out_path .npz file to write
  @return dictionary written
  """
  case = loadCase(case_dir)
  metrics = loadReducer(case_dir)(Path(run_dir), Path(log_path))
  expected = {m.name for m in case.metrics}
  bad = [k for k in metrics if k.startswith(WORKFLOW_PREFIX)]
  if bad:
    raise ValueError(f"{case.name}: metric names may not start with {WORKFLOW_PREFIX}: {bad}")
  missing = sorted(expected - set(metrics))
  if missing:
    raise ValueError(f"{case.name}: the reducer returned no {', '.join(missing)}")
  out = {k: np.asarray(v, dtype=float) for k, v in metrics.items()}
  out.update(workflowEntries(log_path, case.extra.get("timing_regions", SDM_REGION_PREFIXES)))
  Path(out_path).parent.mkdir(parents=True, exist_ok=True)
  np.savez(out_path, **out)
  return out


def loadMetrics(path):
  """! @brief Read the metrics of one run.
  @param path .npz file
  @return dictionary from name to array
  """
  with np.load(path, allow_pickle=False) as data:
    return {k: data[k] for k in data.files}


def plotfiles(run_dir, prefix="plt"):
  """! @brief The plotfiles of a run, ordered by step.
  @param run_dir run directory
  @param prefix plotfile prefix
  @return list of Paths
  """
  found = [p for p in Path(run_dir).glob(f"{prefix}*") if p.is_dir() and p.name[len(prefix) :].isdigit()]
  return sorted(found, key=lambda p: int(p.name[len(prefix) :]))


def readPlotfile(path, fields):
  """! @brief Read fields of a plotfile on the coarsest level as arrays (x, y, z).
  @param path plotfile directory
  @param fields field names as ERF writes them
  @return (dictionary from field name to array, dictionary of cell-centre coordinates x, y, z,
          simulation time)
  """
  import yt

  yt.set_log_level(50)
  dataset = yt.load(str(path))
  grid = dataset.covering_grid(0, left_edge=dataset.domain_left_edge, dims=dataset.domain_dimensions)
  data = {f: np.asarray(grid["boxlib", f]) for f in fields}
  left = np.asarray(dataset.domain_left_edge)
  width = np.asarray(dataset.domain_width)
  dims = np.asarray(dataset.domain_dimensions)
  coords = {axis: left[i] + (np.arange(dims[i]) + 0.5) * width[i] / dims[i] for i, axis in enumerate("xyz")}
  return data, coords, float(dataset.current_time)


def plotfileTime(path):
  """! @brief Simulation time of a plotfile, from its Header (no data read).
  @param path plotfile directory
  @return time in s
  """
  lines = (path / "Header").read_text().split("\n")
  count = int(lines[1])
  return float(lines[3 + count])


def readParticles(path, fields, name="super_droplets_moisture"):
  """! @brief Attributes of the super-droplets of a plotfile (particles.disable_plt = false).
  @param path plotfile directory
  @param fields attribute names as ERF writes them (for example particle_species_mass_ice)
  @param name particle container name
  @return dictionary from attribute name to array, one value per super-droplet
  """
  import yt

  yt.set_log_level(50)
  data = yt.load(str(path)).all_data()
  return {f: np.asarray(data[name, f]) for f in fields}


def horizontalMean(field):
  """! @brief Mean over x and y of a field (x, y, z).
  @param field array (x, y, z)
  @return profile over z
  """
  return np.asarray(field).mean(axis=(0, 1))


def columnIntegral(density, mixing_ratio, z):
  """! @brief Horizontal mean of the column integral of density times a mixing ratio.
  @param density air density, array (x, y, z), kg m-3
  @param mixing_ratio mixing ratio, array (x, y, z), kg kg-1
  @param z cell-centre heights, uniform spacing, m
  @return water path, kg m-2
  """
  dz = float(z[1] - z[0]) if len(z) > 1 else 1.0
  return float((np.asarray(density) * np.asarray(mixing_ratio)).sum(axis=2).mean() * dz)


def readTable(path, columns=None):
  """! @brief Read a whitespace-separated numeric table (comment lines start with #).
  @param path text file
  @param columns column indices to keep, or None for all
  @return 2-d array (rows, columns)
  """
  table = np.atleast_2d(np.loadtxt(path, comments="#"))
  return table if columns is None else table[:, columns]


def inputValues(path, key):
  """! @brief Values of one key of an ERF input deck, as numbers; of a key given twice the last, as AMReX takes it.
  @param path input deck
  @param key parameter name
  @return list of floats
  """
  values = None
  for line in Path(path).read_text().splitlines():
    words = line.split("#", 1)[0].split("=")
    if len(words) == 2 and words[0].strip() == key:
      values = [float(v) for v in words[1].split()]
  if values is None:
    raise KeyError(f"{path}: no {key}")
  return values


def coalescenceBoxCount(inputs_path):
  """! @brief Number of SDM coalescence boxes in the domain of an input deck.
  @param inputs_path ERF input deck
  @return count
  """
  cells = inputValues(inputs_path, "amr.n_cell")
  box = inputValues(inputs_path, "super_droplets_moisture.coalescence_bin_size")
  return int(np.prod([c // b for c, b in zip(cells, box, strict=True)]))


def spectrumFile(run_dir, step, name="super_droplets_moisture"):
  """! @brief The mass-density spectrum file that ERF wrote at one step.
  @param run_dir run directory
  @param step time step
  @param name name of the super-droplet species
  @return Path
  """
  files = [p for p in Path(run_dir).glob(f"{name}_g_lnR_*.txt") if int(p.stem.rsplit("_", 1)[1]) == step]
  if len(files) != 1:
    raise FileNotFoundError(f"{run_dir}: no spectrum of step {step}")
  return files[0]


def readSpectrum(path, radius_um, boxes=1):
  """! @brief Mass density per unit ln R of one coalescence box, g m-3, on a radius grid.

  ERF sums the kernel estimate over all super-droplets and divides by the volume of one
  coalescence box (columns: R in m, then g in kg m-3), so the box mean is g divided by the
  number of boxes. Radii outside the file's range get 0.
  @param path spectrum file
  @param radius_um radius grid, um
  @param boxes number of coalescence boxes
  @return array over radius_um
  """
  table = np.loadtxt(path)
  ln_r = np.log(table[:, 0] * 1.0e6)
  return np.interp(np.log(radius_um), ln_r, table[:, 1] * 1.0e3 / boxes, left=0.0, right=0.0)


def coalescenceBoxMetrics(run_dir, steps, radius_um, name="super_droplets_moisture"):
  """! @brief Spectra and number and mass ratios of a run of well-mixed coalescence boxes.

  The run writes the spectra and plotfiles (with the number and mass density fields of the
  super-droplet species) at step 0 and at each step of steps.
  @param run_dir run directory (holds the input deck "inputs")
  @param steps dictionary from time in s to time step
  @param radius_um radius grid of the spectra, um
  @param name name of the super-droplet species
  @return dictionary: radius_um, and per time t: g_{t} (g m-3 per unit ln R),
          number_ratio_{t} and mass_ratio_{t} (domain means relative to step 0)
  """
  run_dir = Path(run_dir)
  boxes = coalescenceBoxCount(run_dir / "inputs")
  fields = [f"{name}_number_density", f"{name}_mass_density"]
  found = {int(p.name[3:]): p for p in plotfiles(run_dir)}
  missing = sorted({0, *steps.values()} - set(found))
  if missing:
    raise FileNotFoundError(f"{run_dir}: no plotfiles of steps {missing}")

  def means(step):
    """! @brief Domain means of the number and mass densities at one step."""
    data, _, _ = readPlotfile(found[step], fields)
    return [float(data[f].mean()) for f in fields]

  number0, mass0 = means(0)
  metrics = {"radius_um": np.asarray(radius_um)}
  for time, step in steps.items():
    metrics[f"g_{time}"] = readSpectrum(spectrumFile(run_dir, step, name), radius_um, boxes)
    number, mass = means(step)
    metrics[f"number_ratio_{time}"] = np.array(number / number0)
    metrics[f"mass_ratio_{time}"] = np.array(mass / mass0)
  return metrics


def diagnosticSeries(log_path, label, column=2):
  """! @brief One column of a per-step SDM diagnostic line, in the order printed.

  The SDM diagnostics print lines "{label}: min, max, avg" (for example "ice", "H2O",
  "terminal velocity [m/s]") at every diagnostics interval.
  @param log_path screen output of the run
  @param label text before the colon, without the indentation
  @param column 0 for the minimum, 1 for the maximum, 2 for the mean
  @return array, one value per print
  """
  values = []
  prefix = f"{label}:"
  with Path(log_path).open(errors="replace") as handle:
    for line in handle:
      text = line.strip()
      if text.startswith(prefix):
        values.append(float(text[len(prefix) :].split(",")[column]))
  return np.array(values)


def sweepRuns(run_dir, log_path):
  """! @brief Run directories and screen output of the points of a member of a case with a sweep.

  Each point of the sweep runs in run_dir/{point} and writes {tag}.{point}.log next to the
  member's joined screen output {tag}.log (log_path). An AMReX plotfile or checkpoint (a directory
  with a Header file), left by an earlier attempt that ran the member in run_dir itself, is no point.
  @param run_dir run directory of the member
  @param log_path joined screen output of the member, {tag}.log
  @return dictionary from point name to (run directory, screen output)
  """
  run_dir, log_path = Path(run_dir), Path(log_path)
  points = sorted(p.name for p in run_dir.iterdir() if p.is_dir() and not (p / "Header").is_file())
  return {p: (run_dir / p, log_path.with_name(f"{log_path.stem}.{p}.log")) for p in points}
