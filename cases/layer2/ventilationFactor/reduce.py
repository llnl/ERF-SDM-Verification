"""! @file reduce.py
@brief Ventilation factor of evaporating drops against its fit formula.

Without collisions or transport, a drop of radius R evaporates as dR^2/dt = 2 f_v (S - 1) / F with
the ventilation factor f_v (1 without ventilation). The change of R^2 over the run with
ventilation, divided by the change without it, therefore measures f_v at each radius of the
sweep. The fit formula is f_v = min(1 + x1 x2 / (x1 + x2), f_cap), x_k = alpha_k R^beta_k, with
ERF's default coefficients (super_droplets_moisture.ventilation_*).
"""

import numpy as np

from sdmVerify.reduction import plotfiles, readPlotfile, sweepRuns

## Default coefficients of the fit formula in ERF.
ALPHA1, BETA1, ALPHA2, BETA2, F_CAP = 6.954e7, 1.963, 1.069e3, 0.702, 20.0


def fitFormula(radius):
  """! @brief Ventilation factor of the fit formula.
  @param radius drop radius, m
  @return f_v
  """
  x1 = ALPHA1 * radius**BETA1
  x2 = ALPHA2 * radius**BETA2
  return min(1.0 + x1 * x2 / (x1 + x2), F_CAP)


def radiusSquaredChange(run_dir):
  """! @brief Initial radius and change of R^2 from the first to the last plotfile.
  @param run_dir run directory of one point
  @return (initial radius m, change of R^2 m^2)
  """
  files = plotfiles(run_dir)
  first = float(readPlotfile(files[0], ["super_droplets_moisture_radius"])[0]["super_droplets_moisture_radius"].mean())
  last = float(readPlotfile(files[-1], ["super_droplets_moisture_radius"])[0]["super_droplets_moisture_radius"].mean())
  return first, last * last - first * first


def reduce(run_dir, log_path):
  """! @brief Metrics of one member: the ratio of measured to fitted f_v at each radius.
  @param run_dir run directory of the member, one subdirectory per point R{r}um_{on,off}
  @param log_path joined screen output of the member
  @return dictionary from metric or coordinate name to array
  """
  points = sweepRuns(run_dir, log_path)
  radii = sorted({int(p[1:].split("um_")[0]) for p in points})
  radius_mm, measured, fitted = [], [], []
  for r in radii:
    r0, change_off = radiusSquaredChange(points[f"R{r}um_off"][0])
    _, change_on = radiusSquaredChange(points[f"R{r}um_on"][0])
    radius_mm.append(r0 * 1.0e3)
    measured.append(change_on / change_off)
    fitted.append(fitFormula(r0))
  return {
    "radius_mm": np.array(radius_mm),
    "fv_vs_formula": np.array(measured) / np.array(fitted),
    "fv": np.array(measured),
    "fv_formula": np.array(fitted),
  }
