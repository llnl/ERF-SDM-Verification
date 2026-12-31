"""! @file test_reduction.py
@brief Tests of the shared readers of the case reducers.
"""

import numpy as np

from sdmVerify.reduction import (
  coalescenceBoxCount,
  inputValues,
  readSpectrum,
  spectrumFile,
  workflowEntries,
)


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


def launchLog(steps, sdm_seconds=None, finalized=True):
  """! @brief Screen output of one launch, with a profiler table when it finalized.
  @param steps coarse steps that end
  @param sdm_seconds exclusive time of an SDM region, or None for a run without SDM
  @param finalized whether the launch prints its table and finalizes
  @return text
  """
  text = "AMReX (26.11) initialized\n" + "".join(f"Coarse STEP {k} ends.\n" for k in range(1, steps + 1))
  if not finalized:
    return text
  text += "Name                       NCalls  Excl. Min  Excl. Avg  Excl. Max   Max %\n"
  if sdm_seconds is not None:
    text += f"SuperDropletsMoist::advect()   10  1.0  1.0  {sdm_seconds:.1f}  40.00%\n"
  text += "ERF::advance                   10  0.5  0.5  0.9  20.00%\n"
  text += "Name                       NCalls  Incl. Min  Incl. Avg  Incl. Max   Max %\n"
  region = "Name                       NCalls  Excl. Min  Excl. Avg  Excl. Max   Max %\n"
  region += "SuperDropletsMoist::advect()   10  0.1  0.1  0.3  10.00%\n"
  return text + f"\n\nBEGIN REGION MRI_advance\n{region}END REGION MRI_advance\nAMReX (26.11) finalized\n"


def test_sdm_seconds_per_step_of_joined_log(tmp_path):
  """! @brief Only the main profiler tables of launches with SDM regions count: not a cut segment, a bulk
  point, or the table of a profiled code region.
  """
  log = tmp_path / "m000.log"
  log.write_text(launchLog(3, finalized=False) + launchLog(2, sdm_seconds=4.0) + launchLog(5))
  assert float(workflowEntries(log)["_sdm_seconds_per_step"]) == 2.0
