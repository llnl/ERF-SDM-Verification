"""! @file layer1Pages.py
@brief Docs pages of layer 1: a page per SDM regression test of the ERF test suite and per group of unit tests.

writeLayer1Pages() reads, for one cycle:
- tests.yaml of the case: the groups, and a description of every regression test and unit-test group;
- state.{machine}.json: the colour of every test on every machine (step layer1);
- ctest.xml and ctest.json of each machine: run times, and the command and rank count of each test;
- the GoogleTest sources of the cycle's commit: the comment above each TEST;
- the curve files that unit tests wrote, drawn by curves.py of the case from the machines where the
  writing test passed.

It writes into one directory, which the docs keep as cases/sdmRegression/:
- {group}.md: the regression tests of a group, with their colours, and its toctree;
- {test}.md: one page per regression test;
- unitTests.md and unit{Group}.md: the unit-test groups, a section per test, with the figures of the group;
- summary.md: test counts per group and machine (included in the case page);
- toc.md: the toctree of the group pages (included in the parent page);
- figures/*.svg.

Commands are shown without the MPI launcher, with paths shortened to file names and the bank left out.
"""

import json
import math
import re
import shlex
import xml.etree.ElementTree as ElementTree
from collections import defaultdict
from pathlib import Path

import yaml

from . import plots
from .caseFigures import FIGURE_WIDTH
from .cycleState import MachineState
from .reduction import loadCaseModule

## Words shown with the colour of a layer-1 test.
WORDS = {"green": "pass", "orange": "gold diff", "red": "fail", "grey": "not run"}
## GoogleTest test declarations: suite and test name.
TEST_DECLARATION = re.compile(r"^\s*TEST(?:_F|_P)?\(\s*(\w+)\s*,\s*(\w+)\s*\)")
## First program of a command part that is shown; the MPI launcher before it is left out.
PROGRAMS = re.compile(r"^(erf_exec|erf_\w+|fcompare|amrex_fcompare|python3?(\.\d+)?|\S+\.py|cmake)$")
## An absolute path anywhere in a word (after = or : too); it is shortened to its last component.
ABSOLUTE_PATH = re.compile(r"(?<![\w.~])/(?:[^\s/=:;,'\"]+/)*([^\s/=:;,'\"]*)")
## Arguments that carry the MPI launcher into a CMake script; left out.
LAUNCHER_ARGUMENTS = re.compile(r"^-DMPI\w*=")
## Group of regression tests that tests.yaml does not describe.
OTHER_GROUP = "other"


def markdownText(text):
  """! @brief Text with the characters escaped that MyST would read as markup, outside code spans.
  @param text plain text, possibly with code spans in backticks
  @return Markdown text
  """
  parts = re.split(r"(`[^`]*`)", " ".join(str(text).split()))
  return "".join(part if part.startswith("`") else re.sub(r"([\\*_$<>|\[\]])", r"\\\1", part) for part in parts)


def badge(colour):
  """! @brief Coloured status word of a test, or a dash for a machine without layer-1 results.
  @param colour colour, or None
  @return Markdown text
  """
  if colour is None:
    return "-"
  return f'<span class="sdmv-{colour}">{WORDS[colour]}</span>'


def machineTitle(machine):
  """! @brief Machine name as shown in the pages.
  @param machine machine name
  @return title
  """
  return machine.capitalize()


def readJunit(path):
  """! @brief Run time of every test of a CTest JUnit file.
  @param path ctest.xml
  @return dictionary from test name to seconds
  """
  if not Path(path).is_file():
    return {}
  return {n.get("name"): float(n.get("time", 0.0)) for n in ElementTree.parse(path).getroot().iter("testcase")}


def readCtestList(path):
  """! @brief Command and rank count of every test of a CTest JSON listing (ctest --show-only=json-v1).
  @param path ctest.json
  @return dictionary from test name to {"command": list, "processors": int or None}
  """
  if not Path(path).is_file():
    return {}
  tests = {}
  for test in json.loads(Path(path).read_text()).get("tests", []):
    properties = {p["name"]: p["value"] for p in test.get("properties", [])}
    tests[test["name"]] = {"command": test.get("command", []), "processors": properties.get("PROCESSORS")}
  return tests


