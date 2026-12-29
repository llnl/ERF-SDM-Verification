"""! @file reduce.py
@brief Melted fraction of falling snowflakes against depth below the 0 C level and the melt-rate equation.

Ice flakes of low apparent density are injected at the top of a column that is at 0 C there and
warms downward. A flake with an ice core melts at the rate of Seifert and Beheng (2006, Eq. 72),
as ERF implements it (dMdt::meltRate):
dm_i/dt = -(4 pi C / L_f) f [K_a (T - T0) + (L_v D_v / R_v) (e_inf / T - e_sw(T0) / T0)],
with the capacitance C (the radius of the spherical ice core, which keeps its apparent density)
and the ventilation factor f. The meltwater stays on the flake, whose fall speed blends the speed
of the ice core (Boehm, ERF IceBohm) and that of the raindrop of the flake's mass
(CloudRainShima) with the weight of Frick et al. (2013). The reference integrates dm_i/dz = the
melt rate over the fall speed downward from the middle of the injection box, in the horizontal
mean state of the last plotfile. The environment of the run is frozen (kinematic mode), so the
profile is steady once the first flakes have crossed the column.
"""

import math

import numpy as np

from sdmVerify.reduction import inputValues, plotfiles, readParticles, readPlotfile, sweepRuns

## ERF constants: gravity, gas constants of dry air and vapour.
G, R_D, R_V = 9.81, 287.0, 461.505
## Latent heats of vaporization and fusion, J kg-1.
L_V, L_FUS = 2.5e6, 3.337e5
## Thermal conductivity of air, J m-1 s-1 K-1, and diffusivity of vapour, m2 s-1, of the melt rate.
K_A, D_V = 2.40e-2, 2.21e-5
## Melting temperature, K.
T_MELT = 273.15
## Material densities of ice and water, kg m-3.
RHO_ICE, RHO_WATER = 916.80, 1000.0
## Ice mass below which ERF turns a flake into a drop, kg.
ICE_MASS_MIN = 3.8403e-24
## Apparent density of the injected flakes, kg m-3.
RHO_FLAKE = 20.0
## Flatau et al. (1992) polynomial of erf_esatw, hPa, in T - 273.16 K.
FLATAU = (
  6.11239921,
  0.443987641,
  0.142986287e-1,
  0.264847430e-3,
  0.302950461e-5,
  0.206739458e-7,
  0.640689451e-10,
  -0.952447341e-13,
  -0.976195544e-15,
)
## Polynomial in ln(Bond number) of the large-raindrop Reynolds number (TerminalVelocity::vz_c_x).
RAIN_FIT = (-0.500015e1, 0.523778e1, -0.204914e1, 0.475294, -0.542819e-1, 0.238449e-2)
## Height step of the reference, m.
DZ_REFERENCE = 1.0
## Width of the depth bins of the run, m.
BIN_WIDTH = 20.0
## Depth below the 0 C level at which 99 % of the flake mass has melted in Mitra et al. (1990), m, by sweep point.
MITRA_DEPTH_99 = {"D10_RH100_L06": 450.0, "D10_RH90_L06": 550.0}
## Edges of the melt-fraction bins of the fall speed.
MELT_FRACTION_EDGES = np.linspace(0.0, 1.0, 26)
## Melt fractions below and above which a flake counts as dry or as a drop, for the end speeds of the blend.
DRY_DROP_LIMITS = (0.05, 0.95)


def saturationPressure(temperature):
  """! @brief Saturation vapour pressure over water, Pa (Flatau branch of erf_esatw).
  @param temperature K
  @return Pa
  """
  return 100.0 * float(np.polynomial.polynomial.polyval(temperature - 273.16, FLATAU))


def viscosity(temperature):
  """! @brief Dynamic viscosity of air (viscCoeff), Pa s.
  @param temperature K
  @return Pa s
  """
  t_c = temperature - 273.15
  return (1.7180 + 4.9e-3 * t_c - (1.2e-5 * t_c * t_c if t_c < 0.0 else 0.0)) * 1.0e-5


def coreRadius(mass_ice):
  """! @brief Radius of the spherical ice core of a flake, m.
  @param mass_ice kg
  @return m
  """
  return (mass_ice / (4.0 / 3.0 * math.pi * RHO_FLAKE)) ** (1.0 / 3.0)


