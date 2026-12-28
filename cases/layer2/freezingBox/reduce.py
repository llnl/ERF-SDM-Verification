"""! @file reduce.py
@brief Frozen fraction of the freezing boxes against the INAS curve of Niemand et al. (2012).

ERF gives each droplet a freezing temperature by inverse-CDF sampling of the singular INAS
curve, f(T) = 1 - exp(-A n_s(T)), n_s(T) = a0 exp(-a1 T + a2) (T in degrees Celsius), with A the
surface area of the droplet's insoluble INP; a droplet freezes once the box is colder than its
freezing temperature. A box held at T for a few steps therefore has the frozen fraction f(T),
within the binomial noise of the finite number of super-droplets.
"""

import math

import numpy as np

from sdmVerify.reduction import inputValues, plotfiles, readParticles, readPlotfile, sweepRuns

## INAS parameters of ERF (INAS_Niemand2012) and the density of soil.
A0, A1, A2 = 1.0, 0.517, 8.934
RHO_SOIL = 1220.0


def inasFraction(t_c, area):
  """! @brief Frozen fraction of the INAS curve.
  @param t_c temperature, degrees Celsius
  @param area INP surface area, m^2
  @return f(T)
  """
  return 1.0 - math.exp(-area * A0 * math.exp(-A1 * t_c + A2))


def inpArea(mass):
  """! @brief Surface area of a spherical soil grain.
  @param mass kg
  @return m^2
  """
  radius = (3.0 * mass / (4.0 * math.pi * RHO_SOIL)) ** (1.0 / 3.0)
  return 4.0 * math.pi * radius * radius


def reduce(run_dir, log_path):
  """! @brief Metrics of one member: frozen fraction minus the INAS curve at each box temperature.
  @param run_dir run directory of the member, one subdirectory per scan temperature
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  points = sweepRuns(run_dir, log_path)
  rows = []
  for point_dir, _ in points.values():
    area = inpArea(inputValues(point_dir / "inputs", "super_droplets_moisture.initial_aerosol_mean_mass_soil")[0])
    files = plotfiles(point_dir)
    t_c = float(readPlotfile(files[0], ["temp"])[0]["temp"].mean()) - 273.15
    masses = readParticles(files[-1], ["particle_species_mass_ice", "particle_species_mass_H2O"])
    ice, water = masses["particle_species_mass_ice"], masses["particle_species_mass_H2O"]
    present = (ice + water) > 0.0
    frozen = np.count_nonzero((ice > 0.0) & present) / np.count_nonzero(present)
    rows.append((t_c, frozen, inasFraction(t_c, area)))
  rows.sort()
  return {
    "temperature_c": np.array([r[0] for r in rows]),
    "frozen_fraction_minus_inas": np.array([r[1] - r[2] for r in rows]),
    "frozen_fraction": np.array([r[1] for r in rows]),
    "inas_fraction": np.array([r[2] for r in rows]),
  }
