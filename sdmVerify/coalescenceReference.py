"""! @file coalescenceReference.py
@brief Writes reference.txt of the Hall and Long coalescence cases: the bin-model solution.

The bin model of binModel.py is run with the kernel and fall speed of ERF at commit 5a8145e3f:
- CollisionKernel::Halls, ::Longs and ::relativeSpeed (Source/Particles/ERF_SuperDropletPCCoalescence.H);
- TerminalVelocity::CloudRainShima (Source/MaterialProperties/ERF_TerminalVelocity.H);
- water density rhor = 1000 kg m-3 (Source/Microphysics/ERF_MicrophysicsConstants.H).
With no flow and "absolute_velocity", |v1 - v2| is the difference of the fall speeds. The air state
of the fall speed is that of the deck: init_type "uniform" with prob.rho_0 and prob.T_0
(Exec/ERF_Prob.cpp), to which the "Bubble" problem adds prob.T_pert everywhere at constant pressure
(Source/Prob/ERF_InitCustomPert_Bubble.H, all bubble radii zero). The decks set sea-level air.

The spectra are convolved with the Gaussian kernel of ERF's spectrum diagnostic, of width
sigma = 0.62 Np^(-1/5) in ln R (Np super-droplets in the domain), as the ERF spectra are.

Run from the repository root: python3 -m sdmVerify.coalescenceReference Hall   (or Long)
"""

import argparse
from io import StringIO
from pathlib import Path

import numpy as np

from .binModel import solveCollection
from .reduction import inputValues, loadCaseModule

## Water density, kg m-3.
RHO_WATER = 1000.0

## Gas constant of dry air, J kg-1 K-1; reference pressure, Pa; c_p / c_v; gravity, m s-2 (ERF_Constants.H).
R_DRY = 287.0
P_REFERENCE = 1.0e5
GAMMA = 1.4
GRAVITY = 9.81

## Kernel-width constant sigma0 of ERF's spectrum diagnostic.
SIGMA0 = 0.62

## Collector radii of the Hall (1980) efficiency table, um.
HALL_RADII = np.array([6.0, 8, 10, 15, 20, 25, 30, 40, 50, 60, 70, 100, 150, 200, 300])

## Radius ratios of the Hall (1980) efficiency table.
HALL_RATIOS = np.linspace(0.0, 1.0, 21)

## Collision efficiencies of Hall (1980), by radius ratio (rows) and collector radius (columns).
HALL_EFFICIENCIES = np.loadtxt(
  StringIO("""
  .001 .001 .001 .001 .001 .001 .001 .001 .001 .001 .001 .001 .001 .001 .001
  .003 .003 .003 .004 .005 .005 .005 .010 .100 .050 .200 .500 .770 .870 .970
  .007 .007 .007 .008 .009 .010 .010 .070 .400 .430 .580 .790 .930 .960 1.0
  .009 .009 .009 .012 .015 .010 .020 .280 .600 .640 .750 .910 .970 .980 1.0
  .014 .014 .014 .015 .016 .030 .060 .500 .700 .770 .840 .950 .970 1.0 1.0
  .017 .017 .017 .020 .022 .060 .100 .620 .780 .840 .880 .950 1.0 1.0 1.0
  .030 .030 .024 .022 .032 .062 .200 .680 .830 .870 .900 .950 1.0 1.0 1.0
  .025 .025 .025 .036 .043 .130 .270 .740 .860 .890 .920 1.0 1.0 1.0 1.0
  .027 .027 .027 .040 .052 .200 .400 .780 .880 .900 .940 1.0 1.0 1.0 1.0
  .030 .030 .030 .047 .064 .250 .500 .800 .900 .910 .950 1.0 1.0 1.0 1.0
  .040 .040 .033 .037 .068 .240 .550 .800 .900 .910 .950 1.0 1.0 1.0 1.0
  .035 .035 .035 .055 .079 .290 .580 .800 .900 .910 .950 1.0 1.0 1.0 1.0
  .037 .037 .037 .062 .082 .290 .590 .780 .900 .910 .950 1.0 1.0 1.0 1.0
  .037 .037 .037 .060 .080 .290 .580 .770 .890 .910 .950 1.0 1.0 1.0 1.0
  .037 .037 .037 .041 .075 .250 .540 .760 .880 .920 .950 1.0 1.0 1.0 1.0
  .037 .037 .037 .052 .067 .250 .510 .770 .880 .930 .970 1.0 1.0 1.0 1.0
  .037 .037 .037 .047 .057 .250 .490 .770 .890 .950 1.0 1.0 1.0 1.0 1.0
  .036 .036 .036 .042 .048 .230 .470 .780 .920 1.0 1.02 1.02 1.02 1.02 1.02
  .040 .040 .035 .033 .040 .112 .450 .790 1.01 1.03 1.04 1.04 1.04 1.04 1.04
  .033 .033 .033 .033 .033 .119 .470 .950 1.3 1.7 2.3 2.3 2.3 2.3 2.3
  .027 .027 .027 .027 .027 .125 .520 1.4 2.3 3.0 4.0 4.0 4.0 4.0 4.0
  """)
)


