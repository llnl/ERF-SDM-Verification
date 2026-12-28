"""! @file reduction.py
@brief Reducing the output of one run to the metrics of its case.

Each case directory holds reduce.py with a function reduce(run_dir) that returns a dictionary
from metric name to a NumPy array (0-d for a scalar, 1-d for a profile, a time series or a
spectrum). A curve metric comes with its coordinate under the key named in its case.yaml entry
(for example z for a profile). This module loads that function, adds the workflow's own entries
from the screen output (SDM time per step, peak memory), checks the result against case.yaml,
and writes one .npz file per run. It also holds the readers that the case reducers share.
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


def loadReducer(case_dir):
  """! @brief The reduce function of a case.
  @param case_dir case directory
  @return the function reduce(run_dir)
  """
  path = Path(case_dir) / "reduce.py"
  if not path.is_file():
    raise FileNotFoundError(f"{path}: the case has no reducer")
  spec = importlib.util.spec_from_file_location(f"reducer_{Path(case_dir).name}", path)
  module = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(module)
  return module.reduce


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
  metrics = loadReducer(case_dir)(Path(run_dir))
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
