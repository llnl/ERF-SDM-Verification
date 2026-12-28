"""! @file reduce.py
@brief Metrics of the melting box: ice mass and melt time against the melt-rate equation.

During melting the only process acting on a super-droplet is the melt rate of Seifert and
Beheng (2006, Eq. 72), as ERF implements it (dMdt::meltRate):
dm_i/dt = -(4 pi C / L_f) [K_a f (T - T0) + (L_v D_v / R_v) (e_inf / T - e_sw(T0) / T0) f],
with the capacitance C of the ice sphere and the ventilation factor f. The reference integrates
this equation with the box state of the run (temperature, humidity, density from a plotfile
written during melting) and the mean terminal velocity, with ERF's constants.
"""

from pathlib import Path

import numpy as np

from sdmVerify.reduction import diagnosticSeries, inputValues, plotfiles, readPlotfile

## ERF constants (ERF_Constants.H, ERF_MicrophysicsConstants.H, ice material density).
R_V = 461.505
L_V = 2.5e6
L_FUS = 3.337e5
K_A = 2.40e-2
D_V = 2.21e-5
T_MELT = 273.15
RHO_ICE = 916.80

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

## The comparison of the ice mass stops when the reference falls below this fraction of m0: ERF
## integrates the melt rate with forward Euler, whose error grows as the particle vanishes (about
## 1 % at 0.3 m0 and 4 % at 0.1 m0 for the time step of the deck).
MIN_FRACTION = 0.3


def saturationPressure(temperature):
  """! @brief Saturation vapour pressure over water, Pa (Flatau branch of erf_esatw).
  @param temperature K
  @return Pa
  """
  return 100.0 * np.polynomial.polynomial.polyval(temperature - 273.16, FLATAU)


def viscosity(temperature):
  """! @brief Dynamic viscosity of air, Pa s (dMdt::viscCoeff).
  @param temperature K
  @return Pa s
  """
  t_c = temperature - 273.15
  return (1.7180 + 4.9e-3 * t_c - (1.2e-5 * t_c * t_c if t_c < 0.0 else 0.0)) * 1.0e-5


def meltRate(mass, temperature, sat_ratio, v_term, rho_moist):
  """! @brief dm_i/dt of a pure-ice sphere, kg s-1 (zero once melted).
  @param mass ice mass, kg
  @param temperature K
  @param sat_ratio saturation ratio over water
  @param v_term terminal velocity, m s-1
  @param rho_moist moist air density, kg m-3
  @return kg s-1
  """
  if mass <= 0.0:
    return 0.0
  radius = np.cbrt(mass / (4.0 / 3.0 * np.pi * RHO_ICE))
  mu = viscosity(temperature)
  x_vent = np.cbrt(mu / (rho_moist * D_V)) * np.sqrt(rho_moist * 2.0 * radius * v_term / mu)
  vent = 1.0 + 0.14 * x_vent**2 if x_vent <= 1.0 else 0.86 + 0.28 * x_vent
  e_inf = sat_ratio * saturationPressure(temperature)
  heat = (
    K_A * vent * (temperature - T_MELT)
    + (L_V * D_V / R_V) * (e_inf / temperature - saturationPressure(T_MELT) / T_MELT) * vent
  )
  return -(4.0 * np.pi * radius / L_FUS) * heat


def theory(mass0, state, t_end, steps=20000):
  """! @brief Ice mass of the melt-rate equation (RK4) and its melt time.
  @param mass0 initial ice mass, kg
  @param state (temperature, sat_ratio, v_term, rho_moist)
  @param t_end end of the integration, s
  @param steps RK4 steps
  @return (times s, masses kg, melt time s or None)
  """
  times = np.linspace(0.0, t_end, steps + 1)
  h = times[1]
  masses = np.empty(steps + 1)
  masses[0] = mass0
  for k in range(steps):
    m = masses[k]
    k1 = meltRate(m, *state)
    k2 = meltRate(max(m + 0.5 * h * k1, 0.0), *state)
    k3 = meltRate(max(m + 0.5 * h * k2, 0.0), *state)
    k4 = meltRate(max(m + h * k3, 0.0), *state)
    masses[k + 1] = max(m + h / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4), 0.0)
  melted = np.nonzero(masses <= 0.0)[0]
  return times, masses, (times[melted[0]] if len(melted) else None)


def reduce(run_dir, log_path):
  """! @brief Metrics of one run.
  @param run_dir run directory
  @param log_path screen output of the run (per-step SDM diagnostics)
  @return dictionary from metric or coordinate name to array
  """
  dt = inputValues(Path(run_dir) / "inputs", "erf.fixed_dt")[0]
  ice = diagnosticSeries(log_path, "ice")
  water = diagnosticSeries(log_path, "H2O")
  v_term = diagnosticSeries(log_path, "terminal velocity [m/s]")
  count = min(len(ice), len(water), len(v_term))
  ice, water, v_term = ice[:count], water[:count], v_term[:count]
  melted = np.nonzero(ice <= 0.0)[0]
  if len(melted) == 0:
    raise ValueError(f"{log_path}: the ice did not melt in {count} diagnostic prints")
  end = melted[0]
  mass0 = ice[0]
  times = np.arange(count) * dt
  during = [p for p in plotfiles(run_dir) if 0 < int(p.name[3:]) < end]
  if not during:
    raise FileNotFoundError(f"{run_dir}: no plotfile written during melting (before step {end})")
  data, _, _ = readPlotfile(during[0], ["density", "temp", "qv", "qsat"])
  temperature = float(data["temp"].mean())
  qv = float(data["qv"].mean())
  qsat = float(data["qsat"].mean())
  state = (temperature, qv / qsat, float(np.median(v_term[1:end])), (1.0 + qv) * float(data["density"].mean()))
  ref_times, ref_masses, ref_melt = theory(mass0, state, 2.0 * times[end])
  if ref_melt is None:
    raise ValueError(f"{run_dir}: the reference does not melt within {2.0 * times[end]} s")
  ref_at = np.interp(times[: end + 1], ref_times, ref_masses)
  compared = ref_at >= MIN_FRACTION * mass0
  return {
    "time_ms": times[: end + 1][compared] * 1.0e3,
    "time_ms_melt": times[: end + 1] * 1.0e3,
    "ice_fraction": ice[: end + 1] / mass0,
    "ice_fraction_ode": ref_at / mass0,
    "liquid_fraction": water[: end + 1] / mass0,
    "ice_mass_vs_theory": ice[: end + 1][compared] / ref_at[compared],
    "total_mass_ratio": (ice[:end] + water[:end]) / mass0,
    "melt_time_vs_theory": np.array(times[end] / ref_melt),
    "box_temperature_c": np.array(temperature - T_MELT),
  }
