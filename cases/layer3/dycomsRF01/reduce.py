"""! @file reduce.py
@brief Water paths, cloud top, surface precipitation and window-mean profiles of DYCOMS-II RF01.

Each sweep point (sdm, bulk) gives water paths and cloud top from its horizontal-mean data log, surface
precipitation from its plotfiles, and cloud water and vertical velocity variance profiles averaged over
WINDOW.
"""

from sdmVerify.cloudReduction import (
  CLOUD_THRESHOLD,
  FLUX_COLUMNS,
  cloudStatistics,
  readProfileLog,
  topHeight,
  waterPath,
  windowMean,
)
from sdmVerify.reduction import sweepRuns

## Averaging window of the profiles, s.
WINDOW = (7200.0, 14400.0)


def pointMetrics(point_dir, point):
  """! @brief Series and profiles of one sweep point.
  @param point_dir run directory of the point
  @param point point name, the suffix of every key
  @return (heights, dictionary from key to array)
  """
  times, heights, profiles = readProfileLog(point_dir / "mean")
  flux_times, _, fluxes = readProfileLog(point_dir / "flux", FLUX_COLUMNS)
  cloud = cloudStatistics(point_dir)
  out = {f"t_{point}": times, f"t_plt_{point}": cloud["t"]}
  out[f"lwp_{point}"] = waterPath(heights, profiles["rho"], profiles["qc"])
  out[f"rwp_{point}"] = waterPath(heights, profiles["rho"], profiles["qr"])
  out[f"cloud_top_{point}"] = topHeight(heights, profiles["qc"], CLOUD_THRESHOLD)
  out[f"precip_series_{point}"] = cloud["precipitation"]
  out[f"precip_{point}"] = cloud["precipitation"][-1]
  out[f"qc_{point}"] = 1.0e3 * windowMean(times, profiles["qc"], *WINDOW)
  out[f"ww_{point}"] = windowMean(flux_times, fluxes["ww"], *WINDOW)
  return heights, out


def reduce(run_dir, log_path):
  """! @brief Metrics of one member.
  @param run_dir run directory of the member, one subdirectory per sweep point
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  metrics = {}
  for point, (point_dir, _) in sweepRuns(run_dir, log_path).items():
    metrics["z"], values = pointMetrics(point_dir, point)
    metrics.update(values)
  return metrics
