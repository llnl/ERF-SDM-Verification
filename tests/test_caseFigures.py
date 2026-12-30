"""! @file test_caseFigures.py
@brief Figures of the case pages from synthetic members.
"""

import dataclasses

import matplotlib.pyplot as plt
import numpy as np
import pytest
import yaml

from sdmVerify import plots
from sdmVerify.caseFigures import (
  coordinateLabel,
  curveColour,
  listedFigure,
  metricFigure,
  writeCaseFigures,
  writePlotfileFigures,
)
from sdmVerify.config import ConfigError, loadCase, loadCases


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


def test_listed_figure_options(tmp_path):
  """! @brief Paired references, own coordinates, points, inversion, log values and a secondary axis render."""
  case = next(c for c in loadCases(2) if c.name == "coalescenceHall")
  depth = np.linspace(10.0, 790.0, 40)
  runs = [
    {
      "depth_a": depth,
      "depth_b": depth[:30],
      "f_a": 1.0 - depth / 800.0 + 0.01 * k,
      "f_b": 1.0 - depth[:30] / 600.0,
      "ode_a": 1.0 - depth / 800.0,
      "ode_b": 1.0 - depth[:30] / 600.0,
      "mitra_depth": np.array([450.0]),
      "mitra_value": np.array([0.01]),
      "z": np.linspace(0.0, 800.0, 9),
      "temperature": np.linspace(0.0, 8.0, 9),
    }
    for k in range(3)
  ]
  entry = {
    "name": "options",
    "x": "depth_a",
    "ylabel": "ice fraction",
    "vertical": True,
    "invert_coordinate": True,
    "log_values": True,
    "secondary": {"label": "temperature (C)", "key": "temperature", "x": "z"},
    "curves": [
      {"key": "f_a", "label": "a"},
      {"key": "ode_a", "label": "equation", "reference": True},
      {"key": "f_b", "label": "b", "x": "depth_b"},
      {"key": "ode_b", "label": None, "reference": True, "x": "depth_b"},
      {"key": "mitra_value", "label": "Mitra", "reference": True, "style": "points", "x": "mitra_depth", "colour": 1},
    ],
  }
  name, caption = listedFigure(case, entry, "dane", runs, tmp_path)
  assert (tmp_path / name).stat().st_size > 0
  assert caption.endswith("3 members: mean (line) and two standard deviations (band).")
  golovin = next(c for c in loadCases(2) if c.name == "coalescenceGolovin")
  radius = np.geomspace(1.0, 5000.0, 160)
  spectra = [{"radius_um": radius, "g_1200": np.exp(-((np.log(radius) - 3.5) ** 2))}]
  reference = {"key": "g_1200_vs_analytic", "file": "reference.npz", "label": "Golovin", "reference": True}
  entry = {
    "name": "file",
    "x": "radius_um",
    "ylabel": "g",
    "log_x": True,
    "coordinate_limits": [10, 5000],
    "value_limits": [0, 1.8],
    "curves": [{"key": "g_1200", "label": "ERF"}, reference],
  }
  name, _ = listedFigure(golovin, entry, "dane", spectra, tmp_path)
  assert (tmp_path / name).stat().st_size > 0
  assert curveColour({"key": "r", "reference": True}, 0, False) == "#000000"
  assert curveColour({"key": "r", "reference": True, "colour": "black"}, 2, True) == "#000000"
  assert curveColour({"key": "r", "reference": True}, 1, True) == curveColour({"key": "d"}, 1, True)


