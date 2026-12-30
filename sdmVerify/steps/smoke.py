"""! @file smoke.py
@brief Step smoke: a short run of every sweep point of a layer-3 case right after the build.

The smoke run also checks the resources of the full run. Its time per step (the inclusive time of
the time loop over the steps it ran), times the steps of the full run and a growth factor for the
cost of clouds and rain that the first steps do not have, must fit into the walltime times the
segments of the point. Otherwise the step fails, before the run step submits jobs that would end
at their walltime.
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
  @return step count, or None when neither max_step nor stop_time with erf.fixed_dt is set
  """
  values = {}
  for key in LENGTH_KEYS:
    with contextlib.suppress(KeyError):
      values[key] = inputValues(deck, key)[0]
  for option in options:
    key, _, value = option.partition("=")
    if key in LENGTH_KEYS and value:
      values[key] = float(value)
  steps = [values["max_step"]] if "max_step" in values else []
  if "stop_time" in values and "erf.fixed_dt" in values:
    steps.append(math.ceil(values["stop_time"] / values["erf.fixed_dt"] - 1.0e-9))
  return int(min(steps)) if steps else None


def projection(ticker, case, point, log):
  """! @brief Projected hours of the full run of a point and the hours its jobs allow.
  @param ticker Ticker
  @param case Case
  @param point sweep point, or None for a case without a sweep
  @param log smoke log of the point
  @return (projected hours, allowed hours), or None when the log or the deck gives no length or time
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
  hours = growth * summary.evolve_seconds / summary.last_step * steps / 3600.0
  if point is None:
    walltime, segments = resources["walltime"], case.segments
  else:
    walltime = resources.get("point_walltime", {}).get(point, resources["walltime"])
    segments = pointSegments(ticker, case, point)
  return hours, segments * walltimeMinutes(walltime) / 60.0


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
  names = list(case.extra.get("sweep") or {}) or [None]
  logs = points or [joined]
  fits, short = [], []
  for name, log in zip(names, logs, strict=True):
    hours = projection(ticker, case, name, log)
    if hours is None:
      continue
    text = f"{name or case.name} {hours[0]:.1f} h of {hours[1]:.1f} h"
    (fits if hours[0] <= hours[1] else short).append(text)
  if short:
    step.setState(
      "failed", "red", "projected time exceeds walltime x segments: " + "; ".join(short) + " (raise them in case.yaml)"
    )
  elif fits:
    step.setState("done", "green", "clean; projected " + "; ".join(fits))
