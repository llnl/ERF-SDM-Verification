"""! @file run.py
@brief Step run: the members of a layer-2 or layer-3 case.

Each job runs its members one after the other (scripts/runMember.sh), reduces each to an .npz
file of metrics and deletes its run directory (scripts/reduceMember.sh). A case with a sweep and
split_sweep true runs each point of a member as its own job, all at once, and a one-node job
that starts when they have all ended reduces the member; points_per_job (under the machine in
resources) runs one point of that many members side by side in one job, each on its own share of
the node, so that a one-GPU point does not hold a whole GPU node alone. A point longer than one job runs as a
chain of point_segments jobs, each with its own point_walltime, that write checkpoints every
checkpoint_interval steps (all three under the machine in resources). A case with segments
larger than 1 runs each member as a chain of jobs, and the last one reduces. A later segment
restarts from the newest checkpoint that the segment before finished writing; it starts when that
segment ends in any state, since a segment normally ends at its time limit. A step retried with
--keep-points keeps the points that ran cleanly and whose run directories are still there (a failed
reduction keeps the run directory), and keeps whole every member that ran cleanly and was reduced (its
metrics are written and its run directory is gone). The step is done when every
member ran clean and wrote its metrics; a crash or a NaN fails it (red), a missing log fails it grey.
"""

import math
import re
import shlex
from pathlib import Path

from ..cycleState import GREY
from ..logScan import scanLog
from ..reduction import inputValues
from ..schedulers import JobSpec
from .common import SEED_SPACING, command, memberSeed

## Bytes of mesh data per cell (the fields of ERF and of the super-droplet model, ghost cells included).
CELL_BYTES = 4096

## Bytes per super-droplet (its attributes and the buffers of redistribution and sorting).
SUPER_DROPLET_BYTES = 512


def arenaOption(machine, case, ranks):
  """! @brief amrex.the_arena_init_size of a run on a machine with arena_safety, from the deck of the case.

  The estimate is the cells of amr.n_cell times CELL_BYTES plus the super-droplets times
  SUPER_DROPLET_BYTES (the larger of the initial ones of the deck and peak_super_droplets of
  case.yaml), divided among the ranks, times the machine's safety factor, in whole GiB (at least 1).
  The arena grows past it when a run needs more; the size keeps AMReX from reserving three quarters
  of an APU's memory, which leaves MPI and the network short.
  @param machine Machine
  @param case Case
  @param ranks MPI ranks of the run
  @return ERF option, or None on a machine without arena_safety
  """
  if not machine.arena_safety:
    return None
  deck = Path(case.directory) / case.inputs
  cells = math.prod(inputValues(deck, "amr.n_cell"))
  initial = cells * initialParticlesPerCell(deck)
  peak = max(initial, float(case.extra.get("peak_super_droplets", 0)))
  total = cells * CELL_BYTES + peak * SUPER_DROPLET_BYTES
  gib = max(1, math.ceil(machine.arena_safety * total / ranks / 2**30))
  return f"amrex.the_arena_init_size={gib * 2**30}"


def initialParticlesPerCell(deck):
  """! @brief Super-droplets per cell at the start of a run: the sum over the initial distributions of a deck.

  A deck gives super_droplets_moisture.initial_particles_per_cell, or one per distribution
  (super_droplets_moisture.{n}.initial_particles_per_cell).
  @param deck input deck
  @return super-droplets per cell, 0 when the deck gives none
  """
  pattern = re.compile(r"super_droplets_moisture(\.\d+)?\.initial_particles_per_cell")
  total = 0.0
  for line in Path(deck).read_text().splitlines():
    words = line.split("#", 1)[0].split("=")
    if len(words) == 2 and pattern.fullmatch(words[0].strip()):
      total += float(words[1].split()[0])
  return total


def memberList(case, mode, start, count):
  """! @brief Member indices and seeds of a case.
  @param case Case
  @param mode test or baseline
  @param start first member index
  @param count number of members
  @return list of [index, seed]
  """
  return [[i, memberSeed(i, test=(mode == "test"))] for i in range(start, start + count)]


def memberLogs(case, results, tag):
  """! @brief The screen-output files of one member, before they are joined into {tag}.log.

  A chained member has one file per segment, a member of a case with a sweep one per point,
  any other member only {tag}.log.
  @param case Case
  @param results results directory of the case
  @param tag member tag
  @return list of Paths
  """
  if case.segments > 1:
    return [results / f"{tag}.s{k}.log" for k in range(case.segments)]
  sweep = case.extra.get("sweep") or {}
  if sweep:
    return [results / f"{tag}.{p}.log" for p in sweep]
  return [results / f"{tag}.log"]


