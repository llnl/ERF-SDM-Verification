"""! @file test_binModel.py
@brief The bin model against the analytic Golovin solution.
"""

from pathlib import Path

import numpy as np

from sdmVerify.binModel import BinModel, solveCollection
from sdmVerify.reduction import loadCaseModule

## Case directory of the Golovin coalescence case.
CASE_DIR = Path(__file__).resolve().parents[1] / "cases" / "layer2" / "coalescenceGolovin"


def test_golovinSpectrum():
  """The spectra at 1800 and 3600 s are within 3 % of the peak of the analytic solution."""
  golovin = loadCaseModule(CASE_DIR, "makeReference")

  def kernel(mass_1, mass_2):
    """! @brief ERF's kernel b (V1 + V2) of the drop volumes, m3 s-1."""
    return golovin.B_GOLOVIN * (mass_1 + mass_2) / golovin.RHO_WATER

  radius_um = np.geomspace(1.0, 5000.0, 160)
  spectra = solveCollection(kernel, golovin.N0, golovin.MASS0, [1800, 3600], radius_um, bins_per_doubling=8, dt=2.0)
  for time, g in spectra.items():
    exact = 1.0e3 * golovin.golovinSpectrum(radius_um * 1.0e-6, time)
    assert np.max(np.abs(g - exact)) < 0.03 * np.max(exact)


def test_massConservation():
  """Collisions conserve the mass and keep it non-negative, also with a time step far too long."""
  model = BinModel(lambda m1, m2: 1.5 * (m1 + m2), 0.6e-6, 8.0e-3, 2)
  model.setExponential(8.388608e6, 1.19209728e-10)
  mass = model.content.sum()
  for _ in range(20):
    model.step(100.0)
  assert np.all(model.content >= 0.0)
  np.testing.assert_allclose(model.content.sum(), mass, rtol=1.0e-12)