def iceVelocity(mass, radius, density, temperature):
  """! @brief Terminal velocity of a spherical ice particle of apparent density RHO_FLAKE (IceBohm), m s-1.
  @param mass kg
  @param radius m
  @param density dry air density, kg m-3
  @param temperature K
  @return m s-1
  """
  mu = viscosity(temperature)
  phi = 1.0
  rho_particle = mass / (4.0 / 3.0 * math.pi * radius**3)
  q = math.exp(math.exp(-phi) * math.log(rho_particle / RHO_ICE))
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


def rainVelocity(mass, density, temperature):
  """! @brief Terminal velocity of a raindrop above 1.07 mm diameter and above 267.5 K (CloudRainShima), m s-1.
  @param mass mass of the drop, kg
  @param density dry air density, kg m-3
  @param temperature K
  @return m s-1
  """
  diameter_cm = 200.0 * min((mass / (4.0 / 3.0 * math.pi * RHO_WATER)) ** (1.0 / 3.0), 0.004)
  if diameter_cm < 0.107:
    raise ValueError(f"raindrop of {diameter_cm} cm is outside the large-drop fit")
  rho_air = density / 1000.0
  gravity_density = 100.0 * G * (RHO_WATER / 1000.0 - rho_air)
  mu = 10.0 * viscosity(temperature)  # g cm-1 s-1
  tau = 1.0 - temperature / 647.0960
  sigma = 1.0e3 * 0.2358 * math.exp(1.2560 * math.log(tau)) * (1.0 - 0.6250 * tau)
  bond = 4.0 * gravity_density / (3.0 * sigma) * diameter_cm * diameter_cm
  property_number = (rho_air**2 * sigma**3 / (gravity_density * mu**4)) ** (1.0 / 6.0)
  fit = float(np.polynomial.polynomial.polyval(math.log(bond * property_number), RAIN_FIT))
  return mu * property_number * math.exp(fit) / (rho_air * diameter_cm) / 100.0


def fallSpeed(mass_ice, mass0, density, temperature):
  """! @brief Fall speed of a flake with ice mass mass_ice and meltwater mass0 - mass_ice, m s-1.
  @param mass_ice kg
  @param mass0 total mass of the flake, kg
  @param density dry air density, kg m-3
  @param temperature K
  @return m s-1
  """
  if mass_ice <= ICE_MASS_MIN:
    return rainVelocity(mass0, density, temperature)
  v_ice = iceVelocity(mass_ice, coreRadius(mass_ice), density, temperature)
  ell = (mass0 - mass_ice) / mass0
  if ell <= 0.0:
    return v_ice
  return v_ice + (rainVelocity(mass0, density, temperature) - v_ice) * (0.246 * ell + 0.754 * ell**7)


def meltRate(mass_ice, v_term, temperature, sat_ratio, rho_moist):
  """! @brief dm_i/dt of a flake (dMdt::meltRate), kg s-1; zero without ice, below 0 C and when not melting.
  @param mass_ice kg
  @param v_term terminal velocity, m s-1
  @param temperature K
  @param sat_ratio vapour mixing ratio over its saturation value over water
  @param rho_moist moist air density, kg m-3
  @return kg s-1
  """
  if mass_ice <= ICE_MASS_MIN or temperature <= T_MELT:
    return 0.0
  radius = coreRadius(mass_ice)
  mu = viscosity(temperature)
  x_vent = np.cbrt(mu / (rho_moist * D_V)) * math.sqrt(rho_moist * 2.0 * radius * v_term / mu)
  vent = 1.0 + 0.14 * x_vent * x_vent if x_vent <= 1.0 else 0.86 + 0.28 * x_vent
  e_inf = sat_ratio * saturationPressure(temperature)
  heat = K_A * vent * (temperature - T_MELT)
  heat += (L_V * D_V / R_V) * (e_inf / temperature - saturationPressure(T_MELT) / T_MELT) * vent
  return min(-(4.0 * math.pi * radius / L_FUS) * heat, 0.0)


