"""! @file accept.py
@brief Step accept: the acceptance tests of a case, in the tick.

An orange case is rerun once with more test members (members.rerun in case.yaml, by default
twice the test members); orange again is red (acceptance.evaluateCase, replicated).
"""

import json
from pathlib import Path

import numpy as np

from .. import acceptance
from ..baselines import currentEpoch
from ..cycleState import GREY, writeAtomic
from ..reduction import loadMetrics
from .run import memberList

## Reruns of an orange case before it is judged red.
MAX_RERUNS = 1


def loadReference(case):
  """! @brief Reference curves of a case stored in .npz files of its directory.
  @param case Case
  @return dictionary from metric name to array
  """
  references = {}
  for metric in case.metrics:
    if isinstance(metric.reference, str) and metric.reference.endswith(".npz"):
      with np.load(Path(case.directory) / metric.reference, allow_pickle=False) as data:
        references[metric.name] = data[metric.name]
  return references


def start(ticker, step):
  """! @brief Evaluate the case, or schedule its rerun after an orange result.
  @param ticker Ticker
  @param step Step
  """
  case = ticker.cases[step.case]
  results_dir = ticker.paths.caseResults(case.name)
  run = ticker.state.steps[f"run/{case.name}"]
  tags = [f"m{i:03d}" for i, _ in run.data.get("members", [])]
  members = [loadMetrics(results_dir / f"{t}.npz") for t in tags]
  baseline = currentEpoch(ticker.machine.name, case.name)[1] if ticker.mode == "test" else None
  colour, results = acceptance.evaluateCase(case, members, baseline, loadReference(case), replicated=step.attempts > 0)
  writeAtomic(results_dir / "accept.json", json.dumps(results, indent=1) + "\n")
  if colour == "orange" and step.attempts < MAX_RERUNS:
    extra = int(case.members.get("rerun", 2 * case.members.get("test", 1)))
    run.data["members"].extend(memberList(case, ticker.mode, len(tags), extra))
    run.setState("pending", GREY, f"rerun with {extra} more members after an orange result")
    step.attempts += 1
    step.setState("pending", GREY, "waiting for the rerun")
    return
  counts = {c: sum(1 for r in results.values() if r["status"] == c) for c in ("green", "orange", "red", GREY)}
  step.setState("done", colour, ", ".join(f"{n} {c}" for c, n in counts.items() if n))
