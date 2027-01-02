"""! @file report.py
@brief Results of a cycle: status.json and the results pages (MyST Markdown for Sphinx).

status.json holds what the summary page shows: the cycle, the ERF commit, whether the cycle is
running, and the colour and a one-line message of every step on every machine. It holds no
paths and no screen output, so that it can be published. The pages are a summary table (cases
by machines), which the front page of the docs includes, and one page per case with its metric
table and figures. With logs=True the pages link the screen output of every member (for a copy
that stays on the machines).
"""

import json
import re
import time
from pathlib import Path

import yaml

from . import plots
from .baselines import currentEpoch
from .caseFigures import metricFigure
from .config import loadCases
from .cycleState import MachineState, writeAtomic
from .reduction import loadMetrics
from .steps.accept import loadReference

## Words shown with each colour, so that the status does not rely on colour alone.
STATUS_WORDS = {"green": "pass", "orange": "inconclusive", "red": "fail", "grey": "not run"}

## Colours of the baseline ensemble and the test members in the figures of the case pages.
RUN_COLOURS = {"baseline": plots.BASELINE_COLOUR, "test": plots.TEST_COLOUR}

## An absolute or home path of two or more components, without spaces, that starts a word of a message.
PATH_PATTERN = re.compile(r"(?<![\w.~:/-])~?(?:/+[^\s/:;,'\"()]+){2,}")


def publishable(message):
  """! @brief A step message on one line, with every absolute or home path cut to its last component.

  Relative names (test names, source files) and URLs are kept.
  @param message step message
  @return text
  """
  return PATH_PATTERN.sub(lambda match: match.group(0).rsplit("/", 1)[-1], " ".join(message.split()))


def collectStatus(results_dir, cycle_id):
  """! @brief The publishable status of a cycle.
  @param results_dir results directory of the site
  @param cycle_id cycle id
  @return dictionary
  """
  cycle_dir = Path(results_dir) / "cycles" / cycle_id
  manifest = yaml.safe_load((cycle_dir / "manifest.yaml").read_text())
  machines = {}
  running = False
  for machine in manifest["machines"]:
    state = MachineState(cycle_dir, machine)
    running = running or not state.finished() or not state.steps
    machines[machine] = {
      s.step_id: {"state": s.state, "status": s.status, "message": publishable(s.message), "updated": s.updated}
      for s in state.steps.values()
    }
  return {
    "cycle": cycle_id,
    "mode": manifest.get("mode", "test"),
    "erf_sha": manifest["erf"]["sha"],
    "erf_ref": manifest["erf"]["ref"],
    "created": manifest["created"],
    "written": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    "running": running,
    "machines": machines,
  }


def writeStatus(path, status):
  """! @brief Write status.json.
  @param path output file
  @param status dictionary from collectStatus
  """
  writeAtomic(path, json.dumps(status, indent=1) + "\n")


def cell(status, machine, step_id):
  """! @brief Text of one cell of the summary table.
  @param status dictionary from collectStatus
  @param machine machine name
  @param step_id step id
  @return cell text
  """
  step = status["machines"].get(machine, {}).get(step_id)
  if step is None:
    return "-"
  if step["state"] in ("pending", "submitted"):
    return step["state"]
  colour = step["status"]
  return f'<span class="sdmv-{colour}">{STATUS_WORDS[colour]}</span>'


def caseCell(status, machine, case_name):
  """! @brief Text of the summary cell of a case: its acceptance, the failure of its run, or a missing baseline.
  @param status dictionary from collectStatus
  @param machine machine name
  @param case_name case name
  @return cell text
  """
  steps = status["machines"].get(machine, {})
  accept = steps.get(f"accept/{case_name}")
  run = steps.get(f"run/{case_name}")
  if accept is not None and run is not None and run["state"] == "failed":
    return f'<span class="sdmv-{run["status"]}">run failed</span>'
  judged_grey = accept is not None and accept["state"] == "done" and accept["status"] == "grey"
  if judged_grey and currentEpoch(machine, case_name)[1] is None:
    return '<span class="sdmv-grey">no baseline</span>'
  return cell(status, machine, f"accept/{case_name}")