def test_crowded_figure_marks_data_curves(tmp_path, monkeypatch):
  """! @brief Above four data curves each data curve carries its own marker; up to four carry none."""
  case = next(c for c in loadCases(2) if c.name == "coalescenceHall")
  time = np.linspace(0.0, 100.0, 50)
  runs = [{"t": time, **{f"v{i}": time * (i + 1) + k for i in range(5)}} for k in range(2)]
  drawn = []
  original = plots.drawEnsemble
  monkeypatch.setattr(plots, "drawEnsemble", lambda *a: drawn.append(a[6:]) or original(*a))
  for count in (4, 5):
    drawn.clear()
    curves = [{"key": f"v{i}", "label": f"v{i}"} for i in range(count)]
    curves.insert(2, {"key": "v0", "label": "reference", "reference": True})
    listedFigure(case, {"name": f"crowded{count}", "x": "t", "ylabel": "v", "curves": curves}, "dane", runs, tmp_path)
    if count == 4:
      assert drawn == [(None, None)] * 4
    else:
      assert drawn == [("o", (0, 5)), ("^", (1, 5)), ("v", (2, 5)), ("D", (3, 5)), ("X", (4, 5))]


def test_power_of_ten_goes_into_units_only(tmp_path):
  """! @brief The power of ten of the ticks joins units after a space, and a parenthesised symbol gets its own."""
  labels = [("water path (g m-2)", "water path ($10^{-4}$ g m-2)"), ("N(t) / N(0)", "N(t) / N(0) ($10^{-4}$)")]
  for label, expected in labels:
    figure, axes = plots.newAxes()
    axes.plot([0.0, 1.0], [0.0004, 0.0005])
    axes.set_ylabel(label)
    plots.save(figure, tmp_path / "power.svg")
    assert axes.get_ylabel().replace("\n", " ") == expected


def test_metric_value_limits(tmp_path, monkeypatch):
  """! @brief A metric's value_limits fix the value axis of its figure."""
  case = next(c for c in loadCases(3) if c.name == "dycomsRF01")
  metric = next(m for m in case.metrics if m.name == "cloud_top_sdm")
  assert metric.value_limits == [750, 900]
  saved = []
  monkeypatch.setattr(plots, "save", lambda figure, path: saved.append(figure))
  t = np.linspace(0.0, 14400.0, 50)
  members = {"dane": [{"t_sdm": t, "cloud_top_sdm": np.where(t > 0, 830.0 + i, 0.0)} for i in range(3)]}
  _, caption = metricFigure(case, metric, members, {}, tmp_path)
  assert saved[0].axes[0].get_ylim() == (750.0, 900.0)
  assert "values outside 750 to 900 lie off the axis" in caption
  profile = dataclasses.replace(metric, name="qc_sdm", kind="profile", coordinate="z", value_limits=[0.0, 0.5])
  z = np.linspace(0.0, 1200.0, 40)
  metricFigure(case, profile, {"dane": [{"z": z, "qc_sdm": 0.3 * np.ones(40)} for _ in range(3)]}, {}, tmp_path)
  assert saved[1].axes[0].get_xlim() == (0.0, 0.5)
  for figure in saved:
    plt.close(figure)


def test_value_limits_refused_when_malformed(tmp_path):
  """! @brief value_limits must be an increasing pair of numbers of a curve metric."""
  source = next(c for c in loadCases(3) if c.name == "dycomsRF01").directory / "case.yaml"
  for metric, limits in (("cloud_top_sdm", [900, 750]), ("cloud_top_sdm", [1, 2, 3]), ("precip_sdm", [0, 1])):
    data = yaml.safe_load(source.read_text())
    next(m for m in data["metrics"] if m["name"] == metric)["value_limits"] = limits
    directory = tmp_path / f"{metric}{len(limits)}{limits[0]}"
    directory.mkdir()
    (directory / "case.yaml").write_text(yaml.safe_dump(data))
    with pytest.raises(ConfigError, match="value_limits"):
      loadCase(directory)


def test_same_data_gives_same_svg(tmp_path):
  """! @brief A figure redrawn from the same data is byte-identical, so a republished page adds no history."""
  for name in ("a.svg", "b.svg"):
    figure, axes = plots.newAxes()
    axes.fill_between([0.0, 1.0], [0.0, 0.5], [1.0, 1.5], alpha=0.3)
    axes.plot([0.0, 1.0], [0.5, 1.0], marker="o", label="mean")
    axes.legend()
    plots.save(figure, tmp_path / name)
  assert (tmp_path / "a.svg").read_bytes() == (tmp_path / "b.svg").read_bytes()
