"""! @file test_sweep.py
@brief A case with a sweep: one run per point in each member's job or one job per point and segment,
judged on every point; restarts of a later segment.
"""

import dataclasses
import itertools
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from sdmVerify import config as configModule
from sdmVerify import tick as tickModule
from sdmVerify.config import ConfigError, loadCase, loadMachine
from sdmVerify.cycleState import MachineState, Step
from sdmVerify.reduction import sweepRuns
from sdmVerify.steps import source as sourceStep
from sdmVerify.steps.run import arenaOption, judgeMembers, memberLogs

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


def splitTicker(site, tmp_path, monkeypatch, **extra):
  """! @brief A Dane ticker with a split_sweep case whose build exists, before the run step is submitted.
  @return ticker, case, results directory of the case
  """
  case = sweepCase(tmp_path, split_sweep=True, **extra)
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
  return ticker, case, results


def runScripts(ticker):
  """! @brief Texts of the run job scripts of the sweep case, in submission order."""
  paths = ticker.paths.jobs.glob("run.sweepCase.*.sh")
  return [p.read_text() for p in sorted(paths, key=lambda p: [int(x) for x in p.name.split(".")[-3:-1]])]


def jobId(script):
  """! @brief Job ids in the dependency line of a script, or None."""
  match = re.search(r"#SBATCH --dependency=afterany:([\d:]+)\n", script)
  return match.group(1).split(":") if match else None


def test_split_sweep_runs_one_point_per_job(site, tmp_path, monkeypatch):
  """! @brief With split_sweep, each point runs in its own job, and a job after all of them reduces."""
  ticker, _, results = splitTicker(site, tmp_path, monkeypatch)
  stale = [results / name for name in ("m000.log", "m000.npz", "m000.warm.log")]
  for path in stale:
    path.write_text(FINALIZED)
  ticker.run()
  assert not any(path.exists() for path in stale)
  scripts = runScripts(ticker)
  assert len(scripts) == 3
  cold, warm, reduce = scripts
  assert "prob.T_pert=-10" in cold and "prob.T_pert=10" not in cold.replace("prob.T_pert=-10", "")
  assert "prob.T_pert=10" in warm and "prob.T_pert=-10" not in warm
  assert all("reduceMember.sh" not in t and "--dependency" not in t for t in (cold, warm))
  assert "runMember.sh" not in reduce and len(jobId(reduce)) == 2
  assert "m000.cold.log" in reduce and reduce.index("cat ") < reduce.index("reduceMember.sh")


def test_point_segments_chain_with_checkpoints(site, tmp_path, monkeypatch):
  """! @brief A point with two segments runs as a chain with checkpoints and its own walltime; the reduction waits."""
  resources = {
    "dane": {
      "nodes": 1,
      "ranks": 1,
      "walltime": "00:10:00",
      "checkpoint_interval": 50,
      "point_walltime": {"warm": "00:20:00"},
      "point_segments": {"warm": 2},
    }
  }
  ticker, _, _ = splitTicker(site, tmp_path, monkeypatch, resources=resources)
  ticker.run()
  scripts = runScripts(ticker)
  assert len(scripts) == 4
  cold, warm0, warm1, reduce = scripts
  assert "#SBATCH -t 00:10:00" in cold and "erf.check_int" not in cold
  assert all("#SBATCH -t 00:20:00" in t and "erf.check_int=50" in t for t in (warm0, warm1))
  assert "m000.warm.s0.log" in warm0 and "m000.warm.s1.log" in warm1
  first = int(jobId(warm1)[0])
  assert sorted(int(i) for i in jobId(reduce)) == [first - 1, first + 1]
  join = reduce.index("m000.warm.s0.log")
  assert join < reduce.index("m000.warm.s1.log") < reduce.index("m000.warm.log") < reduce.index("reduceMember.sh")


