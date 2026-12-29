"""! @file test_layer1Pages.py
@brief The layer-1 job exports the curve variables, and the docs pages of layer 1 from a synthetic cycle.
"""

import json
import math
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from sdmVerify import plots
from sdmVerify.caseFigures import altText
from sdmVerify.config import ConfigError, loadCase
from sdmVerify.cycleState import MachineState, Step
from sdmVerify.layer1Pages import curveDifferences, shortCommand, writeLayer1Pages
from sdmVerify.reduction import loadCaseModule
from sdmVerify.steps import layer1

## Root of the repository.
REPO = Path(__file__).resolve().parent.parent
## Deck of the synthetic regression test.
DECK = "Tests/test_files/SDM_Box/SDM_Box.i"


def layer1Case(tmp_path, environment):
  """! @brief A layer-1 case with tests.yaml and curves.py, and the given ctest_environment."""
  directory = tmp_path / "cases" / "layer1" / "sdmRegression"
  directory.mkdir(parents=True)
  data = {
    "layer": 1,
    "description": "tests",
    "ctest_regex": "SDM|^Toy",
    "ctest_environment": environment,
    "resources": {m: {"nodes": 1, "walltime": "01:00:00"} for m in ("dane", "matrix")},
  }
  (directory / "case.yaml").write_text(yaml.safe_dump(data))
  tests = {
    "groups": {"box": {"title": "Box tests", "description": "Boxes."}},
    "regression": {
      "SDM_Box": {
        "group": "box",
        "processes": ["condensation"],
        "description": "A box with `prob.qt_init = 0.02` and a_b.",
        "compared": "Plotfile plt00010 against the gold file.",
      }
    },
    "unit": {"Toy": {"title": "Toy routines", "suites": ["ToyScalar"], "description": "Toy checks."}},
  }
  (directory / "tests.yaml").write_text(yaml.safe_dump(tests))
  (directory / "curves.py").write_text(
    "WRITERS = {'toyCurves.csv': 'ToyScalar.Grows'}\n"
    "FILES = {'Toy': ['toyCurves.csv']}\n\n\n"
    "def figures(results, plots, out_dir):\n"
    "  for machine, directory in results.get('toyCurves.csv', {}).items():\n"
    "    if (directory / 'toyCurves.csv').is_file():\n"
    "      figure, axes = plots.newAxes()\n"
    "      figure.savefig(out_dir / 'toy.svg')\n"
    "      plots.plt.close(figure)\n"
    "      return {'Toy': [('toy.svg', 'Toy curve.')]}\n"
    "  return {}\n"
  )
  return loadCase(directory)


def test_job_exports_curve_variables(tmp_path, monkeypatch):
  """! @brief The layer-1 job exports ctest_environment, with the results and case directories filled in."""
  case = layer1Case(tmp_path, {"TOY_CURVES": "{results}/toy curves.csv", "TOY_IN": "{case}/in.csv"})
  jobs = []
  results = tmp_path / "results" / "sdmRegression"
  ticker = SimpleNamespace(
    machine=SimpleNamespace(name="dane", ranks_per_node=4, queueFor=lambda n, w: SimpleNamespace(name="pbatch")),
    paths=SimpleNamespace(caseResults=lambda name: results, build=tmp_path / "build", jobs=tmp_path / "jobs"),
    site=SimpleNamespace(gold_files_dir=tmp_path / "gold"),
    cases={"sdmRegression": case},
    cycle_id="c1",
    submitJobs=lambda step, specs: jobs.extend(specs),
  )
  monkeypatch.setattr(layer1, "goldDirectory", lambda machine, site: tmp_path / "gold")
  layer1.start(ticker, Step("layer1", "layer1", "sdmRegression"))
  body = jobs[0].body
  assert body[0] == f"export TOY_CURVES='{results}/toy curves.csv'"
  assert body[1] == f"export TOY_IN={case.directory}/in.csv"
  assert body[2] == f"rm -f '{results}/toy curves.csv'"
  assert "runCtests.sh" in body[3]


def test_environment_must_hold_strings(tmp_path):
  """! @brief A ctest_environment value that is not a string is refused."""
  with pytest.raises(ConfigError):
    layer1Case(tmp_path, {"TOY": 3})


def test_short_command_hides_launcher_paths_and_bank():
  """! @brief A CTest command loses its MPI launcher, its directories and the bank."""
  command = [
    "/bin/sh",
    "-c",
    "srun -A bank7 -n 2 /x/erf_exec /y/T.i a.file=/p/d/snd > T.log && srun /x/fcompare /g/p1 /y/p1",
  ]
  assert shortCommand(command, ["bank7"]) == ["erf_exec T.i a.file=snd > T.log", "fcompare p1 p1"]
  cmake = ["/usr/bin/cmake", "-DMPIEXEC_PREFLAGS=-A;bank7", "-DMPIEXEC=srun", "-DINPUT=/x/T.i", "-P", "/s/check.cmake"]
  assert shortCommand(cmake, ["bank7"]) == ["cmake -DINPUT=T.i -P check.cmake"]
  python = ["/v/bin/python3", "/s/check.py", "--input=/x/T.i", "--exe:/b/erf_exec"]
  assert shortCommand(python) == ["python3 check.py --input=T.i --exe:erf_exec"]


