"""! @file reduce.py
@brief Ice mass against height in the riming shaft and in the continuous-collection equation.

Ice spheres injected at the top of a column of supercooled droplets fall and collect them,
dm/dz = -K W / v,
with the liquid water content W, the fall speed v of the ice (Boehm, ERF IceBohm) and the riming
kernel K of ERF: the collection efficiency (Beard and Grover 1974, blended with the column fit of
Erfani and Mitchell 2017 for prolate particles) times the collision area, reduced by the area
defect of ice below the material density, times the difference of the fall speeds. The rime has
the density of Heymsfield and Pflaum (1985), and the particle grows as ERF shapes it: along the
polar axis while 1 <= c/a < 1.25 and along the equatorial axes otherwise, so that c/a stays at or
above 1. The reference integrates these equations downward from the injection height. The
environment of the run is frozen (kinematic mode), so each sphere follows the same curve, and
each super-droplet is compared with the reference at its own height.
"""

import math

import numpy as np

from sdmVerify.reduction import inputValues, plotfiles, readParticles, sweepRuns

## ERF constants: gravity, the gas constants of dry air and vapour, and the melting temperature, K.
G, R_D, R_V, T_MELT = 9.81, 287.0, 461.505, 273.15
## Thermal conductivity of air, J m-1 s-1 K-1 (therco).
THERCO = 2.40e-2
## Latent heat of sublimation, J kg-1, material density of ice, kg m-3, and boiling temperature, K, of ERF's ice.
L_SUB, RHO_ICE, T_BOIL = 2.8342e6, 916.80, 373.16
## Density of liquid water, kg m-3.
RHO_WATER = 1000.0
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
## Coefficients of ERF's large-cloud-droplet fall speed (vz_b_x), lowest order first.
VZ_B = (-0.318657e1, 0.9926960, -0.153193e-2, -0.987059e-3, -0.578878e-3, 0.855176e-4, -0.327815e-5)
## Impact-velocity fits of Rasmussen and Heymsfield (1985): upper Reynolds number of the range, lowest
## Stokes number of the fit, coefficients in log10(St), value for St >= 10.
IMPACT_FITS = (
  (20.0, 0.4, (0.1701, 0.7246, 0.2257, -1.13, 0.5756), 0.57),
  (65.0, 0.1, (0.2927, 0.5085, -0.03453, -0.2184, 0.03595), 0.59),
  (200.0, 0.1, (0.3272, 0.4907, -0.09452, -0.1906, 0.07105), 0.61),
  (math.inf, 0.1, (0.356, 0.4738, -0.1233, -0.1618, 0.08087), 0.63),
)
## Ratio of the gas constants that the sounding uses for the mixing ratio.
SOUNDING_EPS = 0.622
## Temperature of the column, K, and surface pressure, Pa.
T_COLUMN, P_SURFACE = 273.15 - 10.0, 1.0e5
## Height step of the reference, m.
DZ_REFERENCE = 0.5
## Width of the height bins of the run, m.
BIN_WIDTH = 20.0


def saturationPressureWater(temperature):
  """! @brief Saturation vapour pressure over water of the sounding (Bolton), hPa.
  @param temperature K
  @return hPa
  """
  t_c = temperature - T_MELT
  return 6.112 * math.exp(17.67 * t_c / (t_c + 243.5))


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
  """! @brief Dynamic viscosity of air below the melting point (viscCoeff), Pa s.
  @param temperature K
  @return Pa s
  """
  t_c = temperature - T_MELT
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


def iceVelocity(mass, a, c, density, temperature):
  """! @brief Terminal velocity of an ice spheroid (IceBohm), m s-1.
  @param mass kg
  @param a equatorial radius, m
  @param c polar radius, m
  @param density dry air density, kg m-3
  @param temperature K
  @return m s-1
  """
  mu = viscosity(temperature)
  phi = c / a
  rho_ice = mass / (4.0 / 3.0 * math.pi * a * a * c)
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
  return mu * reynolds / (density * 2.0 * a)


