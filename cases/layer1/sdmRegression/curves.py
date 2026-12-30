"""! @file curves.py
@brief Curves that ERF unit tests write for the unit-test pages, with their references.

The layer-1 job sets the variables of ctest_environment (case.yaml), and three unit tests then write
into the results directory of the case:
- iceDepositionCurves.csv (IceDepositionScalar.DumpCurvesForPlotting): a single crystal grown for
  10 min at water saturation by the production deposition routines, at each whole temperature from
  -23 C to -3 C (columns T_C, mass_ug, a_um, c_um, phi, rho);
- terminalVelocityCurves.csv (TerminalVelocityScalar.DumpCurvesForPlotting): fall speed against
  maximum dimension of drops and ice habits at air density 1.1 kg m^-3 (columns series, x, y);
- meltingFallSpeedCurves.csv (TerminalVelocityScalar.EvalFromCsv): fall speed of the melting
  particles of meltingFallSpeedInput.csv, which `python3 curves.py` writes.

References: crystal growth of Takahashi et al. (1991), read from Welss et al. (2024), Fig. 10;
fall speeds of Boehm (1989), Fig. 3; Stokes' law for the small-sphere limit.
figures() draws the curves of one machine with their references; the pages pass only the machines
where the writing test passed (WRITERS), so that a file left by a test that stopped is not drawn.
"""

import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

## Unit test that writes each curve file; a page draws a file only from machines where its test passed.
WRITERS = {
  "iceDepositionCurves.csv": "IceDepositionScalar.DumpCurvesForPlotting",
  "terminalVelocityCurves.csv": "TerminalVelocityScalar.DumpCurvesForPlotting",
  "meltingFallSpeedCurves.csv": "TerminalVelocityScalar.EvalFromCsv",
}

## Curve files of each unit-test group, compared between machines on the group's page.
FILES = {
  "IceDeposition": ["iceDepositionCurves.csv"],
  "TerminalVelocity": ["terminalVelocityCurves.csv", "meltingFallSpeedCurves.csv"],
}

## Takahashi et al. (1991) after 10 min at water saturation, from Welss et al. (2024), Fig. 10:
## temperature (C) and value of each quantity.
TAKAHASHI = {
  "mass_ug": (
    [-23, -22, -21, -20, -19, -18, -16, -15, -14, -13, -12, -11, -10, -9, -8, -6, -5, -4, -3],
    [0.55, 0.50, 0.49, 0.59, 0.66, 0.81, 1.64, 2.83, 1.98, 1.23, 0.92, 0.73, 0.60, 0.54, 0.50, 0.75, 0.58, 0.36, 0.24],
  ),
  "phi": (
    [-23, -22, -21, -16, -15, -14, -13, -12, -9, -8, -7, -6, -4],
    [1.05, 0.82, 0.65, 0.020, 0.010, 0.013, 0.027, 0.076, 0.75, 0.86, 1.34, 7.36, 0.91],
  ),
  "a_um": ([-23, -19, -18, -17, -15, -14, -12, -4, -3], [40, 93, 122, 186, 740, 371, 136, 38, 45]),
  "c_um": (
    [-18, -17, -16, -15, -14, -13, -12, -11, -8, -7, -6, -5, -3],
    [24.9, 14.9, 5.8, 5.3, 5.9, 7.5, 14.2, 30.6, 58.1, 88.2, 264, 116, 32],
  ),
  "rho": (
    [-23, -18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3],
    [1016, 871, 878, 627, 282, 541, 921, 894, 735, 668, 705, 809, 747, 449, 332, 603, 732],
  ),
}

## Boehm (1989), Fig. 3, at air density 1.1 kg m^-3: maximum dimension (mm) and fall speed (m s^-1)
## of each habit, with the series of terminalVelocityCurves.csv it belongs to.
BOEHM = {
  "ice_hail": ([10.0, 30.0], [10.0, 20.0]),
  "lh_lump_graupel": ([0.5, 1.0, 2.0, 3.0], [0.5, 1.3, 2.0, 2.4]),
  "lh_conical_graupel": ([1.0, 2.0, 3.0], [1.0, 1.6, 2.0]),
  "lh_hexagonal_graupel": ([1.0, 2.0, 4.0], [0.7, 1.6, 2.3]),
}

