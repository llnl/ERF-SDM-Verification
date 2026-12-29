"""! @file reduce.py
@brief Steady profiles of the ice shaft at four process levels, from its super-droplets.

The sweep points add processes in turn: S sedimentation, SD deposition, SDA01 and SDA10 aggregation at
collection efficiencies 0.1 and 1.0 (Brdar and Seifert 2018, Fig. 7). Number and mass density, number,
mass and monomer flux and the super-droplet count of every 20 m level are means over the three
plotfiles of the steady window of each point, over the live super-droplets. The aggregation point at
efficiency 1.0 adds mean monomers, mass spectra at two heights, and the environment of the column.
"""

import numpy as np

from sdmVerify.reduction import inputValues, plotfiles, plotfileTime, readParticles, readPlotfile, sweepRuns

## Steady windows of the sweep points, s: three plotfiles 3000 s apart.
WINDOWS = {
  "S": (174000.0, 180000.0),
  "SD": (33000.0, 39000.0),
  "SDA01": (48000.0, 54000.0),
  "SDA10": (63000.0, 69000.0),
}
## Height of a level, m (the grid spacing).
DZ = 20.0
## Least ice mass of a live super-droplet, kg.
LIVE_ICE_MASS = 3.9e-23
## Bins of log10 of the ice mass in kg.
MASS_EDGES = np.linspace(-11.0, -6.0, 26)
## Height ranges of the spectra, m, by the name of their mid height.
SPECTRUM_LAYERS = {"2250": (2000.0, 2500.0), "1250": (1000.0, 1500.0)}
## Sweep point of the mean monomers, the spectra and the environment.
DETAIL_POINT = "SDA10"
## Super-droplet attributes read from the plotfiles.
FIELDS = (
  "particle_position_z",
  "particle_multiplicity",
  "particle_species_mass_ice",
  "particle_terminal_velocity",
  "particle_n_mono",
)


def levelSum(level, weight, levels):
  """! @brief Sum of a weight of the super-droplets in each level.
  @param level level index of each super-droplet
  @param weight weight of each super-droplet
  @param levels number of levels
  @return array, one value per level
  """
  return np.bincount(level, weights=weight, minlength=levels)[:levels]


def snapshotProfiles(particles, levels, cell_volume):
  """! @brief Level profiles and mass spectra of one plotfile.
  @param particles dictionary of super-droplet attributes (FIELDS)
  @param levels number of levels
  @param cell_volume volume of one level, m3
  @return dictionary of arrays: Ns (count), Ni (m-3), Mi (kg m-3), FN (m-2 s-1), FM (kg m-2 s-1),
          Fm and monomers (monomer flux and density), mass_spectrum_* (m-3 per unit log10 of the mass)
  """
  live = particles["particle_species_mass_ice"] > LIVE_ICE_MASS
  z = particles["particle_position_z"][live]
  xi = particles["particle_multiplicity"][live]
  mass = particles["particle_species_mass_ice"][live]
  speed = particles["particle_terminal_velocity"][live]
  monomers = particles["particle_n_mono"][live]
  level = np.clip((z / DZ).astype(int), 0, levels - 1)
  values = {
    "Ns": levelSum(level, np.ones_like(xi), levels),
    "Ni": levelSum(level, xi, levels) / cell_volume,
    "Mi": levelSum(level, xi * mass, levels) / cell_volume,
    "FN": levelSum(level, xi * speed, levels) / cell_volume,
    "FM": levelSum(level, xi * mass * speed, levels) / cell_volume,
    "Fm": levelSum(level, xi * monomers * speed, levels) / cell_volume,
    "monomers": levelSum(level, xi * monomers, levels) / cell_volume,
  }
  area = cell_volume / DZ
  for name, (low, high) in SPECTRUM_LAYERS.items():
    layer = (z >= low) & (z < high)
    counts = np.histogram(np.log10(mass[layer]), bins=MASS_EDGES, weights=xi[layer])[0]
    values[f"mass_spectrum_{name}"] = counts / (area * (high - low) * np.diff(MASS_EDGES))
  return values


def windowMeans(point_dir, window, levels, cell_volume):
  """! @brief Means of the level profiles over the plotfiles of a time window.
  @param point_dir run directory of a sweep point
  @param window (first, last) time of the window, s
  @param levels number of levels
  @param cell_volume volume of one level, m3
  @return (dictionary of mean arrays, last plotfile of the window)
  """
  chosen = [p for p in plotfiles(point_dir) if window[0] - 1.0 <= plotfileTime(p) <= window[1] + 1.0]
  if len(chosen) < 3:
    raise ValueError(f"{point_dir}: {len(chosen)} plotfiles in the window {window} s, 3 expected")
  snapshots = [snapshotProfiles(readParticles(p, FIELDS), levels, cell_volume) for p in chosen]
  return {name: np.mean([s[name] for s in snapshots], axis=0) for name in snapshots[0]}, chosen[-1]


def reduce(run_dir, log_path):
  """! @brief Metrics of one member: the profiles of every sweep point.
  @param run_dir run directory of the member, one subdirectory per sweep point
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  metrics = {}
  for point, (point_dir, _) in sweepRuns(run_dir, log_path).items():
    deck = point_dir / "inputs"
    upper, lower = inputValues(deck, "geometry.prob_hi"), inputValues(deck, "geometry.prob_lo")
    levels = round((upper[2] - lower[2]) / DZ)
    cell_volume = (upper[0] - lower[0]) * (upper[1] - lower[1]) * DZ
    means, last = windowMeans(point_dir, WINDOWS[point], levels, cell_volume)
    for name in ("Ns", "Ni", "Mi", "FN", "FM", "Fm"):
      metrics[f"{name}_{point}"] = means[name]
    if point == DETAIL_POINT:
      number, monomers = means["Ni"], means["monomers"]
      metrics["mean_monomers"] = np.divide(monomers, number, out=np.zeros_like(monomers), where=number > 0.0)
      for name in SPECTRUM_LAYERS:
        metrics[f"mass_spectrum_{name}"] = means[f"mass_spectrum_{name}"]
      fields, coords, _ = readPlotfile(last, ["temp", "rel_humidity"])
      metrics["z_column"] = coords["z"]
      metrics["temperature_c"] = fields["temp"].mean(axis=(0, 1)) - 273.15
      humidity = fields["rel_humidity"].mean(axis=(0, 1))
      metrics["relative_humidity"] = humidity * 100.0 if humidity.max() < 2.0 else humidity
    metrics["z"] = lower[2] + (np.arange(levels) + 0.5) * DZ
  metrics["log10_mass"] = 0.5 * (MASS_EDGES[1:] + MASS_EDGES[:-1])
  return metrics