def dropletVelocity(radius, density, pressure, temperature):
  """! @brief Terminal velocity of a droplet of 9.5 to 535 um radius (CloudRainShima), m s-1.
  @param radius m
  @param density dry air density, kg m-3
  @param pressure Pa
  @param temperature K
  @return m s-1
  """
  mu = 10.0 * viscosity(temperature)  # poise
  diameter = 200.0 * radius  # cm
  rho_air = density / 1000.0  # g cm-3
  mean_free_path = 6.62e-6 * (mu / 1.818e-4) * (1013.25 / (pressure / 100.0)) * math.sqrt(temperature / 293.15)
  n_da = rho_air * 4.0 * G * 100.0 * (RHO_WATER / 1000.0 - rho_air) / (3.0 * mu * mu) * diameter**3
  x = math.log(n_da)
  y = sum(coefficient * x**order for order, coefficient in enumerate(VZ_B))
  reynolds = (1.0 + 2.510 * mean_free_path / diameter) * math.exp(y)
  return mu * reynolds / (rho_air * diameter) / 100.0


def beardGrover(size_ratio, reynolds, froude):
  """! @brief Riming efficiency of Beard and Grover (1974).
  @param size_ratio droplet radius over equivalent ice radius
  @param reynolds Reynolds number of the ice
  @param froude mixed Froude number
  @return efficiency
  """
  if reynolds > 400.0:
    k_0 = 0.21
  else:
    f = math.log(reynolds)
    k_0 = math.exp(-0.1007 - 0.358 * f + 0.0261 * f * f)
  z = math.log(froude / k_0)
  y_c0 = 2.0 / math.pi * math.atan(max(0.1465 + 1.302 * z - 0.607 * z * z + 0.293 * z**3, 0.0))
  return (y_c0 + size_ratio) ** 2 / (1.0 + size_ratio) ** 2


def columnEfficiency(reynolds, froude):
  """! @brief Riming efficiency of columnar crystals (ErfaniMitchell2017_Column).
  @param reynolds Reynolds number across the column
  @param froude mixed Froude number
  @return efficiency
  """
  if reynolds < 0.2:
    return 0.0
  re_l, fr_l = min(reynolds, 20.0), min(froude, 20.0)
  if re_l <= 2.0:
    k_t = 0.0251 * re_l * re_l - 0.0144 * re_l + 0.811
  else:
    k_t = -0.0003 * re_l**3 + 0.0124 * re_l * re_l - 0.1634 * re_l + 1.0075
  if re_l <= 1.7:
    peak, k_c = 0.7422 * re_l**0.2111, 0.7797 * re_l**-0.009
  else:
    peak, k_c = 0.8025 * re_l**0.0604, 1.0916 * re_l**-0.635
  if fr_l <= k_t:
    square = -0.0121 if re_l <= 3.0 else -0.0005
    linear, constant = (0.1297, 0.0598) if re_l <= 3.0 else (0.1028, 0.0359)
    return 0.787 * fr_l**0.988 * (square * re_l * re_l + linear * re_l + constant)
  t = math.log10(fr_l / k_c) - math.sqrt(3.5)
  return peak * math.sqrt(max(1.0 - t * t / 3.5, 0.0))


def rimingKernel(mass, a, c, v_ice, r_drop, v_drop, density, temperature):
  """! @brief Kernel of a prolate or spherical ice particle collecting a smaller droplet, m3 s-1.
  @param mass ice mass, kg
  @param a equatorial radius, m
  @param c polar radius, m (at least a)
  @param v_ice terminal velocity of the ice, m s-1
  @param r_drop droplet radius, m
  @param v_drop terminal velocity of the droplet, m s-1
  @param density moist air density, kg m-3
  @param temperature K
  @return m3 s-1
  """
  mu = viscosity(temperature)
  max_radius = max(a, c)
  reynolds = density * 2.0 * max_radius * v_ice / mu
  froude = abs((v_ice - v_drop) * v_drop) / (max_radius * G)
  phi = c / a
  efficiency = beardGrover(r_drop / np.cbrt(a * a * c), reynolds, froude)
  column = columnEfficiency(density * 2.0 * a * v_ice / mu, froude)
  efficiency = efficiency / phi + (1.0 - 1.0 / phi) * column
  ellipse = math.pi * a * max_radius
  area = ellipse * (mass / (4.0 / 3.0 * math.pi * a * a * c) / RHO_ICE) ** math.exp(-phi)
  collision_area = math.pi * (r_drop + a) * (r_drop + max_radius) - (ellipse - area)
  return efficiency * collision_area * abs(v_ice - v_drop)


