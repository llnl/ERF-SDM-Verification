"""! @file reduce.py
@brief Frozen fraction against temperature in the freezing shaft and the INAS curve of Niemand et al. (2012).

ERF gives each droplet a freezing temperature by inverse-CDF sampling of the singular INAS
curve, f(T) = 1 - exp(-A n_s(T)), n_s(T) = a0 exp(-a1 T + a2) (T in degrees Celsius), with A the
surface area of the droplet's insoluble INP, and limits it to at most TFZ_MAX. A droplet freezes
once its temperature is at or below that value in water-supersaturated air. In the shaft the
temperature falls with height, so a droplet at height z is frozen if it was that cold at its last
phase change, one time step before (at z - w dt). The expected frozen fraction of the
super-droplets of a height bin is the mean of f over these temperatures, within the binomial
noise of their number. The temperatures are those of the plotfile.
"""

import numpy as np

from sdmVerify.reduction import horizontalMean, inputValues, plotfiles, readParticles, readPlotfile

## INAS parameters of ERF (INAS_Niemand2012).
A0, A1, A2 = 1.0, 0.517, 8.934
## Warmest and coldest heterogeneous freezing temperatures of ERF, degrees Celsius.
TFZ_MAX, TFZ_MIN = -12.0, -36.0
## Material density of soil, kg m-3.
RHO_SOIL = 1220.0
## Width of the height bins, m.
BIN_WIDTH = 100.0
## Height range of the comparison, m; higher up the column is below water saturation.
Z_LOW, Z_HIGH = 200.0, 2800.0


def inasFraction(t_c, area):
  """! @brief Frozen fraction of droplets cooled to t_c, with ERF's limits of the freezing temperature.
  @param t_c temperatures, degrees Celsius
  @param area INP surface area, m^2
  @return fraction
  """
  t_c = np.asarray(t_c, dtype=float)
  fraction = 1.0 - np.exp(-area * A0 * np.exp(-A1 * np.maximum(t_c, TFZ_MIN) + A2))
  return np.where(t_c > TFZ_MAX, 0.0, fraction)


def inpArea(mass):
  """! @brief Surface area of a spherical soil grain.
  @param mass kg
  @return m^2
  """
  radius = (3.0 * mass / (4.0 * np.pi * RHO_SOIL)) ** (1.0 / 3.0)
  return 4.0 * np.pi * radius * radius


def binnedDifference(z, frozen, t_c, area):
  """! @brief Frozen fraction minus the INAS curve in each height bin.
  @param z heights of the super-droplets, m
  @param frozen whether each super-droplet is ice
  @param t_c temperature of each super-droplet at its last phase change, degrees Celsius
  @param area INP surface area, m^2
  @return (mean temperatures, differences, frozen fractions, INAS fractions, mean heights) of the bins that hold
          super-droplets, coldest first
  """
  edges = np.arange(Z_LOW, Z_HIGH + 0.5 * BIN_WIDTH, BIN_WIDTH)
  reference = inasFraction(t_c, area)
  index = np.digitize(z, edges) - 1
  rows = []
  for b in reversed(range(len(edges) - 1)):
    inside = index == b
    if np.any(inside):
      fraction, expected = frozen[inside].mean(), reference[inside].mean()
      rows.append((t_c[inside].mean(), fraction - expected, fraction, expected, z[inside].mean()))
  return tuple(np.array(column) for column in zip(*rows, strict=True))


def reduce(run_dir, log_path):
  """! @brief Metrics of one member: frozen fraction minus the INAS curve against temperature.
  @param run_dir run directory of the member
  @param log_path screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  deck = run_dir / "inputs"
  area = inpArea(inputValues(deck, "super_droplets_moisture.injection.aerosol_mean_mass_soil")[0])
  lag = inputValues(deck, "super_droplets_moisture.prescribed_w")[0] * inputValues(deck, "erf.fixed_dt")[0]
  final = plotfiles(run_dir)[-1]
  fields, coords, _ = readPlotfile(final, ["temp"])
  names = ["particle_position_z", "particle_species_mass_ice", "particle_species_mass_H2O"]
  particles = readParticles(final, names)
  z, ice, water = (particles[name] for name in names)
  present = (ice + water) > 0.0
  t_c = np.interp(z[present] - lag, coords["z"], horizontalMean(fields["temp"])) - 273.15
  temperatures, differences, fractions, expected, heights = binnedDifference(z[present], ice[present] > 0.0, t_c, area)
  return {
    "temperature_c": temperatures,
    "frozen_fraction_minus_inas": differences,
    "frozen_fraction": fractions,
    "inas_fraction": expected,
    "z_m": heights,
    "z_m_column": coords["z"],
    "temperature_profile_c": horizontalMean(fields["temp"]) - 273.15,
  }
