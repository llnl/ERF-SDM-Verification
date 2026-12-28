"""! @file test_caseFigures.py
@brief Figures of the case pages from synthetic members.
"""

import numpy as np
import yaml

from sdmVerify.caseFigures import coordinateLabel, writeCaseFigures, writePlotfileFigures
from sdmVerify.config import loadCases


def writeMembers(directory, count, rng):
  """! @brief Synthetic members of the Hall coalescence case."""
  directory.mkdir(parents=True)
  radius = np.geomspace(1.0, 1000.0, 50)
  for i in range(count):
    curves = {
      f"g_{t}": np.exp(-((np.log(radius) - 3) ** 2)) * (1 + 0.05 * rng.standard_normal(50)) for t in (600, 1200, 1800)
    }
    np.savez(
      directory / f"m{i:03d}.npz",
      radius_um=radius,
      number_ratio_1800=0.5 + 0.01 * rng.standard_normal(),
      mass_ratio_1800=1.0,
      **curves,
    )


def test_case_figures(tmp_path):
  """! @brief Every metric, listed entry and plotfile figure gets a file and a figure block."""
  case = next(c for c in loadCases(2) if c.name == "coalescenceHall")
  case.extra["figures"] = [
    {
      "name": "spectra",
      "x": "radius_um",
      "ylabel": "g",
      "log_x": True,
      "curves": [{"key": "g_600", "label": "600 s"}, {"key": "g_1800", "label": "1800 s", "reference": True}],
    }
  ]
  rng = np.random.default_rng(1)
  cycle = tmp_path / "cycles" / "c1"
  writeMembers(cycle / "dane" / case.name, 5, rng)
  writeMembers(cycle / "tuolumne" / case.name, 3, rng)
  extra = cycle / "dane" / case.name / "figures"
  extra.mkdir()
  (extra / "slice.png").write_bytes(b"png")
  (extra / "figures.yaml").write_text(yaml.safe_dump([{"file": "slice.png", "caption": "A slice."}]))
  written = writeCaseFigures(case, tmp_path, "c1", tmp_path / "out")
  names = {p.name for p in written}
  assert {f"{case.name}_{m.name}.svg" for m in case.metrics} <= names
  assert {f"{case.name}_spectra.svg", f"{case.name}_slice.png", f"{case.name}.md"} <= names
  text = (tmp_path / "out" / f"{case.name}.md").read_text()
  assert text.count("```{figure}") == len(case.metrics) + 2
  assert "dane, first member" in text


def test_plotfile_figures(tmp_path):
  """! @brief plot.py of a case writes its files, listed with captions in figures.yaml."""
  case_dir = tmp_path / "case"
  case_dir.mkdir()
  (case_dir / "plot.py").write_text(
    "def figures(run_dir, log_path, out_dir):\n"
    "  (out_dir / 'a.png').write_bytes(b'x')\n"
    "  return [('a.png', 'Caption a.')]\n"
  )
  writePlotfileFigures(case_dir, tmp_path, tmp_path / "log", tmp_path / "figures")
  assert yaml.safe_load((tmp_path / "figures" / "figures.yaml").read_text()) == [
    {"file": "a.png", "caption": "Caption a."}
  ]


def test_coordinate_labels():
  """! @brief The longest matching prefix names the axis."""
  assert coordinateLabel("t_coal") == "time (s)"
  assert coordinateLabel("temperature_c") == "temperature (\u00b0C)"
  assert coordinateLabel("z_LWC04") == "height (m)"
  assert coordinateLabel("unknown") == "unknown"