def shortCommand(command, hidden=()):
  """! @brief A CTest command for a public page: no launcher, paths shortened to file names.
  @param command command as a list of arguments
  @param hidden strings to leave out (the bank)
  @return list of shell lines
  """
  if len(command) >= 3 and Path(command[0]).name in ("sh", "bash") and command[1] == "-c":
    parts = command[2].split("&&")
  else:
    parts = [shlex.join(command)]
  lines = []
  for part in parts:
    words = [ABSOLUTE_PATH.sub(r"\1", w) for w in part.split()]
    words = [w for w in words if w and not LAUNCHER_ARGUMENTS.match(w) and not any(h and h in w for h in hidden)]
    start = next((i for i, w in enumerate(words) if PROGRAMS.match(w)), 0)
    lines.append(" ".join(words[start:]))
  return [line for line in lines if line]


def unitTestComments(source_dir, suites):
  """! @brief Source location and comment of every GoogleTest test of some suites.
  @param source_dir ERF source directory
  @param suites suite names
  @return dictionary from Suite.Test to (path relative to the source, line, comment)
  """
  found = {}
  for path in sorted((Path(source_dir) / "Tests" / "Unit").rglob("*.cpp")):
    lines = path.read_text(errors="replace").splitlines()
    for number, line in enumerate(lines):
      match = TEST_DECLARATION.match(line)
      if not match or match.group(1) not in suites:
        continue
      comment, k = [], number - 1
      while k >= 0 and lines[k].strip().startswith("//"):
        comment.insert(0, lines[k].strip().lstrip("/").strip())
        k -= 1
      text = re.sub(r"^Motivation:\s*", "", " ".join(comment))
      found[f"{match.group(1)}.{match.group(2)}"] = (path.relative_to(source_dir), number + 1, text)
  return found


def sourceLink(repository, sha, path, line=None):
  """! @brief Link to a file of the ERF sources at the cycle's commit, when the repository is on GitHub.
  @param repository URL of the ERF repository
  @param sha commit
  @param path path relative to the source
  @param line line number, or None
  @return Markdown text
  """
  text = f"`{path}`"
  if not repository.startswith("https://github.com/"):
    return text
  url = f"{repository.removesuffix('.git')}/blob/{sha}/{path}" + (f"#L{line}" if line else "")
  return f"[{text}]({url})"


def testLabel(name):
  """! @brief Sphinx label of the section of a unit test.
  @param name Suite.Test
  @return label
  """
  return "unit-" + name.lower().replace(".", "-")


def figureBlocks(figures):
  """! @brief MyST figure blocks of a page in the output directory.
  @param figures list of (file name, caption)
  @return Markdown text
  """
  return "\n".join(
    f"```{{figure}} figures/{name}\n:width: {FIGURE_WIDTH}\n:alt: {caption.split('.')[0]}\n\n{caption}\n```\n"
    for name, caption in figures
  )


def curveDifferences(results, files):
  """! @brief Largest relative difference of each curve file from the first machine that wrote it.
  @param results dictionary from machine name to results directory of the case, in machine order
  @param files curve file names
  @return list of (file name, reference machine, {machine: difference, nan for a non-finite value, or None
          when the files have different row counts}); files that fewer than two machines wrote are left out
  """
  rows = []
  for name in files:
    tables = {}
    for machine, directory in results.items():
      path = Path(directory) / name
      if path.is_file():
        tables[machine] = [line.split(",") for line in path.read_text().splitlines()[1:] if line]
    if len(tables) < 2:
      continue
    reference_machine, reference = next(iter(tables.items()))
    differences = {}
    for machine, table in tables.items():
      if machine == reference_machine:
        continue
      if len(table) != len(reference):
        differences[machine] = None
        continue
      largest = 0.0
      for row, base in zip(table, reference, strict=True):
        for value, base_value in zip(row, base, strict=False):
          try:
            v, b = float(value), float(base_value)
          except ValueError:
            continue
          if not (math.isfinite(v) and math.isfinite(b)):
            largest = math.nan
          elif v != b and not math.isnan(largest):
            largest = max(largest, abs(v - b) / abs(b) if b != 0.0 else math.inf)
      differences[machine] = largest
    rows.append((name, reference_machine, differences))
  return rows


