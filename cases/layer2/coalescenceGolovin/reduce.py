"""! @file reduce.py
@brief Metrics of the Golovin coalescence case: mass-density spectra and number and mass ratios.
"""

import numpy as np

from sdmVerify.reduction import coalescenceBoxMetrics

## Radius grid of the spectra, um.
RADIUS_UM = np.geomspace(1.0, 5000.0, 160)

## Diagnostic steps of the spectra, by time in s (dt = 0.05 s).
STEPS = {0: 0, 1200: 24000, 2400: 48000, 3600: 72000}

## Decay rate b N0 x0 of the Golovin droplet number, s-1 (ERF kernel constant b and the inputs).
NUMBER_DECAY_RATE = 1.5e3 * 8.388608e6 * 1.19209728e-13


def reduce(run_dir, log_path):
  """! @brief Metrics of one run.
  @param run_dir run directory
  @param log_path screen output of the run (not used)
  @return dictionary from metric or coordinate name to array
  """
  metrics = coalescenceBoxMetrics(run_dir, STEPS, RADIUS_UM)
  metrics["g_1200_vs_analytic"] = metrics["g_1200"]
  metrics["g_3600_vs_analytic"] = metrics["g_3600"]
  metrics["t_number"] = np.array(list(STEPS), dtype=float)
  metrics["number_ratio"] = np.array([metrics[f"number_ratio_{t}"] for t in STEPS])
  metrics["number_ratio_analytic"] = np.exp(-NUMBER_DECAY_RATE * metrics["t_number"])
  return metrics
