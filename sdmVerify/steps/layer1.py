"""! @file layer1.py
@brief Step layer1: the SDM tests of the ERF test suite against the machine's gold files.

A passed test is green. A failed test whose ERF log is clean differs from its gold file:
orange. A failed test whose ERF log is incomplete or has a NaN or abort marker is red. A red
regression test (an ERF run) fails the step, which stops layers 2 and 3 on the machine; a red
unit test (a GoogleTest name, Suite.Test) makes the step red but lets layers 2 and 3 run.
The job exports the ctest_environment of the case first ({results} and {case} stand for the
results and case directories), so that unit tests that write curves for the docs pages run too,
and removes the files of the variables in the results directory, so that no curve of an earlier
run is left.
"""

import shlex
import xml.etree.ElementTree as ElementTree

from ..cycleState import GREY, worstStatus
from ..logScan import scanLog
from ..schedulers import JobSpec
from .build import goldDirectory
from .common import command


def start(ticker, step):
  """! @brief Submit the CTest job; without gold files the step is grey.
  @param ticker Ticker
  @param step Step
  """
  machine, paths, case = ticker.machine, ticker.paths, ticker.cases[step.case]
  if goldDirectory(machine, ticker.site) is None:
    step.setState("done", GREY, "no gold files (ERF_SDM_VERIF_GOLD_FILES not set)")
    return
  resources = case.resources[machine.name]
  nodes, walltime = int(resources["nodes"]), resources["walltime"]
  out_dir = paths.caseResults(case.name)
  regex = case.extra.get("ctest_regex", "SDM")
  timeout = case.extra.get("ctest_timeout", 1800)
  places = {"results": str(out_dir), "case": str(case.directory)}
  environment = case.extra.get("ctest_environment") or {}
  exports = [f"export {name}={shlex.quote(value.format(**places))}" for name, value in environment.items()]
  outputs = [shlex.quote(v.format(**places)) for v in environment.values() if v.startswith("{results}")]
  exports += [f"rm -f {' '.join(outputs)}"] if outputs else []
  job = JobSpec(
    name=f"sdmv-layer1-{ticker.cycle_id}",
    nodes=nodes,
    ranks=nodes * machine.ranks_per_node,
    walltime=walltime,
    queue=machine.queueFor(nodes, walltime).name,
    workdir=paths.build,
    output=paths.jobs / "layer1.out",
    body=[*exports, command("runCtests.sh", paths.build, regex, timeout, out_dir)],
  )
  ticker.submitJobs(step, [job])


def judgeTest(node, build_dir):
  """! @brief Colour of one test of the JUnit file.
  @param node testcase element
  @param build_dir ERF build directory
  @return colour
  """
  name = node.get("name")
  status = node.get("status", "run")
  if status == "notrun" or node.find("skipped") is not None:
    return GREY
  if node.find("failure") is None and status != "fail":
    return "green"
  logs = list(build_dir.glob(f"Tests/**/{name}.log"))
  return "orange" if logs and scanLog(logs[0]).clean else "red"


def finish(ticker, step, failed_jobs):
  """! @brief Judge the tests from the CTest JUnit file and the ERF logs.
  @param ticker Ticker
  @param step Step
  @param failed_jobs ids of jobs that did not complete
  """
  junit = ticker.paths.caseResults(step.case) / "ctest.xml"
  if not junit.is_file():
    step.setState("failed", GREY, "no CTest results")
    return
  tests = {n.get("name"): judgeTest(n, ticker.paths.build) for n in ElementTree.parse(junit).getroot().iter("testcase")}
  step.data["tests"] = tests
  crashed = sorted(n for n, s in tests.items() if s == "red" and "." not in n)
  units = sorted(n for n, s in tests.items() if s == "red" and "." in n)
  if not tests:
    step.setState("failed", GREY, "no test matched")
  elif crashed:
    step.setState("failed", "red", f"{len(crashed)} test(s) crashed: {', '.join(crashed[:5])}")
  elif units:
    step.setState("done", "red", f"{len(units)} unit test(s) failed: {', '.join(units[:5])}")
  else:
    counts = {c: sum(1 for s in tests.values() if s == c) for c in ("green", "orange", GREY)}
    step.setState("done", worstStatus(tests.values()), ", ".join(f"{n} {c}" for c, n in counts.items() if n))