class Layer1Data:
  """! @brief What the layer-1 pages show for one cycle.
  @arg machines machine names, in manifest order
  @arg colours dictionary from machine to {test: colour}
  @arg times dictionary from machine to {test: seconds}
  @arg commands dictionary from machine to {test: command entry of readCtestList}
  @arg results dictionary from machine to results directory of the case
  """

  def __init__(self, case, results_dir, cycle_id):
    """! @brief Read the state, JUnit and CTest files of every machine of the cycle.
    @param case the layer-1 Case
    @param results_dir results directory of the site
    @param cycle_id cycle id
    """
    cycle_dir = Path(results_dir) / "cycles" / cycle_id
    manifest = yaml.safe_load((cycle_dir / "manifest.yaml").read_text())
    self.sha = manifest["erf"]["sha"]
    self.repository = manifest["erf"].get("repository", "")
    self.cycle_id = cycle_id
    self.machines = list(manifest["machines"])
    self.colours, self.times, self.commands, self.results = {}, {}, {}, {}
    for machine in self.machines:
      step = MachineState(cycle_dir, machine).steps.get("layer1")
      self.colours[machine] = dict(step.data.get("tests", {})) if step else {}
      self.results[machine] = cycle_dir / machine / case.name
      self.times[machine] = readJunit(self.results[machine] / "ctest.xml")
      self.commands[machine] = readCtestList(self.results[machine] / "ctest.json")

  def testNames(self):
    """! @brief Every test that some machine ran, sorted.
    @return list of names
    """
    return sorted({name for colours in self.colours.values() for name in colours}, key=str.lower)

  def colour(self, machine, name):
    """! @brief Colour of one test on one machine; grey for a test missing from the machine's results.
    @param machine machine name
    @param name test name
    @return colour, or None when the machine has no layer-1 results
    """
    colours = self.colours[machine]
    return colours.get(name, "grey" if colours else None)

  def resultRow(self, name):
    """! @brief Status cells of one test, one per machine.
    @param name test name
    @return list of Markdown cells
    """
    return [badge(self.colour(m, name)) for m in self.machines]

  def countsCell(self, machine, names):
    """! @brief Counts of the colours of some tests on one machine.
    @param machine machine name
    @param names test names
    @return Markdown cell
    """
    counts = defaultdict(int)
    for name in names:
      colour = self.colour(machine, name)
      if colour:
        counts[colour] += 1
    parts = [
      f'<span class="sdmv-{c}">{counts[c]} {WORDS[c]}</span>' for c in ("green", "orange", "red", "grey") if counts[c]
    ]
    return ", ".join(parts) or "-"


def machineHeader(data, first):
  """! @brief Header and separator of a table with one column per machine.
  @param data Layer1Data
  @param first header cells before the machine columns
  @return Markdown text (two lines)
  """
  cells = first + [machineTitle(m) for m in data.machines]
  return "| " + " | ".join(cells) + " |\n|" + "---|" * len(cells) + "\n"


def deckPath(source_dir, name, command):
  """! @brief Input deck of a regression test in the ERF sources.
  @param source_dir ERF source directory
  @param name test name
  @param command CTest command as a list of arguments, or []
  @return path relative to the source, or None
  """
  source_dir = Path(source_dir)
  own = Path("Tests") / "test_files" / name / f"{name}.i"
  if (source_dir / own).is_file():
    return own
  decks = {Path(w).name for part in command for w in str(part).split() if w.endswith(".i")}
  for deck in sorted(decks):
    found = sorted((source_dir / "Tests" / "test_files").rglob(deck))
    if found:
      return found[0].relative_to(source_dir)
  return None


