"""! @file reduce.py
@brief Water and ice paths, cloud cover and top, precipitation and window-mean profiles of reduced deep GATE.

Each sweep point (sdm, bulk) gives liquid and ice water paths from its horizontal-mean data log, cloud
cover, cloud top and precipitation (liquid water equivalent) from its plotfiles, and mixing-ratio profiles
averaged over WINDOW. Ice is the sum of cloud ice, snow and graupel. The plotfiles of a stretched grid hold
computational heights, so cloud tops are moved to the physical heights of the data log.
"""

import numpy as np

from sdmVerify.cloudReduction import cloudStatistics, readProfileLog, waterPath, windowMean
from sdmVerify.reduction import inputValues, sweepRuns

## Averaging window of the profiles, s.
WINDOW = (72000.0, 86400.0)
## Accumulated precipitation of the plotfiles: liquid and ice, mm of liquid water.
PRECIPITATION = ("precip_accum",)
## Condensate of a cloudy cell: liquid and ice.
CONDENSATE = ("qc", "qi", "qsnow", "qgraup")


def physicalHeights(point_dir, heights, computational):
  """! @brief Physical heights of cloud tops given on the uniform computational grid of the plotfiles.
  @param point_dir run directory of the point, which holds the input deck "inputs"
  @param heights physical cell-centre heights, m
  @param computational computational cell-centre heights, m (0 without cloud)
  @return physical heights, m (0 without cloud)
  """
  deck = point_dir / "inputs"
  spacing = (inputValues(deck, "geometry.prob_hi")[2] - inputValues(deck, "geometry.prob_lo")[2]) / len(heights)
  level = np.floor(computational / spacing).astype(int)
  return np.where(computational > 0, np.asarray(heights)[level], 0.0)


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
  out[f"cloud_cover_{point}"] = cloud["cloud_cover"]
  out[f"cloud_top_{point}"] = physicalHeights(point_dir, heights, cloud["cloud_top"])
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
