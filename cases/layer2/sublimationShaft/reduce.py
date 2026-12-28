"""! @file reduce.py
@brief Ice mass against height in the sublimation shaft and in the equation of one falling sphere.

Ice spheres injected at the top of an isothermal column, subsaturated over ice, fall at the
terminal velocity of Boehm (ERF IceBohm) and lose mass by vapour diffusion,
dm/dt = 4 pi C (S - 1) f / (F_k + F_d),
with the capacitance C, the ventilation factor f and the heat and vapour resistances F_k and F_d
as ERF implements them (dMdt::rhs_func). A sublimating sphere keeps its density, so it stays a
sphere. The reference integrates this equation downward in height from the middle of the injection
box, with ERF's constants. The environment of the run is frozen (kinematic mode), so the profile
is steady once the first spheres have crossed the column.
"""

import math

import numpy as np

from sdmVerify.reduction import inputValues, plotfiles, readParticles, sweepRuns

## ERF constants: gravity and the gas constants of dry air and vapour.
G, R_D, R_V = 9.81, 287.0, 461.505
## Thermal conductivity of air, J m-1 s-1 K-1 (therco).
THERCO = 2.40e-2
## Latent heat of sublimation, J kg-1, material density of ice, kg m-3, and boiling temperature, K, of ERF's ice.
L_SUB, RHO_ICE, T_BOIL = 2.8342e6, 916.80, 373.16
## Constants of the Chapman-Enskog diffusivity (ERF_MaterialProperties.H).
N_AVOGADRO, K_BOLTZMANN = 6.02214076e23, 1.380649e-23
## Molar masses of vapour and air, kg mol-1, length scale, m, and temperature parameter, K, of air.
MW_VAPOUR, MW_AIR, SIGMA_AIR, EPS_AIR_K = 1.802e-2, 0.0289647, 3.62e-10, 97.0
## Flatau et al. (1992) polynomial of erf_esati, hPa, in T - 273.16 K.
FLATAU_ICE = (
  6.11147274,
  0.503160820,
  0.188439774e-1,
  0.420895665e-3,
  0.615021634e-5,
  0.602588177e-7,
  0.385852041e-9,
  0.146898966e-11,
  0.252751365e-14,
)
## Ratio of the gas constants that the soundings use for the mixing ratio.
SOUNDING_EPS = 0.622
## Temperature of the column, K, and surface pressure, Pa.
T_COLUMN, P_SURFACE = 273.15 - 15.0, 1.0e5
## Height step of the reference, m, and of its hydrostatic pressure, m.
DZ_REFERENCE, DZ_PRESSURE = 2.0, 10.0
## Width of the height bins of the run, m.
BIN_WIDTH = 20.0
## Bins where the reference mass fraction is below this are not compared.
MIN_FRACTION = 0.05


def saturationPressureIce(temperature):
  """! @brief Saturation vapour pressure over ice (erf_esati), Pa, for temperatures below 273.16 K.
  @param temperature K
  @return Pa
  """
  d_t = temperature - 273.16
  value = FLATAU_ICE[-1]
  for coefficient in reversed(FLATAU_ICE[:-1]):
    value = coefficient + d_t * value
  return 100.0 * value


def viscosity(temperature):
  """! @brief Dynamic viscosity of air (viscCoeff), Pa s.
  @param temperature K
  @return Pa s
  """
  t_c = temperature - 273.15
  return (1.7180 + 4.9e-3 * t_c - (1.2e-5 * t_c * t_c if t_c < 0.0 else 0.0)) * 1.0e-5