def pointSegments(ticker, case, point):
  """! @brief Number of chained jobs of a sweep point of a split_sweep case on the machine (point_segments).
  @param ticker Ticker
  @param case Case
  @param point name of the sweep point
  @return segment count, 1 unless the machine's resources give more
  """
  if not case.extra.get("split_sweep", False):
    return 1
  return int(case.resources[ticker.machine.name].get("point_segments", {}).get(point, 1))


def pointLogs(ticker, case, results, tag, point):
  """! @brief The screen-output files of the segments of a sweep point, before they are joined into {tag}.{point}.log.
  @param ticker Ticker
  @param case Case
  @param results results directory of the case
  @param tag member tag
  @param point name of the sweep point
  @return list of Paths
  """
  segments = pointSegments(ticker, case, point)
  if segments == 1:
    return [results / f"{tag}.{point}.log"]
  return [results / f"{tag}.{point}.s{k}.log" for k in range(segments)]


def pointComplete(ticker, case, results, tag, point):
  """! @brief Whether a sweep point of a member ran cleanly and its run directory is still there.

  The logs of the point (its segment logs, for a point with segments) must hold no failure marker,
  and one of them must be complete.
  @param ticker Ticker
  @param case Case
  @param results results directory of the case
  @param tag member tag
  @param point name of the sweep point
  @return True for a point that need not run again
  """
  if not (ticker.paths.runs / case.name / tag / point).is_dir():
    return False
  summaries = [scanLog(path) for path in pointLogs(ticker, case, results, tag, point) if path.is_file()]
  return any(s.complete for s in summaries) and not any(s.failures for s in summaries)


def requiredLogs(case, results, tag):
  """! @brief Logs of a member that must be complete: the last segment of a chained member, every point of a
  sweep, otherwise {tag}.log.
  @param case Case
  @param results results directory of the case
  @param tag member tag
  @return list of Paths
  """
  logs = memberLogs(case, results, tag)
  return logs[-1:] if case.segments > 1 else logs


def memberReduced(ticker, case, results, tag):
  """! @brief Whether a member ran cleanly and was reduced: its logs pass as in judgeMembers, its metrics are
  written and its run directory, deleted after the reduction, is gone.
  @param ticker Ticker
  @param case Case
  @param results results directory of the case
  @param tag member tag
  @return True for a member whose runs need not and cannot be reduced again
  """
  if not (results / f"{tag}.npz").is_file() or (ticker.paths.runs / case.name / tag).exists():
    return False
  summary = scanLog(results / f"{tag}.log")
  return not summary.failures and all(scanLog(path).complete for path in requiredLogs(case, results, tag))


def memberLines(ticker, case, member, segment=0, smoke=False, points=None, reduce=True):
  """! @brief Job lines of one member, or of one segment or sweep point of a member.
  @param ticker Ticker
  @param case Case
  @param member [index, seed]
  @param segment segment number
  @param smoke True for the smoke run (case.smoke_steps steps of every sweep point, no reduction)
  @param points names of the sweep points to run, all when None
  @param reduce False to leave out the reduction (a sweep point of a split member)
  @return list of shell lines
  """
  machine, paths = ticker.machine, ticker.paths
  resources = case.resources[machine.name]
  nodes = int(resources["nodes"])
  ranks = int(resources.get("ranks", nodes * machine.ranks_per_node))
  if ranks >= SEED_SPACING:
    raise ValueError(f"{case.name}: {ranks} ranks reach the seed spacing {SEED_SPACING}")
  index, seed = member
  tag = "smoke" if smoke else f"m{index:03d}"
  results = paths.caseResults(case.name)
  run_dir = paths.runs / case.name / tag
  chained = case.segments > 1 and not smoke
  log = results / (f"{tag}.s{segment}.log" if chained else f"{tag}.log")
  arena = arenaOption(machine, case, ranks)
  options = [
    "erf.fix_random_seed=0",
    f"erf.random_seed={seed}",
    *([arena] if arena else []),
    *case.erf_options.split(),
    *str(resources.get("erf_options", "")).split(),
    *machine.erf_run_options.split(),
  ]
  if smoke:
    options.append(f"max_step={case.smoke_steps}")
  sweep = case.extra.get("sweep") or {}
  chosen = sweep if points is None else {p: sweep[p] for p in points}
  runs = []
  for point, point_options in chosen.items():
    point_options = str(point_options).split()
    if not smoke and pointSegments(ticker, case, point) > 1:
      point_log = results / f"{tag}.{point}.s{segment}.log"
      point_options.append(f"erf.check_int={int(resources.get('checkpoint_interval', 1000))}")
    else:
      point_log = results / f"{tag}.{point}.log"
    runs.append((run_dir / point, point_log, point_options))
  runs = runs or [(run_dir, log, [])]
  lines = []
  for point_dir, point_log, point_options in runs:
    run = command(
      "runMember.sh",
      machine.name,
      "EXE",
      case.directory,
      case.inputs,
      point_dir,
      point_log,
      nodes,
      ranks,
      segment,
      *options,
      *point_options,
    )
    lines.append(run.replace("EXE", paths.executable, 1) + " || true")
  if smoke and sweep:
    parts = " ".join(shlex.quote(str(path)) for _, path, _ in runs)
    return [*lines, f"cat {parts} > {shlex.quote(str(log))} || true"]
  if smoke or not reduce or segment < case.segments - 1:
    return lines
  return lines + reduceLines(ticker, case, index)