def test_retry_keeps_clean_points(site, tmp_path, monkeypatch):
  """! @brief A run step retried with keep_points runs again only the points that did not run cleanly."""
  resources = {"dane": {"nodes": 1, "ranks": 1, "walltime": "00:10:00", "point_segments": {"warm": 2}}}
  ticker, case, results = splitTicker(site, tmp_path, monkeypatch, resources=resources)
  ticker.run()
  ticker.run()
  state = MachineState(site.results_dir / "cycles" / "c1", "dane")
  assert state.steps["run/sweepCase"].state == "failed"
  (results / "m000.cold.log").write_text(FINALIZED)
  (results / "m000.warm.s0.log").write_text("Coarse STEP 3 ends\nOut of memory\n")
  (results / "m000.warm.s1.log").write_text(FINALIZED)
  for point in ("cold", "warm"):
    (ticker.paths.runs / case.name / "m000" / point).mkdir(parents=True)
  state.retry("run/sweepCase", keep_points=True)
  state.save()
  for path in ticker.paths.jobs.glob("run.sweepCase.*.sh"):
    path.unlink()
  ticker.run()
  scripts = runScripts(ticker)
  assert len(scripts) == 3
  warm0, warm1, reduce = scripts
  assert "m000.warm.s0.log" in warm0 and "m000.warm.s1.log" in warm1 and len(jobId(reduce)) == 1
  assert (results / "m000.cold.log").is_file() and not (results / "m000.warm.s0.log").exists()
  assert f"if [[ -f {results / 'm000.warm.s0.log'} ]]; then cat " in reduce


def test_retry_keeps_reduced_members(site, tmp_path, monkeypatch):
  """! @brief A retry with keep_points keeps a reduced member whole and runs only the other member."""
  ticker, case, results = splitTicker(site, tmp_path, monkeypatch, members={"test": 2})
  ticker.run()
  ticker.run()
  state = MachineState(site.results_dir / "cycles" / "c1", "dane")
  kept = [results / name for name in ("m000.log", "m000.cold.log", "m000.warm.log", "m000.npz")]
  for path in kept:
    path.write_text(FINALIZED)
  (results / "m001.cold.log").write_text(FINALIZED)
  (ticker.paths.runs / case.name / "m001" / "cold").mkdir(parents=True)
  state.retry("run/sweepCase", keep_points=True)
  state.save()
  for path in ticker.paths.jobs.glob("run.sweepCase.*.sh"):
    path.unlink()
  ticker.run()
  scripts = runScripts(ticker)
  assert len(scripts) == 2
  warm, reduce = scripts
  assert "m001.warm.log" in warm and "m000" not in warm and "m000" not in reduce
  assert all(path.is_file() for path in kept) and (results / "m001.cold.log").is_file()


def test_retry_reruns_members_not_cleanly_reduced(site, tmp_path, monkeypatch):
  """! @brief A retry with keep_points reruns a member whose run directory is still there or whose log failed."""
  ticker, case, results = splitTicker(site, tmp_path, monkeypatch, members={"test": 3})
  ticker.run()
  ticker.run()
  state = MachineState(site.results_dir / "cycles" / "c1", "dane")
  for tag in ("m000", "m001", "m002"):
    for name in (f"{tag}.log", f"{tag}.cold.log", f"{tag}.warm.log", f"{tag}.npz"):
      (results / name).write_text(FINALIZED)
  (ticker.paths.runs / case.name / "m001" / "cold").mkdir(parents=True)
  (results / "m002.log").write_text("Coarse STEP 3 ends\nOut of memory\n" + FINALIZED)
  state.retry("run/sweepCase", keep_points=True)
  state.save()
  for path in ticker.paths.jobs.glob("run.sweepCase.*.sh"):
    path.unlink()
  ticker.run()
  text = "".join(runScripts(ticker))
  assert "m000" not in text and "m001.warm.log" in text and "m002.cold.log" in text
  state = MachineState(site.results_dir / "cycles" / "c1", "dane")
  data = state.steps["run/sweepCase"].data
  assert "resume" not in data and sorted(data["submitted_members"]) == [0, 1, 2]
  assert (results / "m000.npz").is_file() and not (results / "m002.npz").exists()


