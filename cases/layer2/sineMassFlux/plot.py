"""! @file plot.py
@brief Time-height plots of cloud water and rain water of the 1D kinematic column.
"""

from pathlib import Path

import matplotlib.pyplot as plt

from sdmVerify.plots import newAxes
from sdmVerify.reduction import loadCaseModule, sweepRuns

## Plots: (sweep point, quantity of readSeries, colorbar label, file name, caption).
PANELS = (
  ("cond", "qc", "cloud water (g/kg)", "qc_cond.png", "Cloud water against time and height, condensation point."),
  ("coal", "qc", "cloud water (g/kg)", "qc_coal.png", "Cloud water against time and height, coalescence point."),
  ("coal", "qr", "rain water (g/kg)", "qr_coal.png", "Rain water against time and height, coalescence point."),
)


def timeHeight(time, z, values, label, path):
  """! @brief Write one time-height plot as PNG.
  @param time output times, s
  @param z cell-centre heights, m
  @param values array (time, z)
  @param label colorbar label, with units
  @param path output file
  """
  figure, axes = newAxes()
  axes.grid(False, which="both")
  mesh = axes.pcolormesh(time, z, values.T, cmap="viridis", shading="nearest", vmin=0.0)
  figure.colorbar(mesh, ax=axes, label=label)
  axes.set_xlabel("time (s)")
  axes.set_ylabel("height (m)")
  figure.savefig(path, dpi=192)
  plt.close(figure)


def figures(run_dir, log_path, out_dir):
  """! @brief The time-height plots of one member.
  @param run_dir run directory of the member, one subdirectory per sweep point
  @param log_path joined screen output of the member
  @param out_dir output directory
  @return list of (file name, caption)
  """
  read_series = loadCaseModule(Path(__file__).parent, "reduce").readSeries
  points = sweepRuns(run_dir, log_path)
  series = {point: read_series(points[point][0]) for point in ("cond", "coal")}
  made = []
  for point, name, label, file_name, caption in PANELS:
    timeHeight(series[point]["t"], series[point]["z"], series[point][name], label, Path(out_dir) / file_name)
    made.append((file_name, caption))
  return made
