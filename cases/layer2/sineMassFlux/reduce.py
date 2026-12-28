"""! @file reduce.py
@brief Water paths, profiles and surface precipitation of the 1D kinematic column.
"""

import numpy as np

from sdmVerify.reduction import columnIntegral, horizontalMean, plotfiles, readPlotfile, sweepRuns

## Plotfile fields read from every output.
FIELDS = (
  "density",
  "qc",
  "qrain",
  "rain_accum",
  "super_droplets_moisture_radius",
  "super_droplets_moisture_number_density",
)
## Time of the cloud profiles, s.
CLOUD_TIME = 600.0
## Time of the number-concentration profile, s.
NUMBER_TIME = 1200.0


def readSeries(point_dir):
  """! @brief Time series of one run of the column.
  @param point_dir run directory of one sweep point
  @return dictionary: t (s), z (m), cwp and rwp (mm), accum (mm), and arrays (time, z) of the
          horizontal means qc and qr (g/kg), radius (um) and number (cm-3)
  """
  series = {name: [] for name in ("t", "cwp", "rwp", "accum", "qc", "qr", "radius", "number")}
  z = None
  for path in plotfiles(point_dir):
    data, coords, time = readPlotfile(path, FIELDS)
    z = coords["z"]
    series["t"].append(time)
    series["cwp"].append(columnIntegral(data["density"], data["qc"], z))
    series["rwp"].append(columnIntegral(data["density"], data["qrain"], z))
    series["accum"].append(horizontalMean(data["rain_accum"])[0])
    series["qc"].append(horizontalMean(data["qc"]) * 1.0e3)
    series["qr"].append(horizontalMean(data["qrain"]) * 1.0e3)
    series["radius"].append(horizontalMean(data["super_droplets_moisture_radius"]) * 1.0e6)
    series["number"].append(horizontalMean(data["super_droplets_moisture_number_density"]) * 1.0e-6)
  if z is None:
    raise FileNotFoundError(f"{point_dir}: no plotfiles")
  out = {name: np.array(values) for name, values in series.items()}
  out["z"] = z
  return out


def atTime(series, name, time):
  """! @brief Profile of one quantity at one output time.
  @param series dictionary of readSeries
  @param name quantity
  @param time output time, s
  @return array over z
  """
  index = int(np.argmin(np.abs(series["t"] - time)))
  if abs(series["t"][index] - time) > 1.0:
    raise ValueError(f"no output at {time} s")
  return series[name][index]


def reduce(run_dir, log_path):
  """! @brief Metrics of one member.
  @param run_dir run directory of the member, one subdirectory per sweep point
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  points = sweepRuns(run_dir, log_path)
  cond = readSeries(points["cond"][0])
  coal = readSeries(points["coal"][0])
  return {
    "t_cond": cond["t"],
    "t_coal": coal["t"],
    "z": cond["z"],
    "cwp_cond": cond["cwp"],
    "qc_cond_600": atTime(cond, "qc", CLOUD_TIME),
    "radius_cond_600": atTime(cond, "radius", CLOUD_TIME),
    "cwp_coal": coal["cwp"],
    "rwp_coal": coal["rwp"],
    "qc_coal_600": atTime(coal, "qc", CLOUD_TIME),
    "qr_coal_mean": coal["qr"].mean(axis=0),
    "number_coal_1200": atTime(coal, "number", NUMBER_TIME),
    "precip_coal": np.array(coal["accum"][-1]),
    "precip_series_coal": coal["accum"],
  }
