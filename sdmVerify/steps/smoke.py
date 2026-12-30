"""! @file smoke.py
@brief Step smoke: a short run of every sweep point of a layer-3 case right after the build.
"""

from .common import memberSeed
from .run import job, judgeMembers, memberLines


def smokeLogs(ticker, step):
  """! @brief The screen output of the smoke run: smoke.log, and smoke.{point}.log for each sweep point.
  @param ticker Ticker
  @param step Step
  @return (joined log, list of point logs, empty without a sweep)
  """
  results = ticker.paths.caseResults(step.case)
  points = ticker.cases[step.case].extra.get("sweep") or {}
  return results / "smoke.log", [results / f"smoke.{p}.log" for p in points]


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
  """! @brief The smoke run passes when its log (every sweep point's log) is complete and clean.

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