def reduceLines(ticker, case, index):
  """! @brief Job lines that join the screen output of a member and reduce it to its metrics.
  @param ticker Ticker
  @param case Case
  @param index member index
  @return list of shell lines
  """
  paths = ticker.paths
  tag = f"m{index:03d}"
  results = paths.caseResults(case.name)
  run_dir = paths.runs / case.name / tag
  lines = []
  for point in case.extra.get("sweep") or {}:
    if pointSegments(ticker, case, point) > 1:
      logs = pointLogs(ticker, case, results, tag, point)
      parts = " ".join(shlex.quote(str(part)) for part in logs)
      joined = shlex.quote(str(results / f"{tag}.{point}.log"))
      lines.append(f"if [[ -f {shlex.quote(str(logs[0]))} ]]; then cat {parts} > {joined} || true; fi")
  if case.segments > 1 or case.extra.get("sweep"):
    parts = " ".join(shlex.quote(str(part)) for part in memberLogs(case, results, tag))
    lines.append(f"cat {parts} > {shlex.quote(str(results / f'{tag}.log'))}")
  keep = 1 if case.extra.get("keep_output", False) else 0
  figures = [results / "figures"] if index == 0 and (Path(case.directory) / "plot.py").is_file() else []
  lines.append(
    command("reduceMember.sh", case.directory, run_dir, results / f"{tag}.log", results / f"{tag}.npz", keep, *figures)
    + " || true"
  )
  return lines


def job(ticker, case, lines, label, smoke=False, reduce_only=False, point=None):
  """! @brief A job of a case.
  @param ticker Ticker
  @param case Case
  @param lines job lines
  @param label label of the job in its name and output file
  @param smoke True for the smoke run
  @param reduce_only True for the one-node job that only reduces a member (reduce_walltime, default 1 h)
  @param point sweep point that the job runs, whose point_walltime replaces the walltime when given
  @return JobSpec
  """
  machine = ticker.machine
  resources = case.resources[machine.name]
  nodes = 1 if reduce_only else int(resources["nodes"])
  if reduce_only:
    walltime = resources.get("reduce_walltime", "01:00:00")
  elif smoke:
    walltime = resources.get("smoke_walltime", "00:30:00")
  else:
    walltime = resources.get("point_walltime", {}).get(point, resources["walltime"])
  results = ticker.paths.caseResults(case.name)
  return JobSpec(
    name=f"sdmv-{case.name}-{label}",
    nodes=nodes,
    ranks=nodes * machine.ranks_per_node,
    walltime=walltime,
    queue=machine.queueFor(nodes, walltime).name,
    workdir=ticker.paths.runs,
    output=ticker.paths.jobs / f"{case.name}.{label}.out",
    body=[f"mkdir -p {shlex.quote(str(results))}", *lines],
  )


