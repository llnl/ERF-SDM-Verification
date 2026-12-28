"""! @file reduce.py
@brief Metrics of the Long-kernel coalescence case: mass-density spectra and number and mass ratios.
"""

import numpy as np

from sdmVerify.reduction import coalescenceBoxMetrics

## Radius grid of the spectra, um.
RADIUS_UM = np.geomspace(1.0, 5000.0, 160)

## Diagnostic steps of the spectra, by time in s (dt = 0.05 s).
STEPS = {600: 12000, 1200: 24000, 1800: 36000}


def reduce(run_dir, log_path):
  """! @brief Metrics of one run.
  @param run_dir run directory
  @param log_path screen output of the run (not used)
  @return dictionary from metric or coordinate name to array
  """
  metrics = coalescenceBoxMetrics(run_dir, STEPS, RADIUS_UM)
  metrics["t_number"] = np.array([0.0, *STEPS])
  metrics["number_ratio"] = np.array([1.0, *(metrics[f"number_ratio_{t}"] for t in STEPS)])
  return metrics
