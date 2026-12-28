"""! @file plot.py
@brief Time-height plots of the ice and droplet mass densities of the ice shaft.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from sdmVerify.plots import newAxes
from sdmVerify.reduction import inputValues, loadCaseModule, plotfiles, readParticles

## Height bins of the plots, m.
Z_EDGES = np.arange(0.0, 5000.1, 100.0)

## Plots: (species mass attribute, colorbar label, file name, caption).
PANELS = (
  (
    "particle_species_mass_ice",
    "ice mass density (kg m-3)",
    "ice_mass.png",
    "Ice mass density against time and height, one column per plotfile.",
  ),
  (
    "particle_species_mass_H2O",
    "droplet water density (kg m-3)",
    "droplet_water.png",
    "Water of the droplets (super-droplets without ice) against time and height, one column per plotfile.",
  ),
)


def timeHeight(time, values, label, path):
  """! @brief Write one time-height plot as PNG.
  @param time output times, s
  @param values array (time, height bin)
  @param label colorbar label, with units
  @param path output file
  """
  figure, axes = newAxes()
  axes.grid(False, which="both")
  centres = 0.5 * (Z_EDGES[1:] + Z_EDGES[:-1])
  mesh = axes.pcolormesh(time, centres, values.T, cmap="viridis", shading="nearest", vmin=0.0)
  figure.colorbar(mesh, ax=axes, label=label)
  axes.set_xlabel("time (s)")
  axes.set_ylabel("height (m)")
  figure.savefig(path, dpi=192)
  plt.close(figure)


def figures(run_dir, log_path, out_dir):
  """! @brief The time-height plots of one member.
  @param run_dir run directory (holds the input deck "inputs")
  @param log_path screen output of the run (not used)
  @param out_dir output directory
  @return list of (file name, caption)
  """
  run_dir = Path(run_dir)
  reducer = loadCaseModule(Path(__file__).parent, "reduce")
  deck = run_dir / "inputs"
  upper = inputValues(deck, "geometry.prob_hi")
  lower = inputValues(deck, "geometry.prob_lo")
  area = (upper[0] - lower[0]) * (upper[1] - lower[1])
  dt = inputValues(deck, "erf.fixed_dt")[0]
  times, density = [], {field: [] for field, *_ in PANELS}
  for path in plotfiles(run_dir):
    particles = readParticles(path, reducer.FIELDS)
    times.append(int(path.name[3:]) * dt)
    ice = particles["particle_species_mass_ice"] > 0.0
    for field, *_ in PANELS:
      phase = ice if field == "particle_species_mass_ice" else ~ice
      weight = particles["particle_multiplicity"][phase] * particles[field][phase]
      density[field].append(reducer.binSum(particles["particle_position_z"][phase], weight, Z_EDGES, area))
  if not times:
    raise FileNotFoundError(f"{run_dir}: no plotfiles")
  made = []
  for field, label, file_name, caption in PANELS:
    timeHeight(np.array(times), np.array(density[field]), label, Path(out_dir) / file_name)
    made.append((file_name, caption))
  return made