def start(ticker, step):
  """! @brief Submit the jobs of the members that have not run yet, after deleting their old logs and metrics.

  A step retried with --keep-points (data resume) keeps the sweep points of a split_sweep case that
  ran cleanly, and keeps whole every member that was reduced: its metrics are written and its run
  directory, deleted after the reduction, is gone. When every member is kept, the step is judged at once.
  @param ticker Ticker
  @param step Step
  """
  case = ticker.cases[step.case]
  members = step.data.setdefault("members", [])
  if not members:
    count = case.members.get("baseline" if ticker.mode == "baseline" else "test", 1)
    members.extend(memberList(case, ticker.mode, 0, int(count)))
  submitted = set(step.data.get("submitted_members", []))
  todo = [m for m in members if m[0] not in submitted]
  results = ticker.paths.caseResults(case.name)
  sweep = list(case.extra.get("sweep") or {})
  split = bool(sweep) and case.extra.get("split_sweep", False)
  resume = step.data.pop("resume", False)
  if resume:
    reduced = [m[0] for m in todo if memberReduced(ticker, case, results, f"m{m[0]:03d}")]
    step.data.setdefault("submitted_members", []).extend(reduced)
    todo = [m for m in todo if m[0] not in reduced]
    if not todo:
      finish(ticker, step, [])
      return
  kept = set()
  for index, _ in todo:
    tag = f"m{index:03d}"
    stale = [results / f"{tag}.log", results / f"{tag}.npz"]
    if split:
      for point in sweep:
        if resume and pointComplete(ticker, case, results, tag, point):
          kept.add((index, point))
        else:
          stale += [results / f"{tag}.{point}.log", *pointLogs(ticker, case, results, tag, point)]
    else:
      stale += memberLogs(case, results, tag)
    for path in stale:
      path.unlink(missing_ok=True)
  jobs = []
  if split:
    per_job = int(case.resources[ticker.machine.name].get("points_per_job", 1))
    waits = {member[0]: [] for member in todo}
    for point in sweep:
      members = [m for m in todo if (m[0], point) not in kept]
      segments = pointSegments(ticker, case, point)
      for first in range(0, len(members), per_job):
        chunk = members[first : first + per_job]
        tags = "-".join(f"m{m[0]:03d}" for m in chunk)
        for segment in range(segments):
          lines = [line for m in chunk for line in memberLines(ticker, case, m, segment, points=[point], reduce=False)]
          if len(chunk) > 1:
            concurrent = f"export ERF_SDM_VERIF_CONCURRENT_RUNS={len(chunk)}"
            lines = [concurrent] + [f"{{ {line}; }} &" for line in lines] + ["wait"]
          label = f"{tags}.{point}" + (f".s{segment}" if segments > 1 else "")
          spec = job(ticker, case, lines, label, point=point)
          spec.wait_on = [len(jobs) - 1] if segment > 0 else None
          jobs.append(spec)
        for member in chunk:
          waits[member[0]].append(len(jobs) - 1)
    for member in todo:
      spec = job(ticker, case, reduceLines(ticker, case, member[0]), f"m{member[0]:03d}.reduce", reduce_only=True)
      spec.wait_on = waits[member[0]] or None
      jobs.append(spec)
    if jobs:
      jobs[0].covers = [member[0] for member in todo]
  elif case.segments > 1:
    for member in todo:
      for segment in range(case.segments):
        spec = job(ticker, case, memberLines(ticker, case, member, segment), f"m{member[0]:03d}.s{segment}")
        spec.wait_on = [len(jobs) - 1] if segment > 0 else None
        spec.covers = [member[0]] if segment == 0 else []
        jobs.append(spec)
  else:
    per_job = int(case.extra.get("members_per_job", len(todo) or 1))
    for first in range(0, len(todo), per_job):
      chunk = todo[first : first + per_job]
      lines = [line for m in chunk for line in memberLines(ticker, case, m)]
      spec = job(ticker, case, lines, f"m{chunk[0][0]:03d}")
      spec.covers = [m[0] for m in chunk]
      jobs.append(spec)
  ticker.submitJobs(step, jobs)


def judgeMembers(step, results, tags, need_metrics, required=None):
  """! @brief Judge members from their logs and metric files.

  Failure markers are looked for in {tag}.log, which holds all the screen output of a member.
  A member is complete when each of its required logs is: the last segment of a chained member,
  every point of a sweep, otherwise {tag}.log itself.
  @param step Step
  @param results results directory of the case
  @param tags member tags
  @param need_metrics True when every member must have written its metrics
  @param required function from tag to the list of logs that must be complete, or None
  """
  problems, missing = [], []
  for tag in tags:
    summary = scanLog(results / f"{tag}.log")
    if required is not None and summary.path.is_file():
      summary.complete = all(scanLog(path).complete for path in required(tag))
    if not summary.path.is_file():
      missing.append(tag)
    elif not summary.clean:
      problems.append(f"{tag}: {summary.failures[0] if summary.failures else 'incomplete'}")
    elif need_metrics and not (results / f"{tag}.npz").is_file():
      problems.append(f"{tag}: no metrics written")
  if missing:
    step.setState("failed", GREY, f"no log for {', '.join(missing[:5])}")
  elif problems:
    step.setState("failed", "red", "; ".join(problems[:3]))
  else:
    step.setState("done", "green", f"{len(tags)} member(s) clean")


def finish(ticker, step, failed_jobs):
  """! @brief Judge the members of the step.
  @param ticker Ticker
  @param step Step
  @param failed_jobs ids of jobs that did not complete
  """
  case = ticker.cases[step.case]
  results = ticker.paths.caseResults(step.case)
  tags = [f"m{i:03d}" for i, _ in step.data.get("members", [])]
  judgeMembers(step, results, tags, need_metrics=True, required=lambda tag: requiredLogs(case, results, tag))
