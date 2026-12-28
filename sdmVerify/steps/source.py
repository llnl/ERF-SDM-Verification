"""! @file source.py
@brief Step source: clone ERF at the cycle's commit, in the tick.
"""

from .. import erfSource


def start(ticker, step):
  """! @brief Clone the commit with its submodules and record the submodule commits.
  @param ticker Ticker
  @param step Step
  """
  source = erfSource.cloneCommit(ticker.site.erf_repository, ticker.sha, ticker.site.scratch)
  erfSource.recordSubmodules(ticker.cycle_dir, ticker.machine.name, source)
  step.setState("done", "green", f"ERF {ticker.sha[:12]}")