def test_retry_of_reduced_members_judges_at_once(site, tmp_path, monkeypatch):
  """! @brief A retry with keep_points whose members were all reduced submits nothing and judges the step."""
  ticker, _, results = splitTicker(site, tmp_path, monkeypatch)
  ticker.run()
  ticker.run()
  state = MachineState(site.results_dir / "cycles" / "c1", "dane")
  for name in ("m000.log", "m000.cold.log", "m000.warm.log", "m000.npz"):
    (results / name).write_text(FINALIZED)
  state.retry("run/sweepCase", keep_points=True)
  state.save()
  for path in ticker.paths.jobs.glob("run.sweepCase.*.sh"):
    path.unlink()
  ticker.run()
  state = MachineState(site.results_dir / "cycles" / "c1", "dane")
  assert runScripts(ticker) == [] and state.steps["run/sweepCase"].state == "done"


def test_plain_retry_runs_every_point(site, tmp_path, monkeypatch):
  """! @brief A run step retried without keep_points runs every point again."""
  ticker, case, results = splitTicker(site, tmp_path, monkeypatch)
  ticker.run()
  ticker.run()
  state = MachineState(site.results_dir / "cycles" / "c1", "dane")
  (results / "m000.cold.log").write_text(FINALIZED)
  (ticker.paths.runs / case.name / "m000" / "cold").mkdir(parents=True)
  state.retry("run/sweepCase")
  state.save()
  for path in ticker.paths.jobs.glob("run.sweepCase.*.sh"):
    path.unlink()
  ticker.run()
  assert len(runScripts(ticker)) == 3 and not (results / "m000.cold.log").exists()


def runSegment(tmp_path, segment, previous_logs, checkpoints):
  """! @brief Run scripts/runMember.sh for a later segment with a launcher that only records its arguments.
  @return completed process, run directory, log of the segment
  """
  repo = tmp_path / "repo"
  (repo / "scripts").mkdir(parents=True)
  shutil.copy(Path(__file__).parents[1] / "scripts" / "runMember.sh", repo / "scripts")
  launcher = repo / "machines" / "fake" / "launch.sh"
  launcher.parent.mkdir(parents=True)
  launcher.write_text('#!/usr/bin/env bash\nlog=$3; shift 3; echo "$@" > "${log}"\n')
  launcher.chmod(0o755)
  run_dir, results = tmp_path / "run", tmp_path / "results"
  results.mkdir()
  for name in checkpoints:
    (run_dir / name).mkdir(parents=True)
  for k, text in enumerate(previous_logs):
    (results / f"m000.p.s{k}.log").write_text(text)
  log = results / f"m000.p.s{segment}.log"
  arguments = ["fake", "erf", str(tmp_path), "inputs", str(run_dir), str(log), "1", "1", str(segment), "x=1"]
  process = subprocess.run(["bash", str(repo / "scripts" / "runMember.sh"), *arguments], capture_output=True, text=True)
  return process, run_dir, log


def test_segment_restarts_from_last_complete_checkpoint(tmp_path):
  """! @brief A later segment restarts from the newest checkpoint whose next step started, and deletes the others."""
  steps = "".join(f"Coarse STEP {n} starts ...\n" for n in range(1, 260))
  process, run_dir, log = runSegment(tmp_path, 1, [steps], ["chk00100", "chk00200", "chk00300"])
  assert process.returncode == 0, process.stderr
  assert log.read_text().split() == ["erf", "inputs", "erf.restart=chk00200", "x=1"]
  assert sorted(p.name for p in run_dir.iterdir()) == ["chk00200"]


