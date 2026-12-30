"""! @file test_layer3.py
@brief Layer-3 cases: which layer-2 runs hold them back, smoke runs of every sweep point, cases added to
the active cycle.
"""

import itertools

import pytest
import yaml

from sdmVerify import tick as tickModule
from sdmVerify.config import loadCase, loadMachine
from sdmVerify.cycleState import MachineState
from sdmVerify.steps import buildGraph
from sdmVerify.steps import source as sourceStep
from sdmVerify.steps.run import initialParticlesPerCell

from .test_tick import makeCycle

FINALIZED = "AMReX (26.12) finalized\n"


def writeCase(tmp_path, layer, name, **extra):
  """! @brief A case of a layer with extra case.yaml entries."""
  directory = tmp_path / "cases" / f"layer{layer}" / name
  directory.mkdir(parents=True)
  data = {
    "layer": layer,
    "description": name,
    "inputs": "inputs",
    "resources": {"dane": {"nodes": 1, "ranks": 4, "walltime": "01:00:00"}},
    **extra,
  }
  (directory / "case.yaml").write_text(yaml.safe_dump(data))
  (directory / "inputs").write_text("max_step = 10\n")
  return loadCase(directory)


def test_layer3_waits_only_for_blocking_layer2_runs(tmp_path):
  """! @brief A layer-2 case with blocks_layer3: false does not hold back the layer-3 runs."""
  short = writeCase(tmp_path, 2, "shortCase")
  long = writeCase(tmp_path, 2, "longCase", blocks_layer3=False)
  cloud = writeCase(tmp_path, 3, "cloudCase", smoke_steps=5)
  state = MachineState(tmp_path / "cycle", "dane")
  buildGraph(state, [short, long, cloud], "dane")
  assert sorted(state.steps["run/cloudCase"].depends_on) == ["run/shortCase", "smoke/cloudCase"]
  assert "run/longCase" in state.steps

  alone = MachineState(tmp_path / "cycle2", "dane")
  buildGraph(alone, [long, cloud], "dane")
  assert sorted(alone.steps["run/cloudCase"].depends_on) == ["build", "smoke/cloudCase"]


def test_smoke_runs_every_sweep_point(site, tmp_path, monkeypatch):
  """! @brief The smoke job runs each point for smoke_steps steps and passes only when every point log is complete."""
  case = writeCase(
    tmp_path, 3, "cloudCase", smoke_steps=7, split_sweep=True, sweep={"sdm": "", "bulk": "erf.moisture_model=Kessler"}
  )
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
  results = ticker.paths.caseResults("cloudCase")
  results.mkdir(parents=True, exist_ok=True)
  (results / "smoke.log").write_text(FINALIZED)
  (results / "smoke.bulk.log").write_text(FINALIZED)
  state = ticker.run()
  assert state.steps["smoke/cloudCase"].state == "submitted"
  assert not (results / "smoke.log").exists() and not (results / "smoke.bulk.log").exists()
  script = next(ticker.paths.jobs.glob("smoke.cloudCase.*.sh")).read_text()
  assert script.count("scripts/runMember.sh") == 2
  assert script.count("max_step=7") == 2
  assert "erf.moisture_model=Kessler" in script
  assert str(results / "smoke.sdm.log") in script and str(results / "smoke.bulk.log") in script
  assert f"> {results / 'smoke.log'}" in script
  assert "reduceMember.sh" not in script and "erf.check_int" not in script

  (results / "smoke.sdm.log").write_text("Coarse STEP 3 starts ...\nnan detected\n")
  state = ticker.run()
  assert state.steps["smoke/cloudCase"].status == "red"


def test_add_cases_to_the_active_cycle(site, tmp_path, monkeypatch):
  """! @brief cycle add puts new cases into the manifest once; the next tick adds their steps."""
  first = writeCase(tmp_path, 2, "firstCase")
  added = writeCase(tmp_path, 3, "addedCase", smoke_steps=5)
  monkeypatch.setattr(tickModule, "loadCases", lambda: [first, added])
  cycle_dir = makeCycle(site, [first])
  assert tickModule.addCases(site, ["addedCase"]) == ["addedCase"]
  assert tickModule.addCases(site, ["addedCase", "firstCase"]) == []
  manifest = yaml.safe_load((cycle_dir / "manifest.yaml").read_text())
  assert manifest["cases"]["addedCase"]["layer"] == 3
  with pytest.raises(SystemExit):
    tickModule.addCases(site, ["noSuchCase"])
  ticker = tickModule.Ticker(loadMachine("dane"), site, log=lambda line: None)
  ticker.load("c1")
  assert "smoke/addedCase" in ticker.state.steps and "accept/addedCase" in ticker.state.steps


