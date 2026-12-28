"""! @file test_logScan.py
@brief Completion, failure markers and profiler times in screen output.
"""

from sdmVerify.logScan import scanLog

## Screen output of a short clean run with a TinyProfiler table.
CLEAN_LOG = """ERF git hash: 26.11-192-g5a8145e3f82c
Coarse STEP 1 ends.
Name                                   NCalls  Excl. Min  Excl. Avg  Excl. Max   Max %
SuperDropletsMoist::phaseChange()          10      1.000      1.500      2.000  40.00%
ERF::advance                               10      0.500      0.700      0.900  20.00%
Name                                   NCalls  Incl. Min  Incl. Avg  Incl. Max   Max %
AMReX (26.11) finalized
"""


def test_clean_run(tmp_path):
  """! @brief A finalized run without markers is clean, with its version and region times."""
  path = tmp_path / "out.log"
  path.write_text(CLEAN_LOG)
  summary = scanLog(path)
  assert summary.clean
  assert summary.erf_version == "26.11-192-g5a8145e3f82c"
  assert summary.region_times["SuperDropletsMoist::phaseChange()"] == 2.0


def test_nan_is_failure(tmp_path):
  """! @brief A NaN in the output makes the run unclean."""
  path = tmp_path / "out.log"
  path.write_text(CLEAN_LOG.replace("Coarse STEP 1 ends.", "max qc = nan"))
  assert not scanLog(path).clean


def test_missing_log(tmp_path):
  """! @brief A missing log is not complete."""
  assert not scanLog(tmp_path / "none.log").complete