def test_segment_searches_every_earlier_log(tmp_path):
  """! @brief A checkpoint certified by an older segment's log is used when the segment before ran no step."""
  steps = "".join(f"Coarse STEP {n} starts ...\n" for n in range(1, 230))
  process, run_dir, log = runSegment(tmp_path, 2, [steps, "srun: error\n"], ["chk00200", "chk00300"])
  assert process.returncode == 0, process.stderr
  assert "erf.restart=chk00200" in log.read_text() and sorted(p.name for p in run_dir.iterdir()) == ["chk00200"]


def test_segment_after_finished_run_does_nothing(tmp_path):
  """! @brief A segment after one that finished the run leaves the run directory as it is."""
  process, run_dir, log = runSegment(tmp_path, 2, [FINALIZED, "Segment 0 finished the run\n"], ["chk00100"])
  assert process.returncode == 0, process.stderr
  assert "nothing to run" in log.read_text() and (run_dir / "chk00100").is_dir()


def test_point_resources_name_sweep_points(tmp_path):
  """! @brief point_segments needs split_sweep and names only sweep points."""
  dane = {"nodes": 1, "ranks": 1, "walltime": "00:10:00"}
  with pytest.raises(ConfigError, match="needs split_sweep"):
    sweepCase(tmp_path / "a", resources={"dane": {**dane, "point_segments": {"warm": 2}}})
  with pytest.raises(ConfigError, match="at least 1"):
    sweepCase(tmp_path / "c", split_sweep=True, resources={"dane": {**dane, "point_segments": {"warm": 0}}})
  with pytest.raises(ConfigError, match="names no sweep point: hot"):
    sweepCase(tmp_path / "b", split_sweep=True, resources={"dane": {**dane, "point_walltime": {"hot": "01:00:00"}}})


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
  """! @brief Each point's run directory comes with its own screen output; a plotfile left in the member is no point."""
  member, results = tmp_path / "m000", tmp_path / "results"
  for name in ("cold", "warm", "plt00000"):
    (member / name).mkdir(parents=True)
  (member / "plt00000" / "Header").write_text("HyperCLaw-V1.1\n")
  points = sweepRuns(member, results / "m000.log")
  assert sorted(points) == ["cold", "warm"]
  assert points["warm"] == (member / "warm", results / "m000.warm.log")


def sharing(monkeypatch):
  """! @brief Let runs on Dane share a job, as on a machine whose profile sets concurrent_runs."""
  real = configModule.loadMachine
  monkeypatch.setattr(configModule, "loadMachine", lambda name: dataclasses.replace(real(name), concurrent_runs=True))


def test_points_per_job_packs_members(site, tmp_path, monkeypatch):
  """! @brief points_per_job runs one point of several members in one job; each reduction waits for its jobs."""
  sharing(monkeypatch)
  resources = {"dane": {"nodes": 1, "ranks": 1, "walltime": "00:10:00", "points_per_job": 2}}
  ticker, _, _ = splitTicker(site, tmp_path, monkeypatch, resources=resources, members={"test": 3})
  ticker.run()
  scripts = runScripts(ticker)
  assert len(scripts) == 7
  cold01, cold2, warm01, warm2, *reduces = scripts
  assert "#SBATCH -J sdmv-sweepCase-m000-m001.cold" in cold01 and "#SBATCH -J sdmv-sweepCase-m002.cold" in cold2
  assert cold01.count("runMember.sh") == 2 and cold01.count("|| true; } &") == 2 and cold01.rstrip().endswith("wait")
  assert "m000.warm.log" in warm01 and "m001.warm.log" in warm01 and warm2.count("runMember.sh") == 1
  assert "&" not in cold2.split("runMember.sh", 1)[1]
  assert "export ERF_SDM_VERIF_CONCURRENT_RUNS=2\n" in cold01 and "CONCURRENT_RUNS" not in cold2
  first = int(jobId(reduces[0])[0])
  assert [sorted(int(i) for i in jobId(r)) for r in reduces] == [
    [first, first + 2],
    [first, first + 2],
    [first + 1, first + 3],
  ]
  state = MachineState(site.results_dir / "cycles" / "c1", "dane")
  assert state.steps["run/sweepCase"].data["submitted_members"] == [0, 1, 2]


