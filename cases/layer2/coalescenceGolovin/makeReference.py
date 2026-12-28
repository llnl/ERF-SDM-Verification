"""! @file makeReference.py
@brief Writes reference.npz: the Golovin (1963) solution as ERF's spectrum diagnostic sees it.

For the kernel K = b (x + y) on drop volumes and the initial distribution
n(x, 0) = (N0 / x0) exp(-x / x0), the solution is
n(x, t) = N0 (1 - T) / (x sqrt(T)) exp(-(1 + T) x / x0) I1(2 x sqrt(T) / x0),
T = 1 - exp(-b N0 x0 t), and the mass density per unit ln R is g = 3 rho_w x^2 n(x).
ERF estimates g with a Gaussian kernel of width sigma = sigma0 Np^(-1/5) in ln R
(Np super-droplets in the domain), so the reference is g convolved with that Gaussian.

Run from the repository root: PYTHONPATH=. python3 cases/layer2/coalescenceGolovin/makeReference.py
"""

import importlib.util
from pathlib import Path

import numpy as np
from scipy.special import ive

from sdmVerify.reduction import inputValues

## Kernel constant b, s-1; water density, kg m-3; kernel-width constant sigma0 of ERF.
B_GOLOVIN = 1.5e3
RHO_WATER = 1000.0
SIGMA0 = 0.62

## Initial number density, m-3, and mean drop mass, kg (inputs).
N0 = 8.388608e6
MASS0 = 1.19209728e-10


def golovinSpectrum(radius_m, time):
  """! @brief Mass density per unit ln R of the Golovin solution, kg m-3.
  @param radius_m radii, m
  @param time time, s
  @return array over radius_m
  """
  x0 = MASS0 / RHO_WATER
  x = 4.0 / 3.0 * np.pi * radius_m**3
  if time == 0.0:
    return 3.0 * RHO_WATER * x**2 * N0 / x0 * np.exp(-x / x0)
  tau = 1.0 - np.exp(-B_GOLOVIN * N0 * x0 * time)
  z = 2.0 * x * np.sqrt(tau) / x0
  n = N0 * (1.0 - tau) / (x * np.sqrt(tau)) * ive(1, z) * np.exp(-(x / x0) * (1.0 - np.sqrt(tau)) ** 2)
  return 3.0 * RHO_WATER * x**2 * n


def smoothed(radius_um, time, sigma):
  """! @brief Golovin spectrum convolved with a Gaussian of width sigma in ln R, g m-3.
  @param radius_um radii of the result, um
  @param time time, s
  @param sigma kernel width in ln R
  @return array over radius_um
  """
  ln_fine = np.linspace(np.log(0.1e-6), np.log(2.0e-2), 40000)
  g_fine = golovinSpectrum(np.exp(ln_fine), time)
  d_ln = ln_fine[1] - ln_fine[0]
  ln_out = np.log(np.asarray(radius_um) * 1.0e-6)
  weights = np.exp(-((ln_out[:, None] - ln_fine[None, :]) ** 2) / (2.0 * sigma**2)) / (np.sqrt(2.0 * np.pi) * sigma)
  return (weights * g_fine[None, :]).sum(axis=1) * d_ln * 1.0e3


def main():
  """! @brief Write reference.npz next to this script."""
  here = Path(__file__).resolve().parent
  spec = importlib.util.spec_from_file_location("caseReduce", here / "reduce.py")
  reducer = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(reducer)
  cells = inputValues(here / "inputs", "amr.n_cell")
  per_cell = inputValues(here / "inputs", "super_droplets_moisture.initial_particles_per_cell")[0]
  sigma = SIGMA0 * (np.prod(cells) * per_cell) ** (-0.2)
  np.savez(
    here / "reference.npz",
    g_1200_vs_analytic=smoothed(reducer.RADIUS_UM, 1200.0, sigma),
    g_3600_vs_analytic=smoothed(reducer.RADIUS_UM, 3600.0, sigma),
  )


if __name__ == "__main__":
  main()
