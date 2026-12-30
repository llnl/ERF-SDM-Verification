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