def airState(inputs):
  """! @brief Density, pressure and temperature of the air of a coalescence deck.

  ERF's uniform initial state has the density prob.rho_0 and the potential temperature prob.T_0; the
  "Bubble" problem adds prob.T_pert (default -15 K) to the air temperature at constant pressure.
  @param inputs path of the deck
  @return (kg m-3, Pa, K)
  """
  defaults = {"prob.rho_0": 1.0, "prob.T_0": 300.0, "prob.T_pert": -15.0}
  values = {}
  for key, default in defaults.items():
    try:
      values[key] = inputValues(inputs, key)[0]
    except KeyError:
      values[key] = default
  rho, theta = values["prob.rho_0"], values["prob.T_0"]
  pressure = P_REFERENCE * (R_DRY * rho * theta / P_REFERENCE) ** GAMMA
  temperature = pressure / (R_DRY * rho) + values["prob.T_pert"]
  return pressure / (R_DRY * temperature), pressure, temperature


def fallSpeed(radius, rho_air, pressure, temperature):
  """! @brief Fall speed of water drops, TerminalVelocity::CloudRainShima of ERF (Shima et al. 2009).
  @param radius drop radii, m
  @param rho_air air density, kg m-3
  @param pressure air pressure, Pa
  @param temperature air temperature, K
  @return fall speeds, m s-1
  """
  diameter = 2.0 * np.minimum(radius, 0.004) * 100.0  # cm
  rho_drop, rho = RHO_WATER / 1000.0, rho_air / 1000.0  # g cm-3
  gravity_excess = GRAVITY * 100.0 * (rho_drop - rho)
  celsius = temperature - 273.15
  viscosity = (1.7180 + 4.9e-3 * celsius - (1.2e-5 * celsius**2 if celsius < 0 else 0.0)) * 1.0e-4
  free_path = 6.62e-6 * (viscosity / 1.818e-4) * (1013.25 / (pressure / 100.0)) * np.sqrt(temperature / 293.15)
  slip = 1.0 + 2.510 * free_path / diameter

  stokes = gravity_excess / (18.0 * viscosity) * slip * diameter**2

  x = np.log(rho * 4.0 * gravity_excess / (3.0 * viscosity**2) * diameter**3)
  log_re = np.polyval([-0.327815e-5, 0.855176e-4, -0.578878e-3, -0.987059e-3, -0.153193e-2, 0.9926960, -3.18657], x)
  middle = viscosity * slip * np.exp(log_re) / (rho * diameter)

  tau = 1.0 - temperature / 647.0960
  tension = 0.2358 * tau**1.2560 * (1.0 - 0.6250 * tau)
  if temperature < 267.5:
    tension += -2.854e-3 * np.tanh((temperature - 243.9) / 35.35) + 1.666e-3
  tension *= 1.0e3  # g s-2
  bond = 4.0 * gravity_excess / (3.0 * tension) * diameter**2
  number_p = (rho**2 * tension**3 / (gravity_excess * viscosity**4)) ** (1.0 / 6.0)
  y = np.log(bond * number_p)
  log_re_large = np.polyval([0.238449e-2, -0.542819e-1, 0.47529400, -2.04914, 5.23778, -5.00015], y)
  large = viscosity * number_p * np.exp(log_re_large) / (rho * diameter)

  return np.where(diameter < 1.9e-3, stokes, np.where(diameter < 1.07e-1, middle, large)) / 100.0