def test_points_per_job_needs_split_sweep_and_room(tmp_path):
  """! @brief points_per_job needs a split_sweep case, a machine whose runs share a job, and room for the runs."""
  dane = {"nodes": 1, "ranks": 1, "walltime": "00:10:00", "points_per_job": 4}
  with pytest.raises(ConfigError, match="points_per_job needs split_sweep"):
    sweepCase(tmp_path / "a", resources={"dane": dane})
  with pytest.raises(ConfigError, match="cannot share a job"):
    sweepCase(tmp_path / "b", split_sweep=True, resources={"tuolumne": dane})
  matrix = {"nodes": 1, "ranks": 2, "walltime": "00:10:00", "points_per_job": 4}
  with pytest.raises(ConfigError, match="4 runs of 2 ranks exceed 1 node"):
    sweepCase(tmp_path / "c", split_sweep=True, resources={"matrix": matrix})
  matrix["ranks"] = 1
  assert (
    sweepCase(tmp_path / "d", split_sweep=True, resources={"matrix": matrix}).resources["matrix"]["points_per_job"] == 4
  )


def test_points_per_job_with_segments(site, tmp_path, monkeypatch):
  """! @brief A packed point with segments runs as a chain of packed jobs; each reduction waits for the chain's end."""
  sharing(monkeypatch)
  resources = {
    "dane": {"nodes": 1, "ranks": 1, "walltime": "00:10:00", "points_per_job": 2, "point_segments": {"warm": 2}}
  }
  ticker, _, _ = splitTicker(site, tmp_path, monkeypatch, resources=resources, members={"test": 2})
  ticker.run()
  scripts = runScripts(ticker)
  assert len(scripts) == 5
  cold, warm0, warm1, *reduces = scripts
  assert "m000.cold.log" in cold and "m001.cold.log" in cold and "--dependency" not in cold
  assert "m000.warm.s0.log" in warm0 and "m001.warm.s0.log" in warm0 and "m001.warm.s1.log" in warm1
  first = int(jobId(warm1)[0])
  assert [sorted(int(i) for i in jobId(r)) for r in reduces] == [[first - 1, first + 1]] * 2


def test_arena_option_in_the_run_job(site, tmp_path, monkeypatch):
  """! @brief On a machine with arena_safety the runs get the arena size, which an explicit option overrides."""
  resources = {"dane": {"nodes": 1, "ranks": 1, "walltime": "00:10:00", "erf_options": "amrex.the_arena_init_size=7"}}
  ticker, case, _ = splitTicker(site, tmp_path, monkeypatch, resources=resources)
  (case.directory / "inputs").write_text("amr.n_cell = 4 4 250\n")
  ticker.machine = dataclasses.replace(ticker.machine, arena_safety=4.0)
  ticker.run()
  cold = runScripts(ticker)[0]
  assert cold.index(f"amrex.the_arena_init_size={2**30}") < cold.index("amrex.the_arena_init_size=7")


def test_arena_size_from_the_deck(tmp_path):
  """! @brief The arena size follows the cells and super-droplets of the case on a machine with arena_safety only."""
  case = sweepCase(tmp_path, peak_super_droplets=8.0e6)
  (case.directory / "inputs").write_text("amr.n_cell = 4 4 250\n")
  machine = dataclasses.replace(loadMachine("dane"), arena_safety=4.0)
  assert arenaOption(machine, case, 1) == f"amrex.the_arena_init_size={16 * 2**30}"
  assert arenaOption(machine, case, 4) == f"amrex.the_arena_init_size={4 * 2**30}"
  assert arenaOption(loadMachine("dane"), case, 1) is None
  (case.directory / "inputs").write_text(
    "amr.n_cell = 64 64 64\nsuper_droplets_moisture.initial_particles_per_cell = 64\n"
  )
  assert arenaOption(machine, case, 4) == f"amrex.the_arena_init_size={9 * 2**30}"
