"""! @file reduce.py
@brief Metrics of the ice-aggregation box: ice mass-density spectra and number and mass ratios.
"""

import numpy as np

from sdmVerify.reduction import plotfiles, readParticles, spectrumFile, sweepRuns

## Mass-equivalent ice radius grid of the spectra, um.
RADIUS_UM = np.geomspace(2.0, 1.0e4, 160)

## Column of the ice species in the g(ln R) files (R, water, NaCl, water, ice).
ICE_COLUMN = 4

## Diagnostic steps of the spectra of each regime, by time in s (dt = 1 s and 10 s).
STEPS = {
  "fast": {0: 0, 2000: 2000, 5000: 5000, 15000: 15000},
  "slow": {0: 0, 100000: 10000, 200000: 20000, 300000: 30000},
}

## Time of the number ratio of each regime, s.
NUMBER_TIME = {"fast": 5000, "slow": 300000}

## Time of the mass ratio of each regime, s.
MASS_TIME = {"fast": 15000, "slow": 300000}

## Particle fields of the plotfiles: multiplicity and ice mass of one particle.
FIELDS = ("particle_multiplicity", "particle_species_mass_ice")

## Volume of the box, m3 (100 m x 100 m x 100 m).
BOX_VOLUME = 1.0e6


def readIceSpectrum(path):
  """! @brief Ice mass density per unit ln R on the radius grid.
  @param path spectrum file (columns: R in m, then g in kg m-3 of each component)
  @return array over RADIUS_UM, g m-3; 0 outside the file's radii
  """
  table = np.loadtxt(path)
  ln_r = np.log(table[:, 0] * 1.0e6)
  return np.interp(np.log(RADIUS_UM), ln_r, table[:, ICE_COLUMN] * 1.0e3, left=0.0, right=0.0)


def domainMeans(run_dir, step):
  """! @brief Number density and ice mass density of the box at one step, from the super-droplets.
  @param run_dir run directory
  @param step time step
  @return [number density in m-3, ice mass density in kg m-3]
  """
  found = {int(p.name[3:]): p for p in plotfiles(run_dir)}
  if step not in found:
    raise FileNotFoundError(f"{run_dir}: no plotfile of step {step}")
  particles = readParticles(found[step], list(FIELDS))
  multiplicity = np.asarray(particles["particle_multiplicity"], dtype=float)
  ice = np.asarray(particles["particle_species_mass_ice"], dtype=float)
  return [float(multiplicity.sum()) / BOX_VOLUME, float((multiplicity * ice).sum()) / BOX_VOLUME]


def reduce(run_dir, log_path):
  """! @brief Metrics of one member.
  @param run_dir run directory of the member
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  metrics = {"radius_um": RADIUS_UM}
  for regime, (point_dir, _) in sweepRuns(run_dir, log_path).items():
    steps = STEPS[regime]
    for time, step in steps.items():
      metrics[f"g_{regime}_{time}"] = readIceSpectrum(spectrumFile(point_dir, step))
    number_time, mass_time = NUMBER_TIME[regime], MASS_TIME[regime]
    means = {t: domainMeans(point_dir, steps.get(t, 0)) for t in sorted({0, number_time, mass_time})}
    number0, mass0 = means[0]
    metrics[f"number_ratio_{regime}_{number_time}"] = np.array(means[number_time][0] / number0)
    metrics[f"mass_ratio_{regime}_{mass_time}"] = np.array(means[mass_time][1] / mass0)
    if regime == "fast":
      metrics["t_fast"] = np.array(list(means))
      metrics["number_concentration_fast"] = np.array([number for number, _ in means.values()])
  return metrics
