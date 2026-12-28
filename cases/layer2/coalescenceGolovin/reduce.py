"""! @file reduce.py
@brief Metrics of the Golovin coalescence case: mass-density spectra and number ratios.

ERF writes the mass density per unit ln R, summed over all coalescence boxes and divided by the
volume of one box (super_droplets_moisture_g_lnR_{step}.txt; columns R in m, then g in kg m-3).
The spectra are divided by the number of boxes and interpolated onto a fixed radius grid.
"""

from pathlib import Path

import numpy as np

from sdmVerify.reduction import plotfiles, readPlotfile

## Radius grid of the spectra, um.
RADIUS_UM = np.geomspace(1.0, 5000.0, 160)

## Diagnostic steps of the spectra, by time in s (dt = 0.05 s).
STEPS = {1200: 24000, 2400: 48000, 3600: 72000}

## Plotfile fields of the droplet number and mass densities.
NUMBER_FIELD = "super_droplets_moisture_number_density"
MASS_FIELD = "super_droplets_moisture_mass_density"


def inputValues(path, key):
  """! @brief Values of one key of an ERF input deck, as numbers.
  @param path input deck
  @param key parameter name
  @return list of floats
  """
  for line in Path(path).read_text().splitlines():
    words = line.split("#", 1)[0].split("=")
    if len(words) == 2 and words[0].strip() == key:
      return [float(v) for v in words[1].split()]
  raise KeyError(f"{path}: no {key}")


def boxCount(run_dir):
  """! @brief Number of coalescence boxes in the domain.
  @param run_dir run directory (holds the input deck "inputs")
  @return count
  """
  cells = inputValues(Path(run_dir) / "inputs", "amr.n_cell")
  box = inputValues(Path(run_dir) / "inputs", "super_droplets_moisture.coalescence_bin_size")
  return int(np.prod([c // b for c, b in zip(cells, box, strict=True)]))


def spectrum(path, boxes):
  """! @brief Mass density per unit ln R of one box on RADIUS_UM, g m-3.
  @param path g_lnR file of ERF
  @param boxes number of coalescence boxes
  @return array over RADIUS_UM
  """
  table = np.loadtxt(path)
  ln_r = np.log(table[:, 0] * 1.0e6)
  return np.interp(np.log(RADIUS_UM), ln_r, table[:, 1] * 1.0e3 / boxes, left=0.0, right=0.0)


def domainMeans(path):
  """! @brief Domain means of the droplet number and mass densities of one plotfile.
  @param path plotfile directory
  @return (number density m-3, mass density kg m-3)
  """
  data, _, _ = readPlotfile(path, [NUMBER_FIELD, MASS_FIELD])
  return float(data[NUMBER_FIELD].mean()), float(data[MASS_FIELD].mean())


def reduce(run_dir):
  """! @brief Metrics of one run.
  @param run_dir run directory
  @return dictionary from metric or coordinate name to array
  """
  run_dir = Path(run_dir)
  boxes = boxCount(run_dir)
  metrics = {"radius_um": RADIUS_UM}
  for time, step in STEPS.items():
    files = [p for p in run_dir.glob("super_droplets_moisture_g_lnR_*.txt") if int(p.stem.rsplit("_", 1)[1]) == step]
    if len(files) != 1:
      raise FileNotFoundError(f"{run_dir}: no spectrum of step {step}")
    metrics[f"g_{time}"] = spectrum(files[0], boxes)
  metrics["g_1200_vs_analytic"] = metrics["g_1200"]
  metrics["g_3600_vs_analytic"] = metrics["g_3600"]
  means = {int(p.name[3:]): domainMeans(p) for p in plotfiles(run_dir)}
  if not {0, *STEPS.values()} <= set(means):
    raise FileNotFoundError(f"{run_dir}: plotfiles of steps 0, {', '.join(map(str, STEPS.values()))} expected")
  number0, mass0 = means[0]
  metrics["number_ratio_1200"] = np.array(means[STEPS[1200]][0] / number0)
  metrics["number_ratio_3600"] = np.array(means[STEPS[3600]][0] / number0)
  metrics["mass_ratio_3600"] = np.array(means[STEPS[3600]][1] / mass0)
  return metrics
