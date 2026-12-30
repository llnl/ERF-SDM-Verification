"""! @file reduce.py
@brief Water and ice paths, surface precipitation and window-mean profiles of the cold 2D congestus.

Each sweep point (sdmIce, sdmWarm, bulk) gives liquid and ice water paths from its horizontal-mean data
log, the top of the liquid and ice cloud and the precipitation (liquid water equivalent) from its
plotfiles, and mixing-ratio profiles averaged over WINDOW. Ice is the sum of cloud ice, snow and graupel.
"""

from sdmVerify.cloudReduction import cloudStatistics, readProfileLog, waterPath, windowMean
from sdmVerify.reduction import sweepRuns

## Averaging window of the profiles, s.
WINDOW = (10000.0, 12500.0)
## Accumulated precipitation of the plotfiles: liquid and ice, mm of liquid water (SDM and Morrison).
PRECIPITATION = ("precip_accum",)
## Condensate of a cloudy cell: liquid and ice.
CONDENSATE = ("qc", "qi", "qsnow", "qgraup")


def pointMetrics(point_dir, point):
  """! @brief Series and profiles of one sweep point.
  @param point_dir run directory of the point
  @param point point name, the suffix of every key
  @return (heights, dictionary from key to array)
  """
  times, heights, profiles = readProfileLog(point_dir / "mean")
  cloud = cloudStatistics(point_dir, precipitation=PRECIPITATION, condensate=CONDENSATE)
  ratios = {"qc": profiles["qc"], "qr": profiles["qr"], "qice": profiles["qi"] + profiles["qs"] + profiles["qg"]}
  out = {f"t_{point}": times, f"t_plt_{point}": cloud["t"]}
  for path, name in (("lwp", "qc"), ("rwp", "qr"), ("iwp", "qice")):
    out[f"{path}_{point}"] = waterPath(heights, profiles["rho"], ratios[name])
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
