"""! @file smoke.py
@brief Step smoke: a short run of a layer-3 case right after the build.
"""

from .common import memberSeed
from .run import job, judgeMembers, memberLines


def start(ticker, step):
  """! @brief Submit the smoke run.
  @param ticker Ticker
  @param step Step
  """
  case = ticker.cases[step.case]
  lines = memberLines(ticker, case, [0, memberSeed(0)], smoke=True)
  ticker.submitJobs(step, [job(ticker, case, lines, "smoke", smoke=True)])


def finish(ticker, step, failed_jobs):
  """! @brief The smoke run passes when its log (every sweep point's log) is complete and clean.
  @param ticker Ticker
  @param step Step
  @param failed_jobs ids of jobs that did not complete
  """
  results = ticker.paths.caseResults(step.case)
  points = ticker.cases[step.case].extra.get("sweep") or {}
  required = (lambda tag: [results / f"{tag}.{p}.log" for p in points]) if points else None
  judgeMembers(step, results, ["smoke"], need_metrics=False, required=required)
