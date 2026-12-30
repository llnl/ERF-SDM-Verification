"""! @file cloudReduction.py
@brief Readers for the layer-3 cloud cases: horizontal-mean profiles from ERF's data logs and cloud
statistics from plotfiles.

ERF writes the horizontal means of the state every erf.profile_int steps to the second file named
by erf.data_log (here "mean"), and the variances and fluxes to the third ("flux"): one line per
level and output time. The data logs are opened for appending, so a run restarted from a
checkpoint writes the times after the checkpoint again; the readers keep the last copy of each time.
Water paths come from the mean profiles (the column integral of the mean density times the mean
mixing ratio); cloud cover, cloud top and the surface precipitation need the plotfiles.
"""

from collections import Counter
from pathlib import Path

import numpy as np

from .reduction import plotfiles, readPlotfile

## Columns of the mean data log of ERF.
MEAN_COLUMNS = ("t", "z", "u", "v", "w", "rho", "theta", "ksgs", "Kmv", "Khv", "qv", "qc", "qr", "qi", "qs", "qg")
## Leading columns of the flux data log of ERF (variances and covariances about the means).
FLUX_COLUMNS = ("t", "z", "uu", "uv", "uw", "vv", "vw", "ww", "uth", "vth", "wth", "thth")
## Least cloud-water mixing ratio of a cloudy cell, kg kg-1.
CLOUD_THRESHOLD = 1.0e-5


def readProfileLog(path, columns=MEAN_COLUMNS):
  """! @brief Profiles of an ERF data log against time.
  @param path data log file
  @param columns names of the leading columns
  @return (times, heights, dictionary from column name to array (time, level)); of a level written
          more than once at a time the last line is kept, a time missing a level is left out, and so
          is a line cut short or run into the next by a kill (a field count other than the usual)
  """
  rows = [line.split() for line in Path(path).read_text().splitlines()]
  counts = Counter(len(words) for words in rows if words)
  width = counts.most_common(1)[0][0]
  data = np.array([[float(w) for w in words[: len(columns)]] for words in rows if len(words) == width])
  heights = np.unique(data[:, 1])
  blocks = []
  for time in np.unique(data[:, 0]):
    last = {row[1]: row for row in data[data[:, 0] == time]}
    if len(last) == len(heights):
      blocks.append(np.stack([last[z] for z in heights]))
  data = np.stack(blocks)
  profiles = {name: data[:, :, i] for i, name in enumerate(columns[2:], start=2)}
  return data[:, 0, 0], data[0, :, 1], profiles


def layerThickness(heights):
  """! @brief Thickness of each level from the cell-centre heights (uniform or stretched grids).
  @param heights cell-centre heights, m, from the bottom
  @return thicknesses, m
  """
  heights = np.asarray(heights, dtype=float)
  faces = np.empty(len(heights) + 1)
  faces[0] = 0.0
  for k, z in enumerate(heights):
    faces[k + 1] = 2.0 * z - faces[k]
  return np.diff(faces)


def waterPath(heights, rho, mixing_ratio):
  """! @brief Column integral of the mean density times a mean mixing ratio, at each time.
  @param heights cell-centre heights, m
  @param rho mean density, kg m-3, array (time, level)
  @param mixing_ratio mean mixing ratio, kg kg-1, array (time, level)
  @return water path, g m-2, one value per time
  """
  return 1.0e3 * np.sum(rho * mixing_ratio * layerThickness(heights), axis=1)


def windowMean(times, values, start, end):
  """! @brief Mean over the output times in [start, end].
  @param times output times, s
  @param values array (time, ...)
  @param start first time, s
  @param end last time, s
  @return mean over the window
  """
  chosen = (times >= start - 1.0e-6) & (times <= end + 1.0e-6)
  if not chosen.any():
    raise ValueError(f"no output time in [{start}, {end}] s")
  return values[chosen].mean(axis=0)


def topHeight(heights, profile, threshold):
  """! @brief Highest level whose value exceeds a threshold, at each time.
  @param heights cell-centre heights, m
  @param profile array (time, level)
  @param threshold least value
  @return heights, m (0 where no level exceeds the threshold)
  """
  above = profile > threshold
  index = len(heights) - 1 - np.argmax(above[:, ::-1], axis=1)
  return np.where(above.any(axis=1), np.asarray(heights)[index], 0.0)


def cloudStatistics(run_dir, precipitation=("rain_accum",), condensate=("qc",)):
  """! @brief Cloud cover, cloud top, largest updraft and surface precipitation in each plotfile.

  A cell is cloudy when its condensate exceeds CLOUD_THRESHOLD. The accumulated precipitation
  fields hold their values in the lowest level.
  @param run_dir run directory
  @param precipitation accumulated precipitation fields (mm) summed into the surface precipitation;
         a field that the run does not write counts as zero
  @param condensate mixing ratios summed into the condensate of a cell (qc; qc qi qsnow qgraup for
         clouds with ice); a field that the run does not write counts as zero
  @return dictionary of arrays over the plotfiles: t (s), cloud_cover (fraction of columns),
          cloud_top (m, 0 without cloud), w_max (m s-1), precipitation (domain mean, mm)
  """
  out = {key: [] for key in ("t", "cloud_cover", "cloud_top", "w_max", "precipitation")}
  for path in plotfiles(run_dir):
    names = available(path)
    present = [f for f in condensate if f in names]
    fields = [*present, "z_velocity", *[p for p in precipitation if p in names]]
    data, coords, time = readPlotfile(path, fields)
    cloudy = sum(data[f] for f in present) > CLOUD_THRESHOLD
    columns = cloudy.any(axis=2)
    levels = cloudy.any(axis=(0, 1))
    out["t"].append(time)
    out["cloud_cover"].append(columns.mean())
    out["cloud_top"].append(coords["z"][levels].max() if levels.any() else 0.0)
    out["w_max"].append(data["z_velocity"].max())
    out["precipitation"].append(sum(data[p][:, :, 0].mean() for p in precipitation if p in names))
  return {key: np.asarray(values, dtype=float) for key, values in out.items()}


def available(path):
  """! @brief Names of the fields of a plotfile, from its Header.
  @param path plotfile directory
  @return set of field names
  """
  lines = (path / "Header").read_text().split("\n")
  return set(lines[2 : 2 + int(lines[1])])
