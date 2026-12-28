"""! @file test_reduction.py
@brief Tests of the shared readers of the case reducers.
"""

import numpy as np

from sdmVerify.reduction import coalescenceBoxCount, inputValues, readSpectrum, spectrumFile


def test_input_values_and_boxes(tmp_path):
  """! @brief Values are read without comments, and boxes counted from cells and bin size."""
  deck = tmp_path / "inputs"
  deck.write_text("amr.n_cell = 16 16 8   # cells\nsuper_droplets_moisture.coalescence_bin_size = 4 4 4\n")
  assert inputValues(deck, "amr.n_cell") == [16.0, 16.0, 8.0]
  assert coalescenceBoxCount(deck) == 32


def test_spectrum_per_box(tmp_path):
  """! @brief The spectrum is divided by the box count, in g m-3, and zero outside its range."""
  radius_m = np.geomspace(1.0e-6, 1.0e-3, 400)
  np.savetxt(tmp_path / "super_droplets_moisture_g_lnR_00120.txt", np.column_stack([radius_m, np.full(400, 2.0e-3)]))
  path = spectrumFile(tmp_path, 120)
  values = readSpectrum(path, np.array([0.5, 10.0, 100.0, 2000.0]), boxes=2)
  assert np.allclose(values, [0.0, 1.0, 1.0, 0.0])


def test_diagnostic_series(tmp_path):
  """! @brief Columns of labelled diagnostic lines are read in order; other labels are skipped."""
  log = tmp_path / "run.log"
  log.write_text("        ice: 1, 3, 2\n        H2O: 0, 0, 0\n        ice: 0.5, 1.5, 1\n")
  from sdmVerify.reduction import diagnosticSeries

  assert list(diagnosticSeries(log, "ice")) == [2.0, 1.0]
  assert list(diagnosticSeries(log, "ice", column=1)) == [3.0, 1.5]