def airState(z, profile):
  """! @brief Air at one height, linear between the cell centres of the profile.
  @param z height, m
  @param profile dictionary of 1-d arrays z (m), temp (K), pressure (Pa), qv, density (dry, kg m-3)
  @return (temperature, saturation ratio over water, dry density, moist density)
  """
  temperature, pressure, qv, density = (
    float(np.interp(z, profile["z"], profile[name])) for name in ("temp", "pressure", "qv", "density")
  )
  e_s = saturationPressure(temperature)
  qsat = R_D / R_V * e_s / max(e_s, pressure - e_s)
  return temperature, qv / qsat, density, (1.0 + qv) * density


def massGradient(z, mass_ice, mass0, profile):
  """! @brief Ice mass lost per metre of fall, kg m-1 (not positive).
  @param z height, m
  @param mass_ice kg
  @param mass0 total mass of the flake, kg
  @param profile air profile of airState
  @return kg m-1
  """
  if mass_ice <= ICE_MASS_MIN:
    return 0.0
  temperature, sat_ratio, density, rho_moist = airState(z, profile)
  v_term = fallSpeed(mass_ice, mass0, density, temperature)
  return meltRate(mass_ice, v_term, temperature, sat_ratio, rho_moist) / v_term


def meltProfile(mass0, z_start, profile, dz=DZ_REFERENCE):
  """! @brief Ice mass fraction against height of one flake falling from z_start to the ground (RK4 in height).
  @param mass0 injected ice mass, kg
  @param z_start initial height, m
  @param profile air profile of airState
  @param dz height step, m
  @return (heights m, ice mass fractions), from z_start downward
  """
  z, mass = z_start, mass0
  heights, fractions = [z], [1.0]
  while z > 0.0:
    k1 = massGradient(z, mass, mass0, profile)
    k2 = massGradient(z - 0.5 * dz, max(mass + 0.5 * dz * k1, 0.0), mass0, profile)
    k3 = massGradient(z - 0.5 * dz, max(mass + 0.5 * dz * k2, 0.0), mass0, profile)
    k4 = massGradient(z - dz, max(mass + dz * k3, 0.0), mass0, profile)
    mass = max(mass + dz / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4), 0.0)
    z -= dz
    heights.append(z)
    fractions.append(mass / mass0 if mass > ICE_MASS_MIN else 0.0)
  return np.array(heights), np.array(fractions)


def binnedDifference(z, mass_ice, mass0, column_top, reference):
  """! @brief Ice mass fraction of the super-droplets minus the reference at their heights, in depth bins.
  @param z heights of the super-droplets, m
  @param mass_ice their ice masses, kg
  @param mass0 injected ice mass, kg
  @param column_top top of the column (the 0 C level), m
  @param reference (heights, fractions) of meltProfile
  @return (bin centres in depth below the top, m, mean differences, mean ice mass fractions of the run,
          mean fractions of the reference) of the bins that hold flakes
  """
  heights, fractions = reference
  reference_at = np.interp(z, heights[::-1], fractions[::-1])
  difference = mass_ice / mass0 - reference_at
  depth = column_top - z
  edges = np.arange(0.0, column_top + 0.5 * BIN_WIDTH, BIN_WIDTH)
  index = np.digitize(depth, edges) - 1
  filled = [b for b in range(len(edges) - 1) if np.any(index == b)]
  centres = np.array([0.5 * (edges[b] + edges[b + 1]) for b in filled])
  means = [np.array([v[index == b].mean() for b in filled]) for v in (difference, mass_ice / mass0, reference_at)]
  return centres, *means


def frickWeight(melt_fraction):
  """! @brief Weight of the drop speed in the fall speed of a melting flake, Frick et al. (2013).
  @param melt_fraction liquid mass over total mass
  @return weight between 0 and 1
  """
  return 0.246 * melt_fraction + 0.754 * melt_fraction**7