def syntheticCycle(tmp_path, case):
  """! @brief A cycle on two machines with layer-1 results, and an ERF source with one unit test."""
  results_dir = tmp_path / "results"
  cycle_dir = results_dir / "cycles" / "c1"
  manifest = {
    "erf": {"repository": "https://github.com/erf-model/ERF.git", "ref": "dev", "sha": "a" * 40},
    "machines": {"dane": {}, "matrix": {}},
  }
  cycle_dir.mkdir(parents=True)
  (cycle_dir / "manifest.yaml").write_text(yaml.safe_dump(manifest))
  colours = {
    "dane": {"SDM_Box": "orange", "SDM_New": "green", "ToyScalar.Grows": "green", "ToyScalar.Shrinks": "green"},
    "matrix": {"SDM_Box": "green", "ToyScalar.Grows": "green", "ToyScalar.Shrinks": "red"},
  }
  for machine, tests in colours.items():
    state = MachineState(cycle_dir, machine)
    step = state.add(Step("layer1", "layer1", "sdmRegression"))
    step.setState("done", "green", "")
    step.data["tests"] = tests
    state.save()
    out = cycle_dir / machine / "sdmRegression"
    out.mkdir(parents=True)
    body = "".join(f'<testcase name="{n}" time="1.5" status="run"/>' for n in tests)
    (out / "ctest.xml").write_text(f"<testsuite>{body}</testsuite>")
    command = ["/bin/sh", "-c", "srun -A testbank -n 2 /b/erf_exec /b/SDM_Box.i > SDM_Box.log && /b/fcompare /g/p /b/p"]
    listing = {"tests": [{"name": "SDM_Box", "command": command, "properties": [{"name": "PROCESSORS", "value": 2}]}]}
    (out / "ctest.json").write_text(json.dumps(listing))
    (out / "toyCurves.csv").write_text("x,y\n1,2.0\n2,4.0\n" if machine == "dane" else "x,y\n1,2.0\n2,4.4\n")
  source = tmp_path / "ERF"
  (source / "Tests" / "Unit").mkdir(parents=True)
  (source / "Tests" / "Unit" / "toy.cpp").write_text(
    "// Motivation: the toy grows\n// in one step.\nTEST(ToyScalar, Grows)\n{\n}\nTEST(ToyScalar, Shrinks)\n{\n}\n"
  )
  (source / DECK).parent.mkdir(parents=True)
  (source / DECK).write_text("max_step = 10\n")
  return results_dir, source


def test_pages_of_a_cycle(tmp_path):
  """! @brief Group, test, unit and summary pages with colours, descriptions, figures and machine differences."""
  case = layer1Case(tmp_path, {})
  results_dir, source = syntheticCycle(tmp_path, case)
  out = tmp_path / "pages"
  written = writeLayer1Pages(case, results_dir, "c1", source, out, hidden=["testbank"])
  names = sorted(p.name for p in written)
  assert names == sorted(
    ["box.md", "other.md", "SDM_Box.md", "SDM_New.md", "unitToy.md", "unitTests.md", "summary.md", "toc.md", "toy.svg"]
  )
  box = (out / "SDM_Box.md").read_text()
  assert "`prob.qt_init = 0.02` and a\\_b." in box
  assert "erf_exec SDM_Box.i > SDM_Box.log\nfcompare p p" in box
  assert "testbank" not in box and "/b/" not in box
  assert f"/blob/{'a' * 40}/{DECK}" in box
  assert '| Dane | <span class="sdmv-orange">gold diff</span> | 1.5 |' in box
  assert "| [`SDM_New`](SDM_New.md) |" in (out / "other.md").read_text()
  assert '| Matrix | <span class="sdmv-grey">not run</span> | - |' in (out / "SDM_New.md").read_text()
  unit = (out / "unitToy.md").read_text()
  assert "the toy grows in one step." in unit and "toy.cpp#L3" in unit
  assert "(unit-toyscalar-grows)=" in unit and "figures/toy.svg" in unit
  assert "| `toyCurves.csv` | Dane | Matrix | 1.0e-01 |" in unit
  summary = (out / "summary.md").read_text()
  assert "[Box tests](sdmRegression/box.md) | 1 |" in summary and "[Unit tests](sdmRegression/unitTests.md)" in summary
  assert "Unit tests <sdmRegression/unitTests>" in (out / "toc.md").read_text()


