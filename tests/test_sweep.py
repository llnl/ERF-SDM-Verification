"""! @file test_sweep.py
@brief A case with a sweep: one run per point in each member's job, judged on every point.
"""

import itertools
import re

import yaml

from sdmVerify import tick as tickModule
from sdmVerify.config import loadCase, loadMachine
from sdmVerify.cycleState import Step
from sdmVerify.reduction import sweepRuns
from sdmVerify.steps import source as sourceStep
from sdmVerify.steps.run import judgeMembers, memberLogs

from .test_tick import makeCycle

FINALIZED = "AMReX (26.12) finalized\n"


def sweepCase(tmp_path, **extra):
  """! @brief A deterministic layer-2 case with a sweep of two points, with extra case.yaml entries."""
  directory = tmp_path / "cases" / "layer2" / "sweepCase"
  directory.mkdir(parents=True)
  data = {
    "layer": 2,
    "description": "sweep case",
    "inputs": "inputs",
    "sweep": {"cold": "prob.T_pert=-10", "warm": "prob.T_pert=10"},
    "resources": {"dane": {"nodes": 1, "ranks": 1, "walltime": "00:10:00"}},
    "metrics": [{"name": "ratio", "kind": "scalar", "test": "reference", "tolerance": 0.1, "reference": 1.0}],
    **extra,
  }
  (directory / "case.yaml").write_text(yaml.safe_dump(data))
  (directory / "inputs").write_text("max_step = 10\n")
  return loadCase(directory)


def test_sweep_job_runs_every_point(site, tmp_path, monkeypatch):
  """! @brief The run job runs each point with its options and joins the point logs."""
  case = sweepCase(tmp_path)
  monkeypatch.setattr(tickModule, "loadCases", lambda: [case])
  monkeypatch.setattr(sourceStep.erfSource, "cloneCommit", lambda *a: site.scratch)
  monkeypatch.setattr(sourceStep.erfSource, "recordSubmodules", lambda *a: None)
  ids = itertools.count(1)
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  monkeypatch.setattr(ticker.scheduler, "submit", lambda path: str(next(ids)))
  monkeypatch.setattr(ticker.scheduler, "queryStates", lambda job_ids: dict.fromkeys(job_ids, "completed"))
  makeCycle(site, [case])
  ticker.run()
  ticker.paths.build.mkdir(parents=True, exist_ok=True)
  (ticker.paths.build / "erf_exec.path").write_text("/bin/true\n")
  ticker.run()
  script = next(ticker.paths.jobs.glob("run.sweepCase.*.sh")).read_text()
  assert "prob.T_pert=-10" in script and "prob.T_pert=10" in script
  assert "m000.cold.log" in script and "m000.warm.log" in script
  assert script.index("cat ") < script.index("reduceMember.sh")


def test_split_sweep_runs_one_point_per_job(site, tmp_path, monkeypatch):
  """! @brief With split_sweep, each point runs in its own job, and a job after all of them reduces."""
  case = sweepCase(tmp_path, split_sweep=True)
  monkeypatch.setattr(tickModule, "loadCases", lambda: [case])
  monkeypatch.setattr(sourceStep.erfSource, "cloneCommit", lambda *a: site.scratch)
  monkeypatch.setattr(sourceStep.erfSource, "recordSubmodules", lambda *a: None)
  ids = itertools.count(1)
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  monkeypatch.setattr(ticker.scheduler, "submit", lambda path: str(next(ids)))
  monkeypatch.setattr(ticker.scheduler, "queryStates", lambda job_ids: dict.fromkeys(job_ids, "completed"))
  makeCycle(site, [case])
  ticker.run()
  ticker.paths.build.mkdir(parents=True, exist_ok=True)
  (ticker.paths.build / "erf_exec.path").write_text("/bin/true\n")
  results = ticker.paths.caseResults(case.name)
  results.mkdir(parents=True, exist_ok=True)
  stale = [results / name for name in ("m000.log", "m000.npz", "m000.warm.log")]
  for path in stale:
    path.write_text(FINALIZED)
  ticker.run()
  assert not any(path.exists() for path in stale)
  scripts = [p.read_text() for p in sorted(ticker.paths.jobs.glob("run.sweepCase.*.sh"))]
  assert len(scripts) == 3
  cold, warm, reduce = scripts
  assert "prob.T_pert=-10" in cold and "prob.T_pert=10" not in cold.replace("prob.T_pert=-10", "")
  assert "prob.T_pert=10" in warm and "prob.T_pert=-10" not in warm
  assert all("reduceMember.sh" not in t and "--dependency" not in t for t in (cold, warm))
  assert "runMember.sh" not in reduce and re.search(r"#SBATCH --dependency=afterany:(\d+):(\d+)\n", reduce)
  assert "m000.cold.log" in reduce and reduce.index("cat ") < reduce.index("reduceMember.sh")


def test_judge_needs_every_point(tmp_path):
  """! @brief A member is incomplete while one point has not finalized."""
  case = sweepCase(tmp_path)
  results = tmp_path / "results"
  results.mkdir()
  (results / "m000.cold.log").write_text(FINALIZED)
  (results / "m000.warm.log").write_text("Coarse STEP 3 ends\n")
  (results / "m000.log").write_text(FINALIZED + "Coarse STEP 3 ends\n")
  (results / "m000.npz").write_bytes(b"")
  step = Step("run/sweepCase", "run", case="sweepCase")
  judgeMembers(step, results, ["m000"], need_metrics=True, required=lambda tag: memberLogs(case, results, tag))
  assert step.state == "failed"
  (results / "m000.warm.log").write_text(FINALIZED)
  judgeMembers(step, results, ["m000"], need_metrics=True, required=lambda tag: memberLogs(case, results, tag))
  assert step.state == "done"


def test_sweep_runs(tmp_path):
  """! @brief Each point's run directory comes with its own screen output."""
  member = tmp_path / "m000"
  (member / "cold").mkdir(parents=True)
  (member / "warm").mkdir()
  points = sweepRuns(member, tmp_path / "results" / "m000.log")
  assert points["warm"] == (member / "warm", tmp_path / "results" / "m000.warm.log")