def regressionPage(name, entry, group_title, data, source_dir, hidden):
  """! @brief Page of one regression test.
  @param name test name
  @param entry its entry of tests.yaml, or {}
  @param group_title title of its group
  @param data Layer1Data
  @param source_dir ERF source directory
  @param hidden strings to leave out of commands
  @return Markdown text
  """
  text = f"# {name}\n\n"
  text += f"{group_title}, ERF test `{name}` at commit `{data.sha[:12]}`.\n\n"
  text += (markdownText(entry["description"]) if entry.get("description") else "No description yet.") + "\n\n"
  if entry.get("processes"):
    text += f"- Processes: {', '.join(entry['processes'])}.\n"
  if entry.get("compared"):
    text += f"- Compared: {markdownText(entry['compared'])}\n"
  listing = next((data.commands[m][name] for m in data.machines if name in data.commands[m]), None)
  if listing and listing["processors"]:
    text += f"- MPI ranks: {listing['processors']}.\n"
  deck = deckPath(source_dir, name, listing["command"] if listing else [])
  if deck:
    text += f"- Input deck: {sourceLink(data.repository, data.sha, deck)}.\n"
  text += "\n"
  if listing:
    lines = shortCommand(listing["command"], hidden)
    text += "## Command\n\nAs CTest runs it, without the MPI launcher and with paths shortened to file names:\n\n"
    text += "```text\n" + "\n".join(lines) + "\n```\n\n"
  text += f"## Results, cycle `{data.cycle_id}`\n\n| Machine | Result | Run time (s) |\n|---|---|---|\n"
  for machine in data.machines:
    seconds = data.times[machine].get(name)
    time_cell = f"{seconds:.1f}" if seconds is not None else "-"
    text += f"| {machineTitle(machine)} | {badge(data.colour(machine, name))} | {time_cell} |\n"
  return text


