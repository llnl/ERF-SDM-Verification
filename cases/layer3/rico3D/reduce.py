"""! @file reduce.py
@brief Water paths, cloud cover and top, surface precipitation and window-mean profiles of the warm RICO case.

Each sweep point (sdm, bulk) gives water paths from its horizontal-mean data log, cloud cover, cloud top
and surface precipitation from its plotfiles, and cloud and rain water profiles averaged over WINDOW.
"""

from sdmVerify.cloudReduction import cloudStatistics, readProfileLog, waterPath, windowMean
from sdmVerify.reduction import sweepRuns

## Averaging window of the profiles, s.
WINDOW = (72000.0, 86400.0)


def pointMetrics(point_dir, point):
  """! @brief Series and profiles of one sweep point.
  @param point_dir run directory of the point
  @param point point name, the suffix of every key
  @return (heights, dictionary from key to array)
  """
  times, heights, profiles = readProfileLog(point_dir / "mean")
  cloud = cloudStatistics(point_dir)
  ratios = {"qc": profiles["qc"], "qr": profiles["qr"]}
  out = {f"t_{point}": times, f"t_plt_{point}": cloud["t"]}
  for path, name in (("lwp", "qc"), ("rwp", "qr")):
    out[f"{path}_{point}"] = waterPath(heights, profiles["rho"], ratios[name])
  out[f"cloud_cover_{point}"] = cloud["cloud_cover"]
  out[f"cloud_top_{point}"] = cloud["cloud_top"]
  out[f"precip_series_{point}"] = cloud["precipitation"]
  out[f"precip_{point}"] = cloud["precipitation"][-1]
  for name, values in ratios.items():
    out[f"{name}_{point}"] = 1.0e3 * windowMean(times, values, *WINDOW)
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