def rimeDensity(r_drop, a, c, v_drop, v_ice, density, temperature, pressure, qv):
  """! @brief Rime density of Heymsfield and Pflaum (rimeDensity_HeymsfieldPflaum1985), kg m-3.
  @param r_drop droplet radius, m
  @param a equatorial radius of the ice, m
  @param c polar radius of the ice, m
  @param v_drop terminal velocity of the droplet, m s-1
  @param v_ice terminal velocity of the ice, m s-1
  @param density moist air density, kg m-3
  @param temperature K
  @param pressure Pa
  @param qv water vapour mixing ratio
  @return kg m-3
  """
  mu = viscosity(temperature)
  reynolds = density * 2.0 * max(a, c) * v_ice / mu
  stokes = 2.0 * v_ice * r_drop * r_drop * RHO_WATER / (9.0 * mu * np.cbrt(a * a * c))
  _, lowest, fit, high = next(entry for entry in IMPACT_FITS if reynolds < entry[0])
  if stokes < lowest:
    ratio = 0.0
  elif stokes < 10.0:
    ratio = max(sum(coefficient * math.log10(stokes) ** order for order, coefficient in enumerate(fit)), 0.0)
  else:
    ratio = high
  # surface temperature of the riming ice (iceSurfaceTemperature)
  e_s = saturationPressureIce(temperature)
  q_sat = R_D / R_V * e_s / max(e_s, pressure - e_s)
  d_v = diffusivity(temperature, pressure)
  f_k = (L_SUB / (R_V * temperature) - 1.0) * (L_SUB / (THERCO * temperature))
  f_d = R_V * temperature / (d_v * e_s)
  t_surface = temperature + L_SUB * d_v / THERCO * (qv / q_sat - 1.0) / (d_v * (f_k + f_d))
  t_s = min(-0.01, t_surface - T_MELT)
  y = -r_drop * 1.0e6 * abs(v_ice - v_drop) * ratio / t_s
  if t_s <= -5.0 or y < 1.6:
    rho = 0.30 * y**0.44
  else:
    y = min(y, 3.5)
    rho = math.exp(-0.03115 - 1.7030 * y + 0.9116 * y * y - 0.1224 * y**3)
  return min(0.91, max(rho, 0.1)) * 1000.0


def grow(a, c, added_volume):
  """! @brief Radii after riming (rime_update_attribs; the droplet is far smaller than the ice).
  @param a equatorial radius, m
  @param c polar radius, m
  @param added_volume rime volume, m3
  @return (a, c)
  """
  volume = 4.0 / 3.0 * math.pi * a * a * c + added_volume
  if 1.0 <= c / a < 1.25:
    return a, volume / (4.0 / 3.0 * math.pi * a * a)
  return math.sqrt(volume / (4.0 / 3.0 * math.pi * c)), c