def diffusivity(temperature, pressure):
  """! @brief Molecular diffusivity of vapour over ice (coeffMolecularDiffusion), m2 s-1.
  @param temperature K
  @param pressure Pa
  @return m2 s-1
  """
  sigma = 1.18e-8 * np.cbrt(MW_VAPOUR / RHO_ICE)
  sigma_v_air = 0.5 * (sigma + SIGMA_AIR)
  t_star = temperature / math.sqrt(1.15 * T_BOIL * EPS_AIR_K)
  omega = (
    1.06036 / t_star**0.1561
    + 0.193 / math.exp(0.47635 * t_star)
    + 1.03587 / math.exp(1.52996 * t_star)
    + 1.76474 / math.exp(3.89411 * t_star)
  )
  energy = K_BOLTZMANN * temperature
  numerator = 3.0 * energy * math.sqrt(energy) * math.sqrt(N_AVOGADRO / MW_VAPOUR + N_AVOGADRO / MW_AIR)
  return numerator / (8.0 * math.sqrt(2.0 * math.pi) * pressure * sigma_v_air * sigma_v_air * omega)


def terminalVelocity(mass, radius, density, temperature):
  """! @brief Terminal velocity of an ice sphere of material density (IceBohm with aspect ratio 1), m s-1.
  @param mass kg
  @param radius m
  @param density dry air density, kg m-3
  @param temperature K
  @return m s-1
  """
  mu = viscosity(temperature)
  phi = 1.0
  rho_ice = mass / (4.0 / 3.0 * math.pi * radius**3)
  q = math.exp(math.exp(-phi) * math.log(rho_ice / RHO_ICE))
  x = 8.0 * mass * G * density / (math.pi * mu * mu * max(phi, 1.0) * max(math.sqrt(math.sqrt(q)), q))
  x_0 = 2.8e6
  x_p = x * (1.0 + (x / x_0) ** 2) / (1.0 + 1.6 * (x / x_0) ** 2)
  k = min(max(0.82 + 0.18 * phi, 0.85), min(0.37 + 0.63 / math.sqrt(phi), 1.33 / (max(math.log(phi), 0.0) + 1.19)))
  gamma_shape = max(1.0, min(1.98, 3.76 - 8.41 * phi + 9.18 * phi * phi - 3.53 * phi**3))
  c_dps = max(0.292 * k * gamma_shape, 0.492 - 0.2 / math.sqrt(phi))
  c_dp = max(1.0, q * (1.46 * q - 0.46)) * c_dps
  c_do = 4.5 * k * k * max(phi, 1.0)
  beta = math.sqrt(1.0 + c_dp / (6.0 * k) * math.sqrt(x_p / c_dp)) - 1.0
  gamma = (c_do - c_dp) / (4.0 * c_dp)
  t_1 = 1.0 + 2.0 * beta * math.exp(-beta * gamma) / ((2.0 + beta) * (1.0 + beta))
  reynolds = 6.0 * k / c_dp * beta * beta * t_1
  return mu * reynolds / (density * 2.0 * radius)


def massRate(radius, v_term, sat_ratio, density, temperature, pressure):
  """! @brief dm/dt of an ice sphere (dMdt::rhs_func; the capacitance of a sphere is its radius), kg s-1.
  @param radius m
  @param v_term terminal velocity, m s-1
  @param sat_ratio saturation ratio over ice
  @param density moist air density, kg m-3
  @param temperature K
  @param pressure Pa
  @return kg s-1
  """
  mu = viscosity(temperature)
  d_v = diffusivity(temperature, pressure)
  x_vent = np.cbrt(mu / (density * d_v)) * math.sqrt(density * 2.0 * radius * v_term / mu)
  vent = 1.0 + 0.14 * x_vent * x_vent if x_vent <= 1.0 else 0.86 + 0.28 * x_vent
  f_k = (L_SUB / (R_V * temperature) - 1.0) * (L_SUB / (THERCO * temperature))
  f_d = R_V * temperature / (d_v * saturationPressureIce(temperature))
  return 4.0 * math.pi * radius * (sat_ratio - 1.0) * vent / (f_k + f_d)


