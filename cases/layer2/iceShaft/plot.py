"""! @file plot.py
@brief Time-height plots of the ice mass density of the ice shaft, one per sweep point.

They show the approach to the steady state and the windows of the reduced profiles.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from sdmVerify.plots import newAxes
from sdmVerify.reduction import inputValues, loadCaseModule, plotfiles, plotfileTime, readParticles, sweepRuns

## Height bins of the plots, m.
Z_EDGES = np.arange(0.0, 5000.1, 100.0)

## Names of the sweep points in the captions.
POINT_NAMES = {
  "S": "sedimentation (S)",
  "SD": "sedimentation and deposition (SD)",
  "SDA01": "sedimentation, deposition and aggregation at efficiency 0.1 (SDA, E = 0.1)",
  "SDA10": "sedimentation, deposition and aggregation at efficiency 1.0 (SDA, E = 1.0)",
}


def timeHeight(time, values, window, path):
  """! @brief Write one time-height plot of the ice mass density as PNG.
  @param time output times, s
  @param values array (time, height bin), kg m-3
  @param window (first, last) time of the steady window, s, marked by vertical lines
  @param path output file
  """
  figure, axes = newAxes()
  axes.grid(False, which="both")
  centres = 0.5 * (Z_EDGES[1:] + Z_EDGES[:-1])
  mesh = axes.pcolormesh(time / 3600.0, centres, values.T, cmap="viridis", shading="nearest", vmin=0.0)
  figure.colorbar(mesh, ax=axes, label="ice mass density (kg m-3)")
  for edge in window:
    axes.axvline(edge / 3600.0, color="white", linestyle=":", linewidth=1.0)
  axes.set_xlabel("time (h)")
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
  reducer = loadCaseModule(Path(__file__).parent, "reduce")
  made = []
  for point, (point_dir, _) in sweepRuns(Path(run_dir), log_path).items():
    deck = point_dir / "inputs"
    upper, lower = inputValues(deck, "geometry.prob_hi"), inputValues(deck, "geometry.prob_lo")
    area = (upper[0] - lower[0]) * (upper[1] - lower[1])
    times, density = [], []
    for path in plotfiles(point_dir):
      particles = readParticles(path, reducer.FIELDS)
      live = particles["particle_species_mass_ice"] > reducer.LIVE_ICE_MASS
      weight = particles["particle_multiplicity"][live] * particles["particle_species_mass_ice"][live]
      sums = np.histogram(particles["particle_position_z"][live], bins=Z_EDGES, weights=weight)[0]
      times.append(plotfileTime(path))
      density.append(sums / (area * np.diff(Z_EDGES)))
    if not times:
      raise FileNotFoundError(f"{point_dir}: no plotfiles")
    file_name = f"ice_mass_{point}.png"
    timeHeight(np.array(times), np.array(density), reducer.WINDOWS[point], Path(out_dir) / file_name)
    caption = (
      f"Ice mass density against time and height, {POINT_NAMES[point]}, first member; the dotted lines bound "
      "the window of the steady profiles."
    )
    made.append((file_name, caption))
  return made
