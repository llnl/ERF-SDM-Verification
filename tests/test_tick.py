"""! @file test_tick.py
@brief A tick with a fake scheduler: steps advance and every job script calls the scripts/ commands.
"""

import dataclasses
import itertools

import pytest
import yaml

from sdmVerify import tick as tickModule
from sdmVerify.config import loadCases, loadMachine
from sdmVerify.cycleState import setCurrentCycle
from sdmVerify.steps import source as sourceStep


def makeCycle(site, cases):
  """! @brief A cycle on Dane with the given cases, without contacting any repository."""
  cycle_dir = site.results_dir / "cycles" / "c1"
  cycle_dir.mkdir(parents=True)
  manifest = {
    "erf": {"sha": "a" * 40, "ref": "development"},
    "mode": "test",
    "machines": {"dane": {}},
    "cases": {c.name: {} for c in cases},
  }
  (cycle_dir / "manifest.yaml").write_text(yaml.safe_dump(manifest))
  setCurrentCycle(site.results_dir, "c1")
  return cycle_dir


def test_tick_flow(site, case, monkeypatch):
  """! @brief Source, build, layer 1 (no gold files: grey) and the run step advance over two ticks."""
  cases = [*loadCases(1), case]
  monkeypatch.setattr(tickModule, "loadCases", lambda: cases)
  monkeypatch.setattr(sourceStep.erfSource, "cloneCommit", lambda *a: site.scratch)
  monkeypatch.setattr(sourceStep.erfSource, "recordSubmodules", lambda *a: None)
  ids = itertools.count(1)
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  monkeypatch.setattr(ticker.scheduler, "submit", lambda path: str(next(ids)))
  monkeypatch.setattr(ticker.scheduler, "queryStates", lambda job_ids: dict.fromkeys(job_ids, "completed"))
  makeCycle(site, cases)

  state = ticker.run()
  assert state.steps["source"].state == "done"
  assert state.steps["build"].state == "submitted"
  build_script = next(ticker.paths.jobs.glob("build.*.sh")).read_text()
  assert "scripts/buildERF.sh" in build_script and "machines/dane/env.sh" in build_script

  ticker.paths.build.mkdir(parents=True, exist_ok=True)
  (ticker.paths.build / "erf_exec.path").write_text("/bin/true\n")
  state = ticker.run()
  assert state.steps["build"].state == "done"
  assert state.steps["layer1"].status == "grey"
  assert state.steps["run/toyCase"].state == "submitted"
  run_script = next(ticker.paths.jobs.glob("run.toyCase.*.sh")).read_text()
  assert run_script.count("scripts/runMember.sh") == 5
  assert "erf.fix_random_seed=0 erf.random_seed=501000" in run_script
  assert "scripts/reduceMember.sh" in run_script


def test_rerun_after_partial_tick(site, case, monkeypatch):
  """! @brief Members recorded as submitted are not submitted again by the next tick."""
  cases = [case]
  monkeypatch.setattr(tickModule, "loadCases", lambda: cases)
  monkeypatch.setattr(sourceStep.erfSource, "cloneCommit", lambda *a: site.scratch)
  monkeypatch.setattr(sourceStep.erfSource, "recordSubmodules", lambda *a: None)
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  ids = itertools.count(1)
  monkeypatch.setattr(ticker.scheduler, "submit", lambda path: str(next(ids)))
  monkeypatch.setattr(ticker.scheduler, "queryStates", lambda job_ids: dict.fromkeys(job_ids, "queued"))
  makeCycle(site, cases)
  ticker.run()
  ticker.paths.build.mkdir(parents=True, exist_ok=True)
  (ticker.paths.build / "erf_exec.path").write_text("/bin/true\n")
  ticker.state.steps["build"].setState("done", "green")
  ticker.state.save()
  state = ticker.run()
  run = state.steps["run/toyCase"]
  assert run.state == "submitted" and run.data["submitted_members"] == [0, 1, 2, 3, 4]
  jobs_before = list(run.jobs)
  state = ticker.run()
  assert state.steps["run/toyCase"].jobs == jobs_before


def test_new_cycle_ids_are_numbered(site, monkeypatch):
  """! @brief A second cycle of the same day, commit and mode gets the suffix -2."""
  monkeypatch.setattr(tickModule.erfSource, "resolveCommit", lambda *a: "b" * 40)
  monkeypatch.setattr(tickModule.erfSource, "writeManifest", lambda *a: None)
  first = tickModule.newCycle(site, "development", ["dane"])
  second = tickModule.newCycle(site, "development", ["dane"])
  assert second == f"{first}-2"


def test_new_cycle_with_named_cases(site, case, monkeypatch):
  """! @brief cycle new --cases writes only the named cases into the manifest; an unknown name stops it."""
  other = dataclasses.replace(case, name="otherCase")
  monkeypatch.setattr(tickModule, "loadCases", lambda: [case, other])
  monkeypatch.setattr(tickModule.erfSource, "resolveCommit", lambda *a: "b" * 40)
  written = {}
  monkeypatch.setattr(tickModule.erfSource, "writeManifest", lambda *a: written.update(cases=[c.name for c in a[4]]))
  tickModule.newCycle(site, "development", ["dane"], "baseline", ["otherCase"])
  assert written["cases"] == ["otherCase"]
  with pytest.raises(SystemExit):
    tickModule.newCycle(site, "development", ["dane"], "baseline", ["noSuchCase"])