def rimingProfile(lwc, r_drop, mass0, z_start, column_top, dz=DZ_REFERENCE):
  """! @brief Mass ratio against height of one ice sphere falling from z_start (forward Euler in height).
  @param lwc liquid water content, kg m-3
  @param r_drop droplet radius, m
  @param mass0 injected ice mass, kg
  @param z_start injection height, m
  @param column_top top of the column, m
  @param dz height step, m
  @return (heights m, mass ratios m/mass0), from z_start downward
  """
  temperature = T_COLUMN
  e_s = 100.0 * saturationPressureWater(temperature)
  level_heights = np.linspace(0.0, column_top, round(column_top / 10.0) + 1)
  levels = P_SURFACE * np.exp(-G * level_heights / (R_D * temperature))
  z, mass = z_start, mass0
  a = c = np.cbrt(mass0 / (4.0 / 3.0 * math.pi * RHO_ICE))
  heights, ratios = [z], [1.0]
  while z > 0.0:
    pressure = float(np.interp(z, level_heights, levels))
    qv = SOUNDING_EPS * e_s / (pressure - e_s)
    dry_density = pressure / (R_D * temperature * (1.0 + R_V / R_D * qv))
    moist_density = (1.0 + qv) * dry_density
    v_ice = iceVelocity(mass, a, c, dry_density, temperature)
    v_drop = dropletVelocity(r_drop, dry_density, pressure, temperature)
    kernel = rimingKernel(mass, a, c, v_ice, r_drop, v_drop, moist_density, temperature)
    added = kernel * lwc * dz / v_ice
    rho_rime = rimeDensity(r_drop, a, c, v_drop, v_ice, moist_density, temperature, pressure, qv)
    mass += added
    a, c = grow(a, c, added / rho_rime)
    z -= dz
    heights.append(z)
    ratios.append(mass / mass0)
  return np.array(heights), np.array(ratios)


def binnedDifference(z, mass_ice, mass0, heights, ratios, column_top):
  """! @brief Mean in each height bin of the mass ratio of the super-droplets with ice minus the reference.
  @param z heights of the super-droplets, m
  @param mass_ice their ice masses, kg
  @param mass0 injected ice mass, kg
  @param heights heights of the reference, m, decreasing
  @param ratios mass ratios of the reference
  @param column_top top of the column, m
  @return (mean heights m, mean differences, mean mass ratios of the run, mean ratios of the reference) of the
          bins that hold ice
  """
  ice = mass_ice > 0.0
  z_ice = z[ice]
  ratio = mass_ice[ice] / mass0
  reference_at = np.interp(z_ice, heights[::-1], ratios[::-1])
  difference = ratio - reference_at
  index = np.digitize(z_ice, np.arange(0.0, column_top + 0.5 * BIN_WIDTH, BIN_WIDTH))
  filled = np.unique(index)
  return tuple(np.array([v[index == b].mean() for b in filled]) for v in (z_ice, difference, ratio, reference_at))


def reduce(run_dir, log_path):
  """! @brief Metrics of one member: mass ratio of the run minus the reference, against height.
  @param run_dir run directory of the member, one subdirectory per liquid water content
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  metrics = {}
  for point, (point_dir, _) in sweepRuns(run_dir, log_path).items():
    deck = point_dir / "inputs"
    prefix = "super_droplets_moisture."
    mass0 = inputValues(deck, f"{prefix}injection.species_mean_mass_ice")[0]
    drop_mass = inputValues(deck, f"{prefix}initial_species_mean_mass_H2O")[0]
    r_drop = np.cbrt(drop_mass / (4.0 / 3.0 * math.pi * RHO_WATER))
    z_start = 0.5 * (
      inputValues(deck, f"{prefix}injection.particle_box_lo")[2]
      + inputValues(deck, f"{prefix}injection.particle_box_hi")[2]
    )
    column_top = inputValues(deck, "geometry.prob_hi")[2]
    lwc = 1.0e-4 * int(point.removeprefix("LWC"))  # LWC07 is 0.7 g m-3
    particles = readParticles(plotfiles(point_dir)[-1], ["particle_position_z", "particle_species_mass_ice"])
    heights, ratios = rimingProfile(lwc, r_drop, mass0, z_start, column_top)
    z, difference, ratio, reference = binnedDifference(
      particles["particle_position_z"], particles["particle_species_mass_ice"], mass0, heights, ratios, column_top
    )
    metrics[f"z_{point}"] = z
    metrics[f"mass_ratio_minus_ode_{point}"] = difference
    metrics[f"mass_ratio_{point}"] = ratio
    metrics[f"mass_ratio_ode_{point}"] = reference
  return metrics
