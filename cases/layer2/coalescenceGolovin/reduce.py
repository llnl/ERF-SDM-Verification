"""! @file reduce.py
@brief Metrics of the Golovin coalescence case: mass-density spectra and number and mass ratios.
"""

import numpy as np

from sdmVerify.reduction import coalescenceBoxMetrics

## Radius grid of the spectra, um.
RADIUS_UM = np.geomspace(1.0, 5000.0, 160)

## Diagnostic steps of the spectra, by time in s (dt = 0.05 s).
STEPS = {1200: 24000, 2400: 48000, 3600: 72000}


def reduce(run_dir, log_path):
  """! @brief Metrics of one run.
  @param run_dir run directory
  @param log_path screen output of the run (not used)
  @return dictionary from metric or coordinate name to array
  """
  metrics = coalescenceBoxMetrics(run_dir, STEPS, RADIUS_UM)
  metrics["g_1200_vs_analytic"] = metrics["g_1200"]
  metrics["g_3600_vs_analytic"] = metrics["g_3600"]
  return metrics