## Fall-speed series drawn: label, colour (Okabe-Ito and grey) and marker of the Boehm points.
SERIES = {
  "rain": ("liquid drop", "#0072B2", None),
  "ice_hail": ("hail (solid ice)", "#000000", "D"),
  "lh_lump_graupel": ("lump graupel", "#009E73", "o"),
  "lh_conical_graupel": ("conical graupel", "#CC79A7", "s"),
  "lh_hexagonal_graupel": ("hexagonal graupel", "#E69F00", "^"),
  "ice_sphere100": ("ice sphere, 100 kg m\u207b\u00b3", "#999999", None),
}

## Melting particles of meltingFallSpeedInput.csv: label, apparent density of the ice core (kg m^-3), colour.
MELTING_PARTICLES = [("dense graupel", 700.0, "#D55E00"), ("low-density snow", 100.0, "#0072B2")]
## Melt fractions per particle, from 0 to 1.
MELTING_POINTS = 60
## Equivalent radius of the particles when fully melted (m).
MELTING_RADIUS = 2.0e-3
## Air of the melting curves: density (kg m^-3), pressure (Pa), temperature (K).
MELTING_AIR = (1.1, 86235.0, 273.15)
## Densities of liquid water and of the Stokes sphere (kg m^-3), viscosity of air at 0 C (Pa s), gravity.
RHO_WATER, RHO_STOKES, MU_AIR, GRAVITY = 1000.0, 100.0, 1.718e-5, 9.81

## Colour of ERF curves and of reference points.
ERF_COLOUR, REFERENCE_COLOUR = "#D55E00", "#000000"


def writeMeltingInput(path):
  """! @brief Write the particles of the melting fall-speed curves (input of TerminalVelocityScalar.EvalFromCsv).

  Both particles have the mass of a water drop of radius MELTING_RADIUS. At melt fraction ell the ice
  core is a sphere of mass (1 - ell) M at the particle's apparent density, and ell M is liquid.
  @param path output file
  """
  mass = 4.0 / 3.0 * math.pi * MELTING_RADIUS**3 * RHO_WATER
  rho_air, pressure, temperature = MELTING_AIR
  with open(path, "w") as handle:
    handle.write("m_ice,m_water,a,c,rho,p,T\n")
    for _, density, _ in MELTING_PARTICLES:
      for k in range(MELTING_POINTS):
        ell = k / (MELTING_POINTS - 1)
        m_ice, m_water = (1.0 - ell) * mass, ell * mass
        radius = max((3.0 * m_ice / (4.0 * math.pi * density)) ** (1.0 / 3.0), 1.0e-9)
        handle.write(f"{m_ice:.10e},{m_water:.10e},{radius:.10e},{radius:.10e},{rho_air},{pressure},{temperature}\n")


def readColumns(path):
  """! @brief Columns of a CSV file; numeric columns as arrays.
  @param path CSV file
  @return dictionary from column name to array (float, or str for a text column)
  """
  with open(path) as handle:
    rows = list(csv.DictReader(handle))
  columns = {}
  for name in rows[0] if rows else []:
    values = [row[name] for row in rows]
    try:
      columns[name] = np.array([float(v) for v in values])
    except ValueError:
      columns[name] = np.array(values)
  return columns


