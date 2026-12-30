"""! @file test_cycleState.py
@brief Step graph, skips, state files and the tick lock.
"""

from pathlib import Path

import pytest

from sdmVerify import cli
from sdmVerify.config import loadCases
from sdmVerify.cycleState import MachineState, Step, TickLock, worstStatus
from sdmVerify.steps import buildGraph
from sdmVerify.steps.common import SEED_SPACING, memberSeed


def test_graph_order(tmp_path, case):
  """! @brief Layer-2 runs wait for layer 1, and accept steps wait for their runs."""
  state = MachineState(tmp_path, "dane")
  buildGraph(state, [*loadCases(1), case], "dane")
  assert state.steps["run/toyCase"].depends_on == ["layer1"]
  assert state.steps["accept/toyCase"].depends_on == ["run/toyCase"]
  assert [s.step_id for s in state.ready()] == ["source"]


def test_failure_skips_dependents(tmp_path, case):
  """! @brief A failed build skips every later step."""
  state = MachineState(tmp_path, "dane")
  buildGraph(state, [*loadCases(1), case], "dane")
  state.steps["source"].setState("done", "green")
  state.steps["build"].setState("failed", "red")
  state.propagateSkips()
  assert state.steps["accept/toyCase"].state == "skipped"
  assert state.finished()


def test_state_round_trip(tmp_path):
  """! @brief A saved state reads back with the same steps."""
  state = MachineState(tmp_path, "dane")
  state.add(Step("build", "build", jobs=["42"]))
  state.save()
  again = MachineState(tmp_path, "dane")
  assert again.steps["build"].jobs == ["42"]


def test_lock_excludes_second_tick(tmp_path):
  """! @brief A second tick does not get the lock while the first holds it."""
  with TickLock(tmp_path, "dane") as first:
    assert first.acquired
    with TickLock(tmp_path, "dane") as second:
      assert not second.acquired
  with TickLock(tmp_path, "dane") as third:
    assert third.acquired


def test_seeds_do_not_overlap():
  """! @brief Baseline and test seeds differ, and consecutive members are SEED_SPACING apart."""
  baseline = {memberSeed(i, test=False) for i in range(100)}
  test = {memberSeed(i, test=True) for i in range(100)}
  assert not baseline & test
  assert memberSeed(1) - memberSeed(0) == SEED_SPACING


def test_worst_status():
  """! @brief The worst colour wins; grey only when nothing ran."""
  assert worstStatus(["green", "orange", "grey"]) == "orange"
  assert worstStatus(["grey"]) == "grey"


def test_retry_resets_step_and_its_skips(tmp_path):
  """! @brief A retried step and the steps it skipped are pending again; done steps stay done."""
  state = MachineState(tmp_path, "dane")
  state.add(Step("source", "source")).setState("done", "green")
  build = state.add(Step("build", "build", depends_on=["source"]))
  build.setState("failed", "red", "build failed")
  build.jobs = ["1"]
  state.add(Step("layer1", "layer1", depends_on=["build"]))
  state.add(Step("run/a", "run", case="a", depends_on=["layer1"]))
  state.propagateSkips()
  assert state.steps["run/a"].state == "skipped"
  assert sorted(state.retry("build")) == ["build", "layer1", "run/a"]
  assert all(state.steps[s].state == "pending" for s in ("build", "layer1", "run/a"))
  assert state.steps["build"].jobs == [] and state.steps["source"].state == "done"
  assert [s.step_id for s in state.ready()] == ["build"]


def test_redo_done_step(tmp_path):
  """! @brief With redo, a done step and every step after it become pending; without, it is refused."""
  state = MachineState(tmp_path, "dane")
  state.add(Step("build", "build"))
  state.add(Step("layer1", "layer1", depends_on=["build"]))
  state.add(Step("run/a", "run", case="a", depends_on=["layer1"]))
  state.steps["build"].setState("done", "green", "built")
  state.steps["layer1"].setState("failed", "red", "crashed")
  state.steps["run/a"].setState("skipped", "grey", "not run")
  with pytest.raises(ValueError):
    state.retry("build")
  assert sorted(state.retry("build", redo=True)) == ["build", "layer1", "run/a"]