def sublimationProfile(rh_percent, mass0, z_start, column_top, dz=DZ_REFERENCE):
  """! @brief Mass fraction against height of one sphere falling from z_start (forward Euler in height).
  @param rh_percent relative humidity over ice of the sounding, percent
  @param mass0 initial ice mass, kg
  @param z_start initial height, m
  @param column_top top of the column, m
  @param dz height step, m
  @return (heights m, mass fractions), from z_start downward
  """
  temperature = T_COLUMN
  e_s = saturationPressureIce(temperature)
  rd_over_rv = R_D / R_V
  levels = [P_SURFACE]
  for _ in range(round(column_top / DZ_PRESSURE)):
    levels.append(levels[-1] * math.exp(-G * DZ_PRESSURE / (R_D * temperature)))
  level_heights = DZ_PRESSURE * np.arange(len(levels))
  sat_ratio = rh_percent / 100.0 * SOUNDING_EPS / rd_over_rv
  z, mass = z_start, mass0
  heights, fractions = [z], [1.0]
  while z > 0.0 and mass > 1.0e-3 * mass0:
    radius = (3.0 * mass / (4.0 * math.pi * RHO_ICE)) ** (1.0 / 3.0)
    pressure = float(np.interp(z, level_heights, levels))
    qv = rh_percent / 100.0 * SOUNDING_EPS * e_s / (pressure - e_s)
    dry_density = pressure / (R_D * temperature * (1.0 + qv / rd_over_rv))
    v_term = terminalVelocity(mass, radius, dry_density, temperature)
    rate = massRate(radius, v_term, sat_ratio, (1.0 + qv) * dry_density, temperature, pressure)
    mass = max(mass + rate * dz / v_term, 0.0)
    z -= dz
    heights.append(z)
    fractions.append(mass / mass0)
  return np.array(heights), np.array(fractions)


def binnedFraction(z, mass_ice, mass0, column_top):
  """! @brief Mean ice mass fraction of the super-droplets with ice in each height bin.
  @param z heights of the super-droplets, m
  @param mass_ice their ice masses, kg
  @param mass0 injected ice mass, kg
  @param column_top top of the column, m
  @return (bin centres m, mean fractions) of the bins that hold ice
  """
  edges = np.arange(0.0, column_top + 0.5 * BIN_WIDTH, BIN_WIDTH)
  ice = mass_ice > 0.0
  index = np.digitize(z[ice], edges) - 1
  filled = [b for b in range(len(edges) - 1) if np.any(index == b)]
  centres = np.array([0.5 * (edges[b] + edges[b + 1]) for b in filled])
  return centres, np.array([(mass_ice[ice][index == b] / mass0).mean() for b in filled])


def reduce(run_dir, log_path):
  """! @brief Metrics of one member: mass fraction of the run minus the reference, against height.
  @param run_dir run directory of the member, one subdirectory per humidity
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  metrics = {}
  for point, (point_dir, _) in sweepRuns(run_dir, log_path).items():
    deck = point_dir / "inputs"
    prefix = "super_droplets_moisture.injection."
    mass0 = inputValues(deck, f"{prefix}species_mean_mass_ice")[0]
    z_start = 0.5 * (
      inputValues(deck, f"{prefix}particle_box_lo")[2] + inputValues(deck, f"{prefix}particle_box_hi")[2]
    )
    column_top = inputValues(deck, "geometry.prob_hi")[2]
    particles = readParticles(plotfiles(point_dir)[-1], ["particle_position_z", "particle_species_mass_ice"])
    centres, fraction = binnedFraction(
      particles["particle_position_z"], particles["particle_species_mass_ice"], mass0, column_top
    )
    heights, reference = sublimationProfile(float(point.removeprefix("RH")), mass0, z_start, column_top)
    reference_at = np.interp(centres, heights[::-1], reference[::-1])
    compared = (reference_at >= MIN_FRACTION) & (centres <= z_start)
    metrics[f"z_{point}"] = centres[compared]
    metrics[f"ice_fraction_minus_ode_{point}"] = fraction[compared] - reference_at[compared]
    metrics[f"ice_fraction_{point}"] = fraction[compared]
    metrics[f"ice_fraction_ode_{point}"] = reference_at[compared]
  return metrics