def fallSpeedByMeltFraction(mass_ice, mass_water, fall_speed):
  """! @brief Mean fall speed in melt-fraction bins, with the Frick et al. (2013) blend between the end speeds.

  The end speeds are the mean fall speeds of the flakes that are nearly dry and nearly melted. The blend
  is drawn with fixed end speeds and with a shrinking ice core, whose speed scales as (1 - l) to the 1/6.
  @param mass_ice ice masses of the super-droplets, kg
  @param mass_water their liquid masses, kg
  @param fall_speed their fall speeds, m/s
  @return (bin centres, mean fall speeds with NaN in empty bins, blend with a shrinking core, blend with
          fixed end speeds)
  """
  total = mass_ice + mass_water
  keep = total > 0.0
  fraction, speed = mass_water[keep] / total[keep], fall_speed[keep]
  dry = speed[fraction < DRY_DROP_LIMITS[0]].mean() if np.any(fraction < DRY_DROP_LIMITS[0]) else np.nan
  drop = speed[fraction > DRY_DROP_LIMITS[1]].mean() if np.any(fraction > DRY_DROP_LIMITS[1]) else np.nan
  centres = 0.5 * (MELT_FRACTION_EDGES[:-1] + MELT_FRACTION_EDGES[1:])
  index = np.clip(np.digitize(fraction, MELT_FRACTION_EDGES) - 1, 0, len(centres) - 1)
  means = np.array([speed[index == b].mean() if np.any(index == b) else np.nan for b in range(len(centres))])
  weight = frickWeight(centres)
  core = dry * (1.0 - centres) ** (1.0 / 6.0) * (1.0 - weight) + weight * drop
  fixed = dry + weight * (drop - dry)
  return centres, means, core, fixed


def flakeMass(point):
  """! @brief Mass of the flakes of a sweep point, from the diameter in its name (D10_... is 10 mm).
  @param point sweep point name
  @return kg
  """
  diameter = 1.0e-3 * float(point.split("_")[0].removeprefix("D"))
  return RHO_FLAKE * math.pi / 6.0 * diameter**3


def reduce(run_dir, log_path):
  """! @brief Metrics of one member: ice mass fraction of the run minus the reference, against depth.
  @param run_dir run directory of the member, one subdirectory per sweep point
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  metrics = {}
  for point, (point_dir, _) in sweepRuns(run_dir, log_path).items():
    deck = point_dir / "inputs"
    prefix = "super_droplets_moisture.injection."
    z_start = 0.5 * (
      inputValues(deck, f"{prefix}particle_box_lo")[2] + inputValues(deck, f"{prefix}particle_box_hi")[2]
    )
    column_top = inputValues(deck, "geometry.prob_hi")[2]
    last = plotfiles(point_dir)[-1]
    data, coords, _ = readPlotfile(last, ["temp", "pressure", "qv", "density"])
    profile = {name: values.mean(axis=(0, 1)) for name, values in data.items()}
    profile["z"] = coords["z"]
    particles = readParticles(
      last,
      ["particle_position_z", "particle_species_mass_ice", "particle_species_mass_H2O", "particle_terminal_velocity"],
    )
    mass0 = flakeMass(point)
    centres, difference, fraction, reference = binnedDifference(
      particles["particle_position_z"],
      particles["particle_species_mass_ice"],
      mass0,
      column_top,
      meltProfile(mass0, z_start, profile),
    )
    metrics[f"depth_{point}"] = centres
    metrics[f"ice_fraction_minus_ode_{point}"] = difference
    metrics[f"ice_fraction_{point}"] = fraction
    metrics[f"ice_fraction_ode_{point}"] = reference
    metrics[f"melted_percent_{point}"] = 100.0 * (1.0 - fraction)
    metrics[f"melted_percent_ode_{point}"] = 100.0 * (1.0 - reference)
    if point in MITRA_DEPTH_99:
      metrics[f"mitra_depth_{point}"] = np.array([MITRA_DEPTH_99[point]])
      metrics["mitra_percent"] = np.array([99.0])
    bins, speed, core, fixed = fallSpeedByMeltFraction(
      particles["particle_species_mass_ice"],
      particles["particle_species_mass_H2O"],
      particles["particle_terminal_velocity"],
    )
    metrics["melt_fraction"] = bins
    metrics[f"fall_speed_{point}"] = speed
    metrics[f"frick_core_{point}"] = core
    metrics[f"frick_fixed_{point}"] = fixed
    metrics[f"z_m_{point}"] = profile["z"]
    metrics[f"temperature_profile_c_{point}"] = profile["temp"] - T_MELT
  return metrics
