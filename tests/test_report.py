"""! @file test_report.py
@brief Tests of the summary that the front page of the docs includes, and of the case pages.
"""

import json

import numpy as np

from sdmVerify import report
from sdmVerify.config import loadCases
from sdmVerify.report import casePage, publishable, summaryPage


def statusOf(machines):
  """! @brief A status dictionary with the given steps per machine."""
  return {
    "cycle": "20261228-abcdef12",
    "mode": "test",
    "erf_sha": "abcdef1234567890",
    "erf_ref": "development",
    "created": "2026-12-28 12:00",
    "written": "2026-12-28 13:00",
    "machines": machines,
  }


def test_summary_links_and_toctree(case):
  """! @brief Case links and the Results toctree are relative to the docs directory."""
  status = statusOf({"dane": {}})
  text = summaryPage(status, [case])
  assert text.startswith("## Latest cycle")
  assert "[toyCase](results/toyCase.md)" in text
  assert ":caption: Results" in text
  assert "Latest cycle <self>\nresults/toyCase\n```" in text
  assert "did not pass" not in text


def test_summary_lists_steps_that_did_not_pass(case):
  """! @brief Red, orange and failed steps are listed with their messages; green and pending ones are not."""
  step = {"updated": 0.0}
  status = statusOf(
    {
      "dane": {
        "layer1": {**step, "state": "done", "status": "red", "message": "1 unit test(s) failed: A.B"},
        "accept/toyCase": {**step, "state": "done", "status": "green", "message": "5 green"},
      },
      "matrix": {"accept/toyCase": {**step, "state": "done", "status": "orange", "message": "1 orange, 4 green"}},
      "tuolumne": {
        "accept/toyCase": {**step, "state": "failed", "status": "grey", "message": "judging failed: KeyError"},
        "run/toyCase": {**step, "state": "pending", "status": "grey", "message": ""},
      },
    }
  )
  text = summaryPage(status, [case])
  notes = text[text.index("Steps that did not pass:") :].splitlines()
  assert "- dane, `layer1`: 1 unit test(s) failed: A.B" in notes
  assert "- tuolumne, `accept/toyCase`: judging failed: KeyError" in notes
  assert "- matrix, `accept/toyCase`: 1 orange, 4 green" in notes
  assert not any("5 green" in line or "run/toyCase" in line for line in notes)


def test_summary_case_cells(case, monkeypatch):
  """! @brief A failed run shows red, an all-grey acceptance without a baseline shows "no baseline"."""
  step = {"updated": 0.0, "message": ""}
  status = statusOf(
    {
      "dane": {
        "run/toyCase": {**step, "state": "done", "status": "green"},
        "accept/toyCase": {**step, "state": "done", "status": "grey"},
      },
      "matrix": {
        "run/toyCase": {**step, "state": "failed", "status": "red"},
        "accept/toyCase": {**step, "state": "skipped", "status": "grey"},
      },
      "tuolumne": {
        "run/toyCase": {**step, "state": "submitted", "status": "grey"},
        "accept/toyCase": {**step, "state": "pending", "status": "grey"},
      },
    }
  )
  monkeypatch.setattr(report, "currentEpoch", lambda machine, name: (None, None))
  row = next(line for line in summaryPage(status, [case]).splitlines() if line.startswith("| [toyCase]"))
  assert row.split(" | ")[1:] == [
    '<span class="sdmv-grey">no baseline</span>',
    '<span class="sdmv-red">run failed</span>',
    "pending |",
  ]
  monkeypatch.setattr(report, "currentEpoch", lambda machine, name: ({}, [{}]))
  assert report.caseCell(status, "dane", "toyCase") == '<span class="sdmv-grey">not run</span>'


def test_case_page_failed_run(tmp_path, monkeypatch):
  """! @brief The case page of a failed run shows "run failed" with the message of the run."""
  case = next(c for c in loadCases(2) if c.name == "coalescenceHall")
  step = {"updated": 0.0}
  status = statusOf(
    {
      "dane": {
        "run/coalescenceHall": {**step, "state": "failed", "status": "red", "message": "m000: 12: amrex::Abort"},
        "accept/coalescenceHall": {**step, "state": "skipped", "status": "grey", "message": "not run"},
      }
    }
  )
  status["cycle"] = "c1"
  monkeypatch.setattr(report, "currentEpoch", lambda machine, name: (None, None))
  text = casePage(case, status, tmp_path, tmp_path / "out")
  assert 'Result: <span class="sdmv-red">run failed</span>. m000: 12: amrex::Abort' in text


def test_publishable_cuts_paths():
  """! @brief Absolute paths in a message keep only their last component."""
  message = "judging failed: FileNotFoundError: [Errno 2] No such file: '/scratch/u/runs/c1/case/m000.npz'"
  assert publishable(message) == "judging failed: FileNotFoundError: [Errno 2] No such file: 'm000.npz'"
  assert publishable("job failed:\n  see /p/u/x/out.log") == "job failed: see out.log"
  assert publishable("lost ~/runs/a/b and /scratch//user/c") == "lost b and c"
  kept = [
    "3 unit test(s) failed: SDM/CondTest.Grows/0",
    "Source/Particles/x.cpp:12",
    "kg/m/s",
    "https://h.org/a/pull/1",
  ]
  for message in kept:
    assert publishable(message) == message


def test_case_page_figures_with_baseline(tmp_path, monkeypatch):
  """! @brief A case page draws every metric of the test members over the baseline, with the accept table."""
  case = next(c for c in loadCases(2) if c.name == "coalescenceHall")
  radius = np.geomspace(1.0, 1000.0, 50)
  rng = np.random.default_rng(2)

  def member():
    """! @brief Synthetic metrics of one member."""
    shape = np.exp(-((np.log(radius) - 3) ** 2))
    curves = {f"g_{t}": shape * (1 + 0.05 * rng.standard_normal(50)) for t in (600, 1200, 1800)}
    return {
      "radius_um": radius,
      "number_ratio_1800": 0.5 + 0.01 * rng.standard_normal(),
      "mass_ratio_1800": 1.0,
      **curves,
    }

  case_dir = tmp_path / "cycles" / "c1" / "dane" / case.name
  case_dir.mkdir(parents=True)
  for i in range(3):
    np.savez(case_dir / f"m{i:03d}.npz", **member())
  (case_dir / "accept.json").write_text(json.dumps({m.name: {"status": "green", "p": 0.5} for m in case.metrics}))
  baseline = [{k: np.atleast_1d(v) for k, v in member().items()} for _ in range(10)]
  monkeypatch.setattr(report, "currentEpoch", lambda machine, name: (1, baseline))
  step = {"state": "done", "status": "green", "message": "8 green", "updated": 0.0}
  status = statusOf({"dane": {f"accept/{case.name}": step}})
  status["cycle"] = "c1"
  text = casePage(case, status, tmp_path, tmp_path / "out")
  for metric in case.metrics:
    name = f"{case.name}_dane_{metric.name}.svg"
    assert (tmp_path / "out" / "figures" / name).stat().st_size > 0
    assert f"(figures/{name})" in text
    svg = (tmp_path / "out" / "figures" / name).read_text()
    assert "baseline (10)" in svg and "test (3)" in svg
  assert "| p 0.5 |" in text