def test_alone_redoes_done_step_only(tmp_path):
  """! @brief With alone, a done step is pending again and the steps after it keep their state, even a running one."""
  state = MachineState(tmp_path, "dane")
  state.add(Step("build", "build")).setState("done", "green", "built")
  state.add(Step("layer1", "layer1", depends_on=["build"])).setState("done", "red", "1 unit test failed")
  state.add(Step("run/a", "run", case="a", depends_on=["layer1"])).setState("done", "green", "clean")
  state.add(Step("run/b", "run", case="b", depends_on=["layer1"])).setState("submitted", "grey", "job(s) 7")
  state.steps["layer1"].data = {"tests": {"SDM_Box": "green"}}
  assert state.retry("layer1", alone=True) == ["layer1"]
  assert state.steps["layer1"].state == "pending" and state.steps["layer1"].data == {}
  assert (state.steps["run/a"].state, state.steps["run/b"].state) == ("done", "submitted")
  assert [s.step_id for s in state.ready()] == ["layer1"]
  state.steps["run/a"].setState("failed", "red", "crashed")
  with pytest.raises(ValueError):
    state.retry("run/a", alone=True)


def test_cancel_submitted_step(tmp_path):
  """! @brief Cancelling marks a submitted step failed and returns its jobs; a done step is refused."""
  state = MachineState(tmp_path, "dane")
  state.add(Step("run/a", "run", case="a"))
  state.add(Step("run/b", "run", case="b"))
  state.steps["run/a"].setState("submitted", "grey", "job(s) 7, 8")
  state.steps["run/a"].jobs = ["7", "8"]
  state.steps["run/b"].setState("done", "green", "clean")
  assert state.cancel("run/a") == ["7", "8"]
  assert state.steps["run/a"].state == "failed"
  with pytest.raises(ValueError):
    state.cancel("run/b")


def test_lock_release_renames_busy_directory(tmp_path, monkeypatch):
  """! @brief A lock directory that cannot be removed is renamed, and the next lock removes it."""
  with TickLock(tmp_path, "dane") as lock:
    assert lock.acquired
    monkeypatch.setattr(Path, "rmdir", lambda self: (_ for _ in ()).throw(OSError(39, "Directory not empty")))
  monkeypatch.undo()
  assert not (tmp_path / "locks" / "tick.dane").exists()
  assert len(list((tmp_path / "locks").glob("tick.dane.released.*"))) == 1
  with TickLock(tmp_path, "dane") as lock:
    assert lock.acquired
  assert not list((tmp_path / "locks").glob("tick.dane*"))


def test_cli_retry_refusal_is_one_line(tmp_path, monkeypatch):
  """! @brief cycle retry of a missing or running step exits with one line, not a traceback."""
  monkeypatch.setenv("ERF_SDM_VERIF_PATH", str(tmp_path / "results"))
  monkeypatch.setenv("ERF_SDM_VERIF_SCRATCH", str(tmp_path / "scratch"))
  monkeypatch.setenv("ERF_SDM_VERIF_LCBANK", "testbank")
  directory = tmp_path / "results" / "cycles" / "c1"
  directory.mkdir(parents=True)
  (directory / "manifest.yaml").write_text("cycle: c1\n")
  state = MachineState(directory, "dane")
  state.add(Step("build", "build")).setState("submitted", "grey", "running")
  state.save()
  before = state.path.read_text()
  with pytest.raises(SystemExit, match=r"^dane: no step nosuch$"):
    cli.main(["--machine", "dane", "cycle", "retry", "nosuch", "--cycle", "c1"])
  with pytest.raises(SystemExit, match=r"^dane: step build is submitted, not failed or skipped$"):
    cli.main(["--machine", "dane", "cycle", "retry", "build", "--cycle", "c1"])
  assert state.path.read_text() == before
  assert not list((tmp_path / "results" / "locks").glob("tick.dane*"))