def depositionFigures(path, machine, plots, out_dir):
  """! @brief Figures of the single-crystal deposition curves against Takahashi et al. (1991).
  @param path iceDepositionCurves.csv
  @param machine machine whose curves are drawn
  @param plots the sdmVerify.plots module
  @param out_dir output directory
  @return list of (file name, caption)
  """
  data = readColumns(path)
  temperature = data["T_C"]
  where = f"ERF on {machine.capitalize()}"
  entries = [
    ("mass_ug", "crystal mass (\u03bcg)", True, "Crystal mass"),
    ("phi", "aspect ratio c/a", True, "Aspect ratio c/a"),
    ("rho", "apparent density (kg m\u207b\u00b3)", False, "Apparent density"),
  ]
  written = []
  for key, ylabel, log_y, title in entries:
    figure, axes = plots.newAxes()
    axes.plot(temperature, data[key], "-o", color=ERF_COLOUR, markersize=3, label=where)
    x, y = TAKAHASHI[key]
    axes.plot(x, y, "s", color=REFERENCE_COLOUR, mfc="none", markersize=6, label="Takahashi et al. (1991)")
    finishDeposition(axes, ylabel, log_y)
    name = f"deposition_{key}.svg"
    figure.savefig(Path(out_dir) / name, metadata={"Date": None, "Creator": None})
    plots.plt.close(figure)
    written.append((name, f"{title} of a single crystal after 10 min at water saturation against temperature."))
  figure, axes = plots.newAxes()
  axes.plot(temperature, data["a_um"], "-o", color=ERF_COLOUR, markersize=3, label=f"a, {where}")
  axes.plot(temperature, data["c_um"], "--o", color="#0072B2", markersize=3, label=f"c, {where}")
  x, y = TAKAHASHI["a_um"]
  axes.plot(x, y, "s", color=ERF_COLOUR, mfc="none", markersize=6, label="a, Takahashi et al. (1991)")
  x, y = TAKAHASHI["c_um"]
  axes.plot(x, y, "^", color="#0072B2", mfc="none", markersize=6, label="c, Takahashi et al. (1991)")
  finishDeposition(axes, "semi-axis length (\u03bcm)", True)
  figure.savefig(Path(out_dir) / "deposition_axes.svg", metadata={"Date": None, "Creator": None})
  plots.plt.close(figure)
  written.append(("deposition_axes.svg", "Semi-axis lengths a and c of the crystal against temperature."))
  return written


def finishDeposition(axes, ylabel, log_y):
  """! @brief Axes, limits and legend of a deposition figure.
  @param axes matplotlib axes
  @param ylabel label of the vertical axis
  @param log_y logarithmic vertical axis
  """
  axes.set_xlabel("temperature (\u00b0C)")
  axes.set_ylabel(ylabel)
  axes.set_xlim(-24.0, -2.0)
  axes.set_xticks(range(-20, -1, 5))
  if log_y:
    axes.set_yscale("log")
    bottom, top = axes.get_ylim()
    axes.set_ylim(bottom, top * 10.0)
  else:
    bottom, top = axes.get_ylim()
    axes.set_ylim(bottom, top + 0.5 * (top - bottom))
  axes.legend(loc="upper left")


def fallSpeedFigures(path, machine, plots, out_dir):
  """! @brief Figure of fall speed against maximum dimension, with Boehm (1989) and Stokes' law.
  @param path terminalVelocityCurves.csv
  @param machine machine whose curves are drawn
  @param plots the sdmVerify.plots module
  @param out_dir output directory
  @return list of (file name, caption)
  """
  series = defaultdict(lambda: ([], []))
  with open(path) as handle:
    for row in csv.DictReader(handle):
      series[row["series"]][0].append(float(row["x"]))
      series[row["series"]][1].append(float(row["y"]))
  figure, axes = plots.newAxes()
  for key, (label, colour, marker) in SERIES.items():
    if key not in series:
      continue
    x, y = (np.array(v) for v in series[key])
    order = np.argsort(x)
    axes.loglog(x[order], y[order], "-", color=colour, label=label)
    if key in BOEHM:
      bx, by = BOEHM[key]
      axes.loglog(bx, by, marker, color=colour, mfc="none", markersize=7, markeredgewidth=1.3)
  if "ice_sphere100" in series:
    diameter = np.sort(np.array(series["ice_sphere100"][0]))
    radius = 0.5e-3 * diameter
    stokes = 2.0 / 9.0 * (RHO_STOKES - MELTING_AIR[0]) * GRAVITY * radius**2 / MU_AIR
    axes.loglog(diameter, stokes, "k--", linewidth=1.0, label="Stokes' law")
  axes.plot([], [], "o", color="0.4", mfc="none", label="B\u00f6hm (1989)")
  axes.set_xlim(4.0e-3, 50.0)
  axes.set_ylim(1.0e-3, 1.0e5)
  axes.set_xlabel("maximum dimension (mm)")
  axes.set_ylabel("fall speed (m s\u207b\u00b9)")
  axes.legend(loc="upper left", ncol=2, handlelength=1.5, columnspacing=1.0)
  figure.savefig(Path(out_dir) / "fall_speed_size.svg", metadata={"Date": None, "Creator": None})
  plots.plt.close(figure)
  caption = (
    f"Fall speed against maximum dimension at air density 1.1 kg m\u207b\u00b3 (ERF on {machine.capitalize()}, "
    "lines), with the read-offs of B\u00f6hm (1989), Fig. 3, as open markers of the colour of their habit. The "
    "graupel habits take the mass-dimension relations of Locatelli and Hobbs (1974)."
  )
  return [("fall_speed_size.svg", caption)]