def test_initial_particles_of_every_distribution(tmp_path):
  """! @brief The arena estimate counts the super-droplets of each initial distribution of a deck."""
  deck = tmp_path / "inputs"
  deck.write_text(
    "super_droplets_moisture.0.initial_particles_per_cell = 64  # mode 1\n"
    "super_droplets_moisture.1.initial_particles_per_cell = 32\n"
    "# super_droplets_moisture.2.initial_particles_per_cell = 16\n"
  )
  assert initialParticlesPerCell(deck) == 96
  deck.write_text("super_droplets_moisture.initial_particles_per_cell = 128\n")
  assert initialParticlesPerCell(deck) == 128
  deck.write_text("max_step = 10\n")
  assert initialParticlesPerCell(deck) == 0


def smokeLog(steps, evolve_seconds):
  """! @brief Screen output of a clean smoke run with a profiler table."""
  table = (
    "Name                 NCalls  Incl. Min  Incl. Avg  Incl. Max   Max %\n"
    f"ERF::Evolve()             1  {evolve_seconds:.4f}  {evolve_seconds:.4f}  {evolve_seconds:.4f}  90.00%\n"
  )
  return f"Coarse STEP {steps} ends. TIME = 1.0 DT = 0.5\n{table}{FINALIZED}"


def test_smoke_projects_the_run_time(tmp_path):
  """! @brief A smoke run fails when its cost per step, times the run's steps and the growth factor, exceeds
  walltime x segments of a point, and passes with the projections in its message otherwise."""
  from types import SimpleNamespace

  from sdmVerify.cycleState import Step
  from sdmVerify.steps import smoke

  case = writeCase(
    tmp_path,
    3,
    "cloudCase",
    smoke_steps=5,
    split_sweep=True,
    sweep={"sdm": "", "bulk": "erf.moisture_model=Kessler"},
  )
  (case.directory / "inputs").write_text("max_step = 100000\nstop_time = 5000.0\nerf.fixed_dt = 0.5\n")
  results = tmp_path / "results"
  results.mkdir()
  ticker = SimpleNamespace(
    cases={case.name: case}, machine=SimpleNamespace(name="dane"), paths=SimpleNamespace(caseResults=lambda c: results)
  )
  (results / "smoke.sdm.log").write_text(smokeLog(5, 1.0))
  (results / "smoke.bulk.log").write_text(smokeLog(5, 0.05))
  step = Step("smoke/cloudCase", "smoke", case.name)
  smoke.finish(ticker, step, [])
  assert step.status == "red"
  assert "sdm 1.1 h of 1.0 h" in step.message and "bulk" not in step.message
  case.resources["dane"]["point_segments"] = {"sdm": 2}
  smoke.finish(ticker, step, [])
  assert step.status == "green"
  assert "sdm 1.1 h of 1.9 h" in step.message and "bulk 0.1 h of 1.0 h" in step.message
  (results / "smoke.bulk.log").write_text(FINALIZED)
  smoke.finish(ticker, step, [])
  assert step.status == "green" and step.message.endswith("no projection for bulk")
  assert smoke.runSteps(case.directory / "inputs", ["max_step=50"]) == 50
  assert smoke.runSteps(case.directory / "inputs", ["max_step=-1"]) == 10000
  assert smoke.allowedHours("01:00:00", 3, 20000, 1.0e-4) == 0.0


def test_smoke_projects_whole_jobs_without_split_sweep(tmp_path):
  """! @brief Without split_sweep one job runs every point of all members of the mode in turn."""
  from types import SimpleNamespace

  from sdmVerify.cycleState import Step
  from sdmVerify.steps import smoke

  case = writeCase(
    tmp_path,
    3,
    "cloudCase",
    smoke_steps=5,
    members={"test": 3},
    sweep={"sdm": "", "bulk": "erf.moisture_model=Kessler"},
  )
  (case.directory / "inputs").write_text("max_step = 10000\n")
  results = tmp_path / "results"
  results.mkdir()
  ticker = SimpleNamespace(
    cases={case.name: case},
    machine=SimpleNamespace(name="dane"),
    paths=SimpleNamespace(caseResults=lambda c: results),
    mode="test",
  )
  (results / "smoke.sdm.log").write_text(smokeLog(5, 0.5))
  (results / "smoke.bulk.log").write_text(smokeLog(5, 0.05))
  step = Step("smoke/cloudCase", "smoke", case.name)
  smoke.finish(ticker, step, [])
  assert step.status == "red" and "cloudCase (3 member(s) x 2 run(s) per job) 1.8 h of 1.0 h" in step.message
