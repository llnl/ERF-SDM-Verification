"""! @file reduce.py
@brief Profiles, size spectra and liquid water path of the ice shaft from its super-droplets.

Super-droplets with ice give the profiles of ice mass, number, monomer number and mass flux, and the
spectra of ice mass, as time means over the quasi-steady window. The rime mass is averaged over the
earlier window in which the ice collects the droplets. The droplets (no ice) give the liquid water
path at every plotfile.
"""

import numpy as np

from sdmVerify.reduction import inputValues, plotfiles, readParticles

## Time windows of the means, s: quasi-steady ice and riming of the droplet reservoir.
STEADY_WINDOW, RIMING_WINDOW = (12000.0, 18000.0), (6000.0, 12000.0)
## Height bins of the ice profiles, m (the ice has sublimated below 300 m).
Z_EDGES = np.arange(500.0, 5000.1, 100.0)
## Height bins of the rime profile, m.
Z_RIME_EDGES = np.arange(500.0, 2000.1, 100.0)
## Bins of log10 of the ice mass in kg.
MASS_EDGES = np.linspace(-11.0, -6.0, 26)
## Height ranges of the spectra, m, by the name of their mid height.
SPECTRUM_LAYERS = {"2250": (2000.0, 2500.0), "1250": (1000.0, 1500.0)}
## Super-droplet attributes read from the plotfiles.
FIELDS = (
  "particle_position_z",
  "particle_multiplicity",
  "particle_species_mass_ice",
  "particle_species_mass_H2O",
  "particle_terminal_velocity",
  "particle_n_mono",
  "particle_m_rime",
)


def binSum(z, weight, edges, area):
  """! @brief Sum of a weight of the super-droplets in height bins, per volume.
  @param z heights of the super-droplets, m
  @param weight weight of each super-droplet
  @param edges bin edges, m
  @param area horizontal area of the domain, m2
  @return array, one value per bin
  """
  return np.histogram(z, bins=edges, weights=weight)[0] / (area * np.diff(edges))


def iceProfiles(particles, area):
  """! @brief Ice profiles and spectra of one snapshot.
  @param particles dictionary of super-droplet attributes (FIELDS)
  @param area horizontal area of the domain, m2
  @return dictionary of arrays, per unit volume (monomers: number density of monomers)
  """
  ice = particles["particle_species_mass_ice"] > 0.0
  z = particles["particle_position_z"][ice]
  xi = particles["particle_multiplicity"][ice]
  mass = particles["particle_species_mass_ice"][ice]
  speed = particles["particle_terminal_velocity"][ice]
  values = {
    "ice_mass_density": binSum(z, xi * mass, Z_EDGES, area),
    "ice_number_density": binSum(z, xi, Z_EDGES, area),
    "monomers": binSum(z, xi * particles["particle_n_mono"][ice], Z_EDGES, area),
    "ice_mass_flux": binSum(z, xi * mass * speed, Z_EDGES, area),
  }
  for name, (low, high) in SPECTRUM_LAYERS.items():
    layer = (z >= low) & (z < high)
    counts = np.histogram(np.log10(mass[layer]), bins=MASS_EDGES, weights=xi[layer])[0]
    values[f"mass_spectrum_{name}"] = counts / (area * (high - low) * np.diff(MASS_EDGES))
  return values


def rimeProfile(particles, area):
  """! @brief Rime mass density profile of one snapshot.
  @param particles dictionary of super-droplet attributes (FIELDS)
  @param area horizontal area of the domain, m2
  @return array, kg m-3, one value per bin of Z_RIME_EDGES
  """
  ice = particles["particle_species_mass_ice"] > 0.0
  weight = particles["particle_multiplicity"][ice] * particles["particle_m_rime"][ice]
  return binSum(particles["particle_position_z"][ice], weight, Z_RIME_EDGES, area)


def liquidWaterPath(particles, area):
  """! @brief Mass of the droplets (super-droplets without ice) per horizontal area.
  @param particles dictionary of super-droplet attributes (FIELDS)
  @param area horizontal area of the domain, m2
  @return kg m-2
  """
  liquid = particles["particle_species_mass_ice"] <= 0.0
  mass = particles["particle_multiplicity"][liquid] * particles["particle_species_mass_H2O"][liquid]
  return float(mass.sum() / area)


def reduceSnapshots(snapshots, area):
  """! @brief Metrics of a sequence of snapshots.
  @param snapshots iterable of (time s, dictionary of super-droplet attributes)
  @param area horizontal area of the domain, m2
  @return dictionary from metric or coordinate name to array
  """
  times, water, steady, riming = [], [], [], []
  for time, particles in snapshots:
    times.append(time)
    water.append(liquidWaterPath(particles, area))
    if STEADY_WINDOW[0] <= time <= STEADY_WINDOW[1]:
      steady.append(iceProfiles(particles, area))
    if RIMING_WINDOW[0] <= time <= RIMING_WINDOW[1]:
      riming.append(rimeProfile(particles, area))
  if not times or max(times) < STEADY_WINDOW[1]:
    raise ValueError(f"the run stops before {STEADY_WINDOW[1]} s")
  mean = {name: np.mean([s[name] for s in steady], axis=0) for name in steady[0]}
  number = mean["ice_number_density"]
  monomers = mean.pop("monomers")
  mean["mean_monomers"] = np.divide(monomers, number, out=np.zeros_like(monomers), where=number > 0.0)
  mean["rime_mass_density"] = np.mean(riming, axis=0)
  mean["liquid_water_path"] = np.array(water)
  mean["t"] = np.array(times)
  mean["z"] = 0.5 * (Z_EDGES[1:] + Z_EDGES[:-1])
  mean["z_rime"] = 0.5 * (Z_RIME_EDGES[1:] + Z_RIME_EDGES[:-1])
  mean["log10_mass"] = 0.5 * (MASS_EDGES[1:] + MASS_EDGES[:-1])
  return mean


def reduce(run_dir, log_path):
  """! @brief Metrics of one run.
  @param run_dir run directory (holds the input deck "inputs")
  @param log_path screen output of the run (not used)
  @return dictionary from metric or coordinate name to array
  """
  deck = run_dir / "inputs"
  upper = inputValues(deck, "geometry.prob_hi")
  lower = inputValues(deck, "geometry.prob_lo")
  area = (upper[0] - lower[0]) * (upper[1] - lower[1])
  dt = inputValues(deck, "erf.fixed_dt")[0]
  snapshots = ((int(p.name[3:]) * dt, readParticles(p, FIELDS)) for p in plotfiles(run_dir))
  return reduceSnapshots(snapshots, area)