def summaryPage(status, cases):
  """! @brief The summary of a cycle, included by the front page of the docs (docs/index.md).

  One row per step kind and case, one column per machine. Links and the toctree of the case pages
  are relative to the docs directory, since the front page includes this text.
  @param status dictionary from collectStatus
  @param cases Cases
  @return Markdown text
  """
  machines = sorted(status["machines"])
  lines = [
    "## Latest cycle",
    "",
    f"- Cycle: `{status['cycle']}` ({status['mode']})",
    f"- ERF commit: `{status['erf_sha'][:12]}` ({status['erf_ref']})",
    f"- Started: {status['created']}; this page written: {status['written']}",
    "",
    "| Step | " + " | ".join(machines) + " |",
    "|---|" + "---|" * len(machines),
  ]
  rows = [("build", "Build"), ("layer1", "SDM regression tests")]
  for case in cases:
    if case.layer == 3:
      rows.append((f"smoke/{case.name}", f"Smoke run: {case.name}"))
  for step_id, title in rows:
    lines.append(f"| {title} | " + " | ".join(cell(status, m, step_id) for m in machines) + " |")
  for case in cases:
    if case.layer in (2, 3):
      title = f"[{case.name}](results/{case.name}.md) (layer {case.layer})"
      lines.append(f"| {title} | " + " | ".join(caseCell(status, m, case.name) for m in machines) + " |")
  notes = [
    f"- {machine}, `{step_id}`: {step['message']}"
    for machine in machines
    for step_id, step in sorted(status["machines"][machine].items())
    if step["state"] == "failed" or (step["state"] == "done" and step["status"] in ("red", "orange"))
  ]
  if notes:
    lines += ["", "Steps that did not pass:", "", *notes]
  pages = [f"results/{case.name}" for case in cases if case.layer in (2, 3)]
  lines += ["", "```{toctree}", ":hidden:", ":caption: Results", "", "Latest cycle <self>", *pages, "```"]
  return "\n".join(lines) + "\n"


def casePage(case, status, results_dir, out_dir, logs=False):
  """! @brief The page of one case, with its figures.
  @param case Case
  @param status dictionary from collectStatus
  @param results_dir results directory of the site
  @param out_dir directory of the pages; figures go to out_dir/figures
  @param logs True to link the screen output of the members
  @return Markdown text
  """
  figures = Path(out_dir) / "figures"
  figures.mkdir(parents=True, exist_ok=True)
  references = loadReference(case)
  lines = [f"# {case.name}", "", case.description, ""]
  if case.processes:
    lines += [f"Processes: {', '.join(case.processes)}.", ""]
  for machine in sorted(status["machines"]):
    step = status["machines"][machine].get(f"accept/{case.name}")
    if step is None:
      continue
    run = status["machines"][machine].get(f"run/{case.name}")
    message = run["message"] if run is not None and run["state"] == "failed" else step["message"]
    result = f"Result: {caseCell(status, machine, case.name)}. {message}".rstrip()
    lines += [f"## {machine}", "", result, ""]
    case_dir = Path(results_dir) / "cycles" / status["cycle"] / machine / case.name
    accept_file = case_dir / "accept.json"
    results = json.loads(accept_file.read_text()) if accept_file.is_file() else {}
    test = [loadMetrics(p) for p in sorted(case_dir.glob("m[0-9][0-9][0-9].npz"))]
    _, baseline = currentEpoch(machine, case.name)
    if results:
      lines += ["| Metric | Test | Result | Value |", "|---|---|---|---|"]
      for metric in case.metrics:
        r = results.get(metric.name, {})
        value = ", ".join(f"{k} {v:.3g}" for k, v in r.items() if isinstance(v, float))
        lines.append(f"| {metric.name} | {metric.test} | {STATUS_WORDS.get(r.get('status', 'grey'))} | {value} |")
      lines.append("")
    runs = {"baseline": baseline, "test": test} if baseline else {"test": test}
    for metric in case.metrics if test else []:
      name, _ = metricFigure(
        case, metric, runs, references, figures, RUN_COLOURS, f"{case.name}_{machine}_{metric.name}.svg"
      )
      lines += [f"![{metric.name} on {machine}](figures/{name})", ""]
    if logs:
      for log in sorted(case_dir.glob("m[0-9][0-9][0-9].log")):
        lines.append(f"- [{log.stem} screen output]({log})")
      lines.append("")
  return "\n".join(lines) + "\n"


def writeReport(results_dir, cycle_id, out_dir, logs=False):
  """! @brief Write status.json, the summary page and the case pages of a cycle.
  @param results_dir results directory of the site
  @param cycle_id cycle id
  @param out_dir output directory (docs/results for the published pages)
  @param logs True to link the screen output of the members
  @return the status dictionary
  """
  out_dir = Path(out_dir)
  out_dir.mkdir(parents=True, exist_ok=True)
  status = collectStatus(results_dir, cycle_id)
  writeStatus(out_dir / "status.json", status)
  cases = [c for c in loadCases() if any(f"accept/{c.name}" in s or c.layer == 1 for s in status["machines"].values())]
  writeAtomic(out_dir / "summary.md", summaryPage(status, cases))
  for case in cases:
    if case.layer in (2, 3):
      writeAtomic(out_dir / f"{case.name}.md", casePage(case, status, results_dir, out_dir, logs))
  return status