def meltingFigures(path, machine, plots, out_dir):
  """! @brief Figure of the fall speed of two melting particles against melt fraction.
  @param path meltingFallSpeedCurves.csv
  @param machine machine whose curves are drawn
  @param plots the sdmVerify.plots module
  @param out_dir output directory
  @return list of (file name, caption)
  """
  data = readColumns(path)
  melt = data["m_water"] / (data["m_ice"] + data["m_water"])
  figure, axes = plots.newAxes()
  speed_rain = None
  for index, (label, density, colour) in enumerate(MELTING_PARTICLES):
    part = slice(index * MELTING_POINTS, (index + 1) * MELTING_POINTS)
    speed = data["vterm"][part]
    axes.plot(melt[part], speed, "-", color=colour, label=f"{label}, {density:.0f} kg m\u207b\u00b3")
    axes.axhline(speed[0], color=colour, linestyle=":", linewidth=0.9)
    speed_rain = speed[-1]
  axes.axhline(speed_rain, color="0.45", linestyle=":", linewidth=0.9, label="dry ice and raindrop speeds")
  axes.set_xlim(0.0, 1.0)
  bottom, top = axes.get_ylim()
  axes.set_ylim(0.0, top + 0.9 * (top - bottom))
  axes.set_xlabel("melt fraction")
  axes.set_ylabel("fall speed (m s\u207b\u00b9)")
  axes.legend(loc="upper left")
  figure.savefig(Path(out_dir) / "melting_fall_speed.svg", metadata={"Date": None, "Creator": None})
  plots.plt.close(figure)
  caption = (
    f"Fall speed of two melting particles of equal mass (equivalent radius 2 mm) against melt fraction (ERF on "
    f"{machine.capitalize()}). Dotted lines mark the speed of each dry ice particle and of the raindrop of the "
    "same mass. Air at 1.1 kg m\u207b\u00b3 and 0 \u00b0C."
  )
  return [("melting_fall_speed.svg", caption)]


def figures(results, plots, out_dir):
  """! @brief Figures of the unit-test groups, each curve file from the first machine that has it.
  @param results dictionary from curve file name to {machine: results directory of the case}, in machine order
  @param plots the sdmVerify.plots module
  @param out_dir output directory
  @return dictionary from unit-test group to list of (file name, caption)
  """
  drawers = {
    "iceDepositionCurves.csv": ("IceDeposition", depositionFigures),
    "terminalVelocityCurves.csv": ("TerminalVelocity", fallSpeedFigures),
    "meltingFallSpeedCurves.csv": ("TerminalVelocity", meltingFigures),
  }
  found = defaultdict(list)
  for file_name, (group, draw) in drawers.items():
    for machine, directory in results.get(file_name, {}).items():
      path = Path(directory) / file_name
      if path.is_file():
        found[group] += draw(path, machine, plots, out_dir)
        break
  return dict(found)


if __name__ == "__main__":
  writeMeltingInput(Path(__file__).with_name("meltingFallSpeedInput.csv"))