def test_tick_an_earlier_cycle(site, case, monkeypatch):
  """! @brief A tick given a cycle id advances that cycle while another cycle is active."""
  monkeypatch.setattr(tickModule, "loadCases", lambda: [case])
  monkeypatch.setattr(sourceStep.erfSource, "cloneCommit", lambda *a: site.scratch)
  monkeypatch.setattr(sourceStep.erfSource, "recordSubmodules", lambda *a: None)
  makeCycle(site, [case])
  setCurrentCycle(site.results_dir, "later")
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  monkeypatch.setattr(ticker.scheduler, "submit", lambda path: "1")
  monkeypatch.setattr(ticker.scheduler, "queryStates", lambda job_ids: dict.fromkeys(job_ids, "queued"))
  state = ticker.run("c1")
  assert ticker.cycle_id == "c1" and state.steps["source"].state == "done"
  with pytest.raises(SystemExit):
    ticker.run()


def test_build_reused(site, case, monkeypatch):
  """! @brief A build with a matching build key is reused without a job; another key builds again."""
  from sdmVerify.steps import build as buildStep
  from sdmVerify.steps.common import Paths

  cases = [case]
  monkeypatch.setattr(tickModule, "loadCases", lambda: cases)
  monkeypatch.setattr(sourceStep.erfSource, "cloneCommit", lambda *a: site.scratch)
  monkeypatch.setattr(sourceStep.erfSource, "recordSubmodules", lambda *a: None)
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  monkeypatch.setattr(ticker.scheduler, "submit", lambda path: "1")
  makeCycle(site, cases)
  build_dir = Paths(site, "dane", "c1", "a" * 40).build
  build_dir.mkdir(parents=True, exist_ok=True)
  (build_dir / "erf_exec.path").write_text("/bin/true\n")
  (build_dir / "build.key").write_text("other\n")
  assert ticker.run().steps["build"].state == "submitted"

  key = buildStep.buildKey(ticker.machine, buildStep.goldDirectory(ticker.machine, site) or "")
  (build_dir / "build.key").write_text(key + "\n")
  (site.results_dir / "cycles" / "c1" / "state.dane.json").unlink()
  assert ticker.run().steps["build"].state == "done"


def test_build_waits_for_another_cycle(site, case, monkeypatch):
  """! @brief A cycle waits while another cycle's build job of the same commit is queued; then it reuses it."""
  from sdmVerify.steps import build as buildStep
  from sdmVerify.steps.common import Paths

  monkeypatch.setattr(tickModule, "loadCases", lambda: [case])
  monkeypatch.setattr(sourceStep.erfSource, "cloneCommit", lambda *a: site.scratch)
  monkeypatch.setattr(sourceStep.erfSource, "recordSubmodules", lambda *a: None)
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  monkeypatch.setattr(ticker.scheduler, "submit", lambda path: "1")
  makeCycle(site, [case])
  build_dir = Paths(site, "dane", "c1", "a" * 40).build
  build_dir.mkdir(parents=True, exist_ok=True)
  (build_dir / "build.cycle").write_text("c0\n")
  step = ticker.run().steps["build"]
  assert step.state == "pending" and "c0" in step.message and not step.jobs

  key = buildStep.buildKey(ticker.machine, buildStep.goldDirectory(ticker.machine, site) or "")
  (build_dir / "erf_exec.path").write_text("/bin/true\n")
  (build_dir / "build.key").write_text(key + "\n")
  (build_dir / "build.cycle").unlink()
  assert ticker.run().steps["build"].state == "done"


def test_build_job_names_its_cycle(site, case, monkeypatch):
  """! @brief A submitted build writes build.cycle; its finish removes it."""
  from sdmVerify.steps.common import Paths

  monkeypatch.setattr(tickModule, "loadCases", lambda: [case])
  monkeypatch.setattr(sourceStep.erfSource, "cloneCommit", lambda *a: site.scratch)
  monkeypatch.setattr(sourceStep.erfSource, "recordSubmodules", lambda *a: None)
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  monkeypatch.setattr(ticker.scheduler, "submit", lambda path: "1")
  monkeypatch.setattr(ticker.scheduler, "queryStates", lambda job_ids: dict.fromkeys(job_ids, "completed"))
  makeCycle(site, [case])
  build_dir = Paths(site, "dane", "c1", "a" * 40).build
  assert ticker.run().steps["build"].state == "submitted"
  assert (build_dir / "build.cycle").read_text().strip() == "c1"
  assert ticker.run().steps["build"].state == "failed"
  assert not (build_dir / "build.cycle").exists()


def test_baseline_cycle_leaves_out_layer1(site, case, monkeypatch):
  """! @brief A baseline cycle holds no layer-1 case."""
  cases = [*loadCases(1), case]
  monkeypatch.setattr(tickModule, "loadCases", lambda: cases)
  monkeypatch.setattr(tickModule.erfSource, "resolveCommit", lambda *a: "b" * 40)
  written = {}
  monkeypatch.setattr(tickModule.erfSource, "writeManifest", lambda *a: written.update(cases=[c.name for c in a[4]]))
  tickModule.newCycle(site, "development", ["dane"], "baseline")
  assert written["cases"] == [case.name]