def hallEfficiency(large, small):
  """! @brief Collision efficiency of CollisionKernel::Halls of ERF (Hall 1980 table).

  Bilinear in the collector radius and the radius ratio; the first column below 6 um, the last,
  capped at 1, above 300 um.
  @param large collector radii, m
  @param small radii of the other drops, m
  @return efficiencies
  """
  radius_um = large * 1.0e6
  ratio = small / large
  q = np.clip(np.searchsorted(HALL_RATIOS, ratio), 1, HALL_RATIOS.size - 1)
  w_q = (ratio - HALL_RATIOS[q - 1]) / (HALL_RATIOS[q] - HALL_RATIOS[q - 1])
  p = np.clip(np.searchsorted(HALL_RADII, radius_um), 1, HALL_RADII.size - 1)
  w_p = np.clip((radius_um - HALL_RADII[p - 1]) / (HALL_RADII[p] - HALL_RADII[p - 1]), 0.0, 1.0)
  table = HALL_EFFICIENCIES
  efficiency = (1.0 - w_q) * ((1.0 - w_p) * table[q - 1, p - 1] + w_p * table[q - 1, p]) + w_q * (
    (1.0 - w_p) * table[q, p - 1] + w_p * table[q, p]
  )
  return np.where(radius_um > HALL_RADII[-1], np.minimum(efficiency, 1.0), efficiency)


def longEfficiency(large, small):
  """! @brief Collection efficiency of CollisionKernel::Longs of ERF (Long 1974).
  @param large collector radii, m
  @param small radii of the other drops, m (not used)
  @return efficiencies
  """
  below = 4.5e8 * large**2 * (1.0 - 3.0e-6 / np.maximum(3.01e-6, large))
  return np.where(large <= 5.0e-5, below, 1.0)


## Collision efficiency of each kernel.
EFFICIENCIES = {"Hall": hallEfficiency, "Long": longEfficiency}


def gravitationalKernel(name, inputs):
  """! @brief The kernel E pi (r1 + r2)^2 |v1 - v2| of ERF as a function of drop masses.
  @param name Hall or Long
  @param inputs path of the deck, for the air state of the fall speed
  @return function K(m1, m2), masses in kg, K in m3 s-1
  """
  efficiency = EFFICIENCIES[name]
  state = airState(inputs)

  def kernel(mass_1, mass_2):
    """! @brief Kernel values, m3 s-1."""
    r1, r2 = (np.cbrt(m / (4.0 / 3.0 * np.pi * RHO_WATER)) for m in (mass_1, mass_2))
    speed = np.abs(fallSpeed(r1, *state) - fallSpeed(r2, *state))
    return efficiency(np.maximum(r1, r2), np.minimum(r1, r2)) * np.pi * (r1 + r2) ** 2 * speed

  return kernel


def main():
  """! @brief Write reference.txt into the case directory of the chosen kernel."""
  parser = argparse.ArgumentParser(description="Bin-model reference spectra of a coalescence case.")
  parser.add_argument("kernel", choices=sorted(EFFICIENCIES))
  name = parser.parse_args().kernel
  case_dir = Path(__file__).resolve().parents[1] / "cases" / "layer2" / f"coalescence{name}"
  reducer = loadCaseModule(case_dir, "reduce")
  inputs = case_dir / "inputs"
  prefix = "super_droplets_moisture."
  per_cell = inputValues(inputs, f"{prefix}initial_particles_per_cell")[0]
  sigma = SIGMA0 * (np.prod(inputValues(inputs, "amr.n_cell")) * per_cell) ** (-0.2)
  spectra = solveCollection(
    gravitationalKernel(name, inputs),
    inputValues(inputs, f"{prefix}initial_number_density")[0],
    inputValues(inputs, f"{prefix}initial_species_mean_mass_H2O")[0],
    list(reducer.STEPS),
    reducer.RADIUS_UM,
    sigma=sigma,
    density=RHO_WATER,
  )
  np.savetxt(
    case_dir / "reference.txt",
    np.column_stack([reducer.RADIUS_UM, *spectra.values()]),
    fmt="%.8e",
    header="radius_um " + " ".join(f"g_{t}" for t in spectra),
  )


if __name__ == "__main__":
  main()
