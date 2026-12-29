"""! @file reduce.py
@brief Metrics of the Long-kernel coalescence case: mass-density spectra and number and mass ratios, with the
bin-model spectra of reference.txt (sdmVerify/coalescenceReference.py).
"""

from pathlib import Path

import numpy as np

from sdmVerify.reduction import coalescenceBoxMetrics

## Radius grid of the spectra, um.
RADIUS_UM = np.geomspace(1.0, 5000.0, 160)

## Diagnostic steps of the spectra, by time in s (dt = 0.05 s).
STEPS = {0: 0, 600: 12000, 1200: 24000, 1800: 36000}

## Bin-model spectra on RADIUS_UM, g m-3: columns radius_um and one per time of STEPS.
REFERENCE_FILE = Path(__file__).resolve().parent / "reference.txt"


def reduce(run_dir, log_path):
  """! @brief Metrics of one run.
  @param run_dir run directory
  @param log_path screen output of the run (not used)
  @return dictionary from metric or coordinate name to array
  """
  metrics = coalescenceBoxMetrics(run_dir, STEPS, RADIUS_UM)
  later = [t for t in STEPS if t > 0]
  metrics["t_number"] = np.array([0.0, *later])
  metrics["number_ratio"] = np.array([1.0, *(metrics[f"number_ratio_{t}"] for t in later)])
  table = np.loadtxt(REFERENCE_FILE)
  for column, time in enumerate(STEPS, start=1):
    metrics[f"g_bin_{time}"] = table[:, column]
  return metrics
