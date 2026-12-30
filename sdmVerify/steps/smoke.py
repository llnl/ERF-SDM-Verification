"""! @file smoke.py
@brief Step smoke: a short run of every sweep point of a layer-3 case right after the build.

The smoke run also checks the resources of the full run. Its time per step (the inclusive time of
the time loop over the steps it ran), times the steps of the full run and a growth factor for the
cost of clouds and rain that the first steps do not have, must fit into what the jobs of the run
allow: walltime times segments, less the steps that each restart repeats since its last checkpoint.
Without split_sweep, one job runs every point of members_per_job members (all members of the mode
by default) in turn. Otherwise the step fails, before the run step submits jobs that would end at
their walltime. The time per step includes the final plotfile and the start-up of the time loop,
spread over the few smoke steps, so the projection errs high.
"""

import contextlib
import math
from pathlib import Path

from ..config import walltimeMinutes
from ..logScan import scanLog
from ..reduction import inputValues
from .common import memberSeed
from .run import job, judgeMembers, memberLines, pointSegments

## Factor on the smoke cost per step for the growth of the cost as clouds and rain form (case key smoke_growth).
SMOKE_GROWTH = 2.0
## Deck keys that set the length of a run.
LENGTH_KEYS = ("max_step", "stop_time", "erf.fixed_dt")


def smokeLogs(ticker, step):
  """! @brief The screen output of the smoke run: smoke.log, and smoke.{point}.log for each sweep point.
  @param ticker Ticker
  @param step Step
  @return (joined log, list of point logs, empty without a sweep)
  """
  results = ticker.paths.caseResults(step.case)
  points = ticker.cases[step.case].extra.get("sweep") or {}
  return results / "smoke.log", [results / f"smoke.{p}.log" for p in points]


def runSteps(deck, options):
  """! @brief Steps of a full run: max_step, or stop_time over erf.fixed_dt when that is fewer.
  @param deck input deck
  @param options command-line options key=value, which take precedence over the deck
  @return step count, or None when neither max_step nor stop_time with erf.fixed_dt is set (a
          negative max_step or stop_time means no limit in ERF)
  """
  values = {}
  for key in LENGTH_KEYS:
    with contextlib.suppress(KeyError):
      values[key] = inputValues(deck, key)[0]
  for option in options:
    key, _, value = option.partition("=")
    if key in LENGTH_KEYS and value:
      values[key] = float(value)
  steps = [values["max_step"]] if values.get("max_step", -1) >= 0 else []
  if values.get("stop_time", -1) >= 0 and values.get("erf.fixed_dt", 0) > 0:
    steps.append(math.ceil(values["stop_time"] / values["erf.fixed_dt"] - 1.0e-9))
  return int(min(steps)) if steps else None


def pointCost(ticker, case, point, log):
  """! @brief Projected cost of the full run of a point: hours per step and steps.
  @param ticker Ticker
  @param case Case
  @param point sweep point, or None for a case without a sweep
  @param log smoke log of the point
  @return (hours per step, times the growth factor; steps of the full run), or None when the log or the
          deck gives no time or length
  """
  summary = scanLog(log)
  resources = case.resources[ticker.machine.name]
  sweep = case.extra.get("sweep") or {}
  options = [
    *case.erf_options.split(),
    *str(resources.get("erf_options", "")).split(),
    *str(sweep.get(point, "")).split(),
  ]
  steps = runSteps(Path(case.directory) / case.inputs, options)
  if not steps or summary.last_step <= 0 or summary.evolve_seconds <= 0:
    return None
  growth = float(case.extra.get("smoke_growth", SMOKE_GROWTH))
  return growth * summary.evolve_seconds / summary.last_step / 3600.0, steps


def allowedHours(walltime, segments, checkpoint_interval, hours_per_step):
  """! @brief Hours of run that a chain of jobs allows: walltime x segments, less the steps that each restart
  repeats since the last checkpoint.
  @param walltime walltime of one job
  @param segments jobs in the chain
  @param checkpoint_interval steps between checkpoints of a chain
  @param hours_per_step projected hours per step
  @return hours, 0 when a job cannot reach its first checkpoint
  """
  hours = walltimeMinutes(walltime) / 60.0
  if segments == 1:
    return hours
  repeat = checkpoint_interval * hours_per_step
  return 0.0 if repeat >= hours else segments * hours - (segments - 1) * repeat


def start(ticker, step):
  """! @brief Submit the smoke run, after deleting the screen output of an earlier attempt.
  @param ticker Ticker
  @param step Step
  """
  joined, points = smokeLogs(ticker, step)
  for path in [joined, *points]:
    path.unlink(missing_ok=True)
  case = ticker.cases[step.case]
  lines = memberLines(ticker, case, [0, memberSeed(0)], smoke=True)
  ticker.submitJobs(step, [job(ticker, case, lines, "smoke", smoke=True)])


def finish(ticker, step, failed_jobs):
  """! @brief The smoke run passes when its log (every sweep point's log) is complete and clean, and the
  projected time of every point fits into its jobs.

  The point logs are joined here as well, so that a job that ended before it joined them is judged
  on the points that ran.
  @param ticker Ticker
  @param step Step
  @param failed_jobs ids of jobs that did not complete
  """
  joined, points = smokeLogs(ticker, step)
  written = [path for path in points if path.is_file()]
  if written:
    joined.write_text("".join(path.read_text(errors="replace") for path in written))
  required = (lambda tag: points) if points else None
  judgeMembers(step, joined.parent, ["smoke"], need_metrics=False, required=required)
  if step.status != "green":
    return
  case = ticker.cases[step.case]
  resources = case.resources[ticker.machine.name]
  names = list(case.extra.get("sweep") or {}) or [None]
  costs = {name: pointCost(ticker, case, name, log) for name, log in zip(names, points or [joined], strict=True)}
  unknown = [name or case.name for name, cost in costs.items() if cost is None]
  known = {name: cost for name, cost in costs.items() if cost is not None}
  checkpoint = int(resources.get("checkpoint_interval", 1000))
  if case.extra.get("split_sweep", False):
    groups = []
    for name, (per_step, steps) in known.items():
      walltime = resources.get("point_walltime", {}).get(name, resources["walltime"])
      allowed = allowedHours(walltime, pointSegments(ticker, case, name), checkpoint, per_step)
      groups.append((name, per_step * steps, allowed))
  elif known and not unknown:
    per_job = 1 if case.segments > 1 else int(case.extra.get("members_per_job", case.members.get(ticker.mode, 1)))
    hours = per_job * sum(per_step * steps for per_step, steps in known.values())
    worst = max(per_step for per_step, _ in known.values())
    label = f"{case.name} ({per_job} member(s) x {len(known)} run(s) per job)"
    groups = [(label, hours, allowedHours(resources["walltime"], case.segments, checkpoint, worst))]
  else:
    groups = []
  texts = {True: [], False: []}
  for name, hours, allowed in groups:
    texts[hours <= allowed].append(f"{name or case.name} {hours:.1f} h of {allowed:.1f} h")
  note = f"; no projection for {', '.join(unknown)}" if unknown else ""
  if texts[False]:
    message = "projected time exceeds what the jobs allow: " + "; ".join(texts[False])
    step.setState("failed", "red", message + " (raise walltime or segments in case.yaml)" + note)
  else:
    step.setState("done", "green", "clean; projected " + ("; ".join(texts[True]) or "nothing") + note)