def writeLayer1Pages(case, results_dir, cycle_id, source_dir, out_dir, hidden=()):
  """! @brief Write the layer-1 pages of a cycle.
  @param case the layer-1 Case (its directory holds tests.yaml and curves.py)
  @param results_dir results directory of the site
  @param cycle_id cycle id
  @param source_dir ERF source directory at the cycle's commit
  @param out_dir output directory
  @param hidden strings to leave out of commands (the bank)
  @return list of the files written
  """
  out_dir = Path(out_dir)
  if not (Path(source_dir) / "Tests" / "Unit").is_dir():
    raise FileNotFoundError(f"{source_dir}: no ERF sources of the cycle (Tests/Unit)")
  (out_dir / "figures").mkdir(parents=True, exist_ok=True)
  described = yaml.safe_load((Path(case.directory) / "tests.yaml").read_text())
  data = Layer1Data(case, results_dir, cycle_id)
  groups = dict(described["groups"])
  regression = described["regression"]
  units = described["unit"]
  names = data.testNames()
  unit_names = [n for n in names if "." in n]
  members = defaultdict(list)
  for name in names:
    if "." not in name:
      members[regression.get(name, {}).get("group", OTHER_GROUP)].append(name)
  if members.get(OTHER_GROUP):
    groups[OTHER_GROUP] = {"title": "Other tests", "description": "Tests that tests.yaml does not describe yet."}
  pages = {}
  for group, entry in groups.items():
    tests = members.get(group, [])
    if not tests:
      continue
    text = f"# {entry['title']}\n\n{markdownText(entry['description'])}\n\n"
    text += machineHeader(data, ["Test", "Processes"])
    for name in tests:
      processes = ", ".join(regression.get(name, {}).get("processes", [])) or "-"
      text += f"| [`{name}`]({name}.md) | {processes} | " + " | ".join(data.resultRow(name)) + " |\n"
    text += "\n```{toctree}\n:hidden:\n\n" + "\n".join(tests) + "\n```\n"
    pages[f"{group}.md"] = text
    for name in tests:
      pages[f"{name}.md"] = regressionPage(name, regression.get(name, {}), entry["title"], data, source_dir, hidden)

  suite_groups = {suite: key for key, entry in units.items() for suite in entry["suites"]}
  unit_members = defaultdict(list)
  for name in unit_names:
    unit_members[suite_groups.get(name.split(".")[0], OTHER_GROUP)].append(name)
  if unit_members.get(OTHER_GROUP):
    units = dict(units)
    suites = sorted({n.split(".")[0] for n in unit_members[OTHER_GROUP]})
    units[OTHER_GROUP] = {"title": "Other unit tests", "suites": suites, "description": "Suites without a group yet."}
  comments = unitTestComments(source_dir, {n.split(".")[0] for n in unit_names})
  curves = loadCaseModule(case.directory, "curves")
  passed = {
    file_name: {m: d for m, d in data.results.items() if data.colours[m].get(test) == "green"}
    for file_name, test in curves.WRITERS.items()
  }
  figures = curves.figures(passed, plots, out_dir / "figures")
  unit_pages = []
  for key, entry in units.items():
    tests = unit_members.get(key, [])
    if not tests:
      continue
    page = f"unit{key[0].upper()}{key[1:]}"
    unit_pages.append((page, entry, tests))
    text = f"# {entry['title']}\n\n{markdownText(entry['description'])}\n\n"
    text += f"Suites: {', '.join(f'`{s}`' for s in entry['suites'])}, at ERF commit `{data.sha[:12]}`.\n\n"
    text += f"## Results, cycle `{cycle_id}`\n\n" + machineHeader(data, ["Test"])
    for name in tests:
      text += f"| {{ref}}`{name} <{testLabel(name)}>` | " + " | ".join(data.resultRow(name)) + " |\n"
    text += "\n"
    if figures.get(key):
      text += "## Figures\n\nThe tests that write these curves run only when the layer-1 job sets their variables "
      text += "(`ctest_environment` in `case.yaml`); otherwise they are skipped and show as not run.\n\n"
      text += figureBlocks(figures[key]) + "\n"
      rows = [row for f in curves.FILES.get(key, []) for row in curveDifferences(passed.get(f, {}), [f]) if row[2]]
      if rows:
        text += "Largest relative difference of each value from the machine that the figures show:\n\n"
        text += "| Curve file | Figures from | Machine | Difference |\n|---|---|---|---|\n"
        for file_name, reference, differences in rows:
          for machine, difference in differences.items():
            value = (
              "rows differ" if difference is None else ("not finite" if math.isnan(difference) else f"{difference:.1e}")
            )
            text += f"| `{file_name}` | {machineTitle(reference)} | {machineTitle(machine)} | {value} |\n"
        text += "\n"
    text += "## Tests\n\n"
    for name in tests:
      text += f"({testLabel(name)})=\n### `{name}`\n\n"
      if name in comments:
        path, line, comment = comments[name]
        text += (markdownText(comment) or "No comment in the source.") + "\n\n"
        text += f"Source: {sourceLink(data.repository, data.sha, path, line)}.\n\n"
      else:
        text += "Source not found.\n\n"
    pages[f"{page}.md"] = text
  if unit_pages:
    text = "# Unit tests\n\nGoogleTest suites of the SDM routines, on the host (Scalar) and on the device (Kernel).\n\n"
    text += machineHeader(data, ["Group", "Tests"])
    for page, entry, tests in unit_pages:
      counts = [data.countsCell(m, tests) for m in data.machines]
      text += f"| [{entry['title']}]({page}.md) | {len(tests)} | " + " | ".join(counts) + " |\n"
    text += "\n```{toctree}\n:hidden:\n\n" + "\n".join(f"{e['title']} <{p}>" for p, e, _ in unit_pages) + "\n```\n"
    pages["unitTests.md"] = text

  shown = [g for g in groups if members.get(g)]
  text = f"Tests of cycle `{cycle_id}` (ERF `{data.sha[:12]}`):\n\n" + machineHeader(data, ["Group", "Tests"])
  for group in shown:
    counts = [data.countsCell(m, members[group]) for m in data.machines]
    text += (
      f"| [{groups[group]['title']}](sdmRegression/{group}.md) | {len(members[group])} | " + " | ".join(counts) + " |\n"
    )
  if unit_pages:
    counts = [data.countsCell(m, unit_names) for m in data.machines]
    text += f"| [Unit tests](sdmRegression/unitTests.md) | {len(unit_names)} | " + " | ".join(counts) + " |\n"
  pages["summary.md"] = text
  entries = [f"{groups[g]['title']} <sdmRegression/{g}>" for g in shown]
  entries += ["Unit tests <sdmRegression/unitTests>"] if unit_pages else []
  pages["toc.md"] = "```{toctree}\n:hidden:\n\nOverview <sdmRegression>\n" + "\n".join(entries) + "\n```\n"
  for file_name, text in pages.items():
    (out_dir / file_name).write_text(text)
  return [out_dir / f for f in pages] + sorted((out_dir / "figures").glob("*.svg"))
