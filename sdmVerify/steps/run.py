"""! @file run.py
@brief Step run: the members of a layer-2 or layer-3 case.

Each job runs its members one after the other (scripts/runMember.sh), reduces each to an .npz
file of metrics and deletes its run directory (scripts/reduceMember.sh). A case with a sweep and
split_sweep true runs each point of a member as its own job, all at once, and a one-node job
that starts when they have all ended reduces the member. A case with segments
larger than 1 runs each member as a chain of jobs; each later segment restarts from the newest
checkpoint, and the last one reduces. Each segment starts when the one before ends in any state,
since a segment normally ends at its time limit. The step is done when every member ran clean and wrote
its metrics; a crash or a NaN fails it (red), a missing log fails it grey.
"""

import shlex
from pathlib import Path

from ..cycleState import GREY
from ..logScan import scanLog
from ..schedulers import JobSpec
from .common import SEED_SPACING, command, memberSeed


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


def memberLines(ticker, case, member, segment=0, smoke=False, points=None, reduce=True):
  """! @brief Job lines of one member, or of one segment or sweep point of a member.
  @param ticker Ticker
  @param case Case
  @param member [index, seed]
  @param segment segment number
  @param smoke True for the smoke run (case.smoke_steps steps, no reduction)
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
  options = [
    "erf.fix_random_seed=0",
    f"erf.random_seed={seed}",
    *case.erf_options.split(),
    *str(resources.get("erf_options", "")).split(),
    *machine.erf_run_options.split(),
  ]
  if smoke:
    options.append(f"max_step={case.smoke_steps}")
  sweep = {} if smoke else case.extra.get("sweep") or {}
  chosen = sweep if points is None else {p: sweep[p] for p in points}
  runs = [(run_dir / p, results / f"{tag}.{p}.log", str(o).split()) for p, o in chosen.items()] or [(run_dir, log, [])]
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


def job(ticker, case, lines, label, smoke=False, reduce_only=False):
  """! @brief A job of a case.
  @param ticker Ticker
  @param case Case
  @param lines job lines
  @param label label of the job in its name and output file
  @param smoke True for the smoke run
  @param reduce_only True for the one-node job that only reduces a member (reduce_walltime, default 1 h)
  @return JobSpec
  """
  machine = ticker.machine
  resources = case.resources[machine.name]
  nodes = 1 if reduce_only else int(resources["nodes"])
  if reduce_only:
    walltime = resources.get("reduce_walltime", "01:00:00")
  else:
    walltime = resources.get("smoke_walltime", "00:30:00") if smoke else resources["walltime"]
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
  for index, _ in todo:
    tag = f"m{index:03d}"
    for stale in [results / f"{tag}.log", results / f"{tag}.npz", *memberLogs(case, results, tag)]:
      stale.unlink(missing_ok=True)
  jobs = []
  sweep = list(case.extra.get("sweep") or {})
  if sweep and case.extra.get("split_sweep", False):
    for member in todo:
      for k, point in enumerate(sweep):
        lines = memberLines(ticker, case, member, points=[point], reduce=False)
        spec = job(ticker, case, lines, f"m{member[0]:03d}.{point}")
        spec.covers = [member[0]] if k == 0 else []
        jobs.append(spec)
      spec = job(ticker, case, reduceLines(ticker, case, member[0]), f"m{member[0]:03d}.reduce", reduce_only=True)
      spec.wait_for = len(sweep)
      jobs.append(spec)
  elif case.segments > 1:
    for member in todo:
      for segment in range(case.segments):
        spec = job(ticker, case, memberLines(ticker, case, member, segment), f"m{member[0]:03d}.s{segment}")
        spec.wait_for = 1 if segment > 0 else 0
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

  def required(tag):
    """! @brief Logs that must be complete: the last segment, or every point of a sweep."""
    logs = memberLogs(case, results, tag)
    return logs[-1:] if case.segments > 1 else logs

  judgeMembers(step, results, tags, need_metrics=True, required=required)