def test_pages_need_the_sources(tmp_path):
  """! @brief Without the ERF sources of the cycle the pages are not written."""
  case = layer1Case(tmp_path, {})
  results_dir, _ = syntheticCycle(tmp_path, case)
  with pytest.raises(FileNotFoundError):
    writeLayer1Pages(case, results_dir, "c1", tmp_path / "missing", tmp_path / "pages")


def test_curves_only_from_machines_where_the_writer_passed(tmp_path):
  """! @brief A curve file of a machine whose writing test failed is neither drawn nor compared."""
  case = layer1Case(tmp_path, {})
  results_dir, source = syntheticCycle(tmp_path, case)
  state = MachineState(results_dir / "cycles" / "c1", "dane")
  state.steps["layer1"].data["tests"]["ToyScalar.Grows"] = "red"
  state.save()
  writeLayer1Pages(case, results_dir, "c1", source, tmp_path / "pages")
  unit = (tmp_path / "pages" / "unitToy.md").read_text()
  assert "figures/toy.svg" in unit and "| `toyCurves.csv` |" not in unit


def test_difference_of_non_finite_values(tmp_path):
  """! @brief A NaN gives a non-finite difference and a value against a zero reference an infinite one."""
  for machine, text in (("a", "x,y\n0,1.0\n"), ("b", "x,y\n0,nan\n"), ("c", "x,y\n1,1.0\n")):
    (tmp_path / machine).mkdir()
    (tmp_path / machine / "f.csv").write_text(text)
  rows = curveDifferences({m: tmp_path / m for m in "abc"}, ["f.csv"])
  assert math.isnan(rows[0][2]["b"]) and rows[0][2]["c"] == math.inf


def test_layer1_case_files():
  """! @brief tests.yaml describes groups and units consistently, and the melting input matches curves.py."""
  case = loadCase(REPO / "cases" / "layer1" / "sdmRegression")
  described = yaml.safe_load((case.directory / "tests.yaml").read_text())
  assert all(e["group"] in described["groups"] for e in described["regression"].values())
  curves = loadCaseModule(case.directory, "curves")
  assert set(curves.WRITERS) == {f for files in curves.FILES.values() for f in files}
  assert set(case.extra["ctest_environment"]) == {
    "ERF_ICEDEP_CURVES",
    "ERF_TV_CURVES",
    "ERF_TV_EVAL_IN",
    "ERF_TV_EVAL_OUT",
  }


def test_committed_melting_input_is_current(tmp_path):
  """! @brief meltingFallSpeedInput.csv is what curves.py writes."""
  directory = REPO / "cases" / "layer1" / "sdmRegression"
  curves = loadCaseModule(directory, "curves")
  curves.writeMeltingInput(tmp_path / "input.csv")
  assert (tmp_path / "input.csv").read_text() == (directory / "meltingFallSpeedInput.csv").read_text()


def test_curve_figures_of_the_case(tmp_path):
  """! @brief curves.py draws every figure from minimal curve files of one machine."""
  curves = loadCaseModule(REPO / "cases" / "layer1" / "sdmRegression", "curves")
  machine = tmp_path / "dane"
  machine.mkdir()
  rows = "".join(f"{t},1.0,10,5,0.5,800\n" for t in (-23, -15, -6))
  (machine / "iceDepositionCurves.csv").write_text("T_C,mass_ug,a_um,c_um,phi,rho\n" + rows)
  series = "".join(f"{s},{x},{x}\n" for s in curves.SERIES for x in (0.1, 1.0))
  (machine / "terminalVelocityCurves.csv").write_text("series,x,y\n" + series)
  points = curves.MELTING_POINTS * len(curves.MELTING_PARTICLES)
  melting = "".join(
    f"{1 - k / points},{k / points},1e-3,1e-3,1.1,86235,273.15,{4 + k / points},2\n" for k in range(points)
  )
  (machine / "meltingFallSpeedCurves.csv").write_text("m_ice,m_water,a,c,rho,p,T,vterm,phase\n" + melting)
  out = tmp_path / "out"
  out.mkdir()
  figures = curves.figures({f: {"dane": machine} for f in curves.WRITERS}, plots, out)
  assert {k: len(v) for k, v in figures.items()} == {"IceDeposition": 4, "TerminalVelocity": 2}
  assert all((out / name).is_file() for entries in figures.values() for name, _ in entries)


def test_alt_text_keeps_decimal_numbers():
  """! @brief The alternative text of a figure ends at the first sentence, not at a decimal point."""
  assert (
    altText("Fall speed at air density 1.1 kg m-3 (ERF). Markers: data.")
    == "Fall speed at air density 1.1 kg m-3 (ERF)"
  )
  assert altText("Mass against temperature.") == "Mass against temperature"
