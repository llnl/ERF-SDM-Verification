"""! @file test_report.py
@brief Tests of the summary that the front page of the docs includes.
"""

from sdmVerify.report import summaryPage


def test_summary_links_and_toctree(case):
  """! @brief Case links and the Results toctree are relative to the docs directory."""
  status = {
    "cycle": "20261228-abcdef12",
    "mode": "test",
    "erf_sha": "abcdef1234567890",
    "erf_ref": "development",
    "created": "2026-12-28 12:00",
    "written": "2026-12-28 13:00",
    "machines": {"dane": {}},
  }
  text = summaryPage(status, [case])
  assert text.startswith("## Latest cycle")
  assert "[toyCase](results/toyCase.md)" in text
  assert ":caption: Results" in text
  assert "Latest cycle <self>\nresults/toyCase\n```" in text
