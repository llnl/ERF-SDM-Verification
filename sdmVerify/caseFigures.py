"""! @file caseFigures.py
@brief Figures of the case pages of the guide: the member ensembles of one cycle, with no test.

writeCaseFigures() writes into one directory, with file names that start with the case name so
that the figures of all cases share the directory:
- {case}_{metric}.svg for every metric: per machine, the mean of the members and a two-sigma
  band; the reference dashed; the tolerance of a reference or invariant test dotted;
- {case}_{name}.svg for every entry of the figures list of case.yaml: quantities that the
  reducer returns besides the metrics, from one machine;
- {case}_{file} for every file that plot.py of the case made from the plotfiles of the first
  member (listed with captions in figures.yaml of the member's figure directory);
- {case}.md: the figure blocks of the case page, with captions.

An entry of the figures list of case.yaml:
@code
figures:
  - name: frozen_fraction
    x: temperature_c
    curves: [{key: frozen_fraction, label: ERF}, {key: inas_fraction, label: INAS, reference: true}]
    ylabel: "frozen fraction"
    caption: "Frozen fraction against temperature."
@endcode
Optional keys: xlabel, vertical (coordinate on the vertical axis), log_x. A curve with
reference: true is drawn dashed from the first member, without a band.
"""

import shutil
from pathlib import Path

import numpy as np
import yaml

from . import plots
from .reduction import loadCaseModule, loadMetrics
from .steps.accept import loadReference

## Colours of the machines (Okabe-Ito); further machines take SPARE_COLOURS in order.
MACHINE_COLOURS = {"dane": "#0072B2", "matrix": "#009E73", "tuolumne": "#E69F00"}

## Colours of machines without an entry in MACHINE_COLOURS.
SPARE_COLOURS = ["#CC79A7", "#56B4E9", "#D55E00"]

## Colours of the curves of one entry of the figures list (Okabe-Ito).
CURVE_COLOURS = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]

## Axis labels of coordinate keys: a key matches a prefix when it equals it or continues with "_".
COORDINATE_LABELS = {
  "radius_um": "radius (\u03bcm)",
  "radius_mm": "radius (mm)",
  "temperature_c": "temperature (\u00b0C)",
  "time_ms": "time (ms)",
  "depth": "depth below the 0 \u00b0C level (m)",
  "log10_mass": "log10 of the mass (kg)",
  "t": "time (s)",
  "z": "height (m)",
}

## Display width of a figure on a case page.
FIGURE_WIDTH = f"{plots.CONTENT_WIDTH_PX}px"


def coordinateLabel(key):
  """! @brief The axis label of a coordinate key.
  @param key coordinate key written by a reducer
  @return label with units, or the key itself
  """
  matches = [p for p in COORDINATE_LABELS if key == p or key.startswith(p + "_")]
  return COORDINATE_LABELS[max(matches, key=len)] if matches else key


def cycleMembers(results_dir, cycle_id, case_name):
  """! @brief The metric files of every member of a case in a cycle, per machine.
  @param results_dir results directory of the site
  @param cycle_id cycle id
  @param case_name case name
  @return dictionary from machine name to a list of metric dictionaries, known machines first
  """
  cycle_dir = Path(results_dir) / "cycles" / cycle_id
  found = {}
  for machine_dir in sorted(p for p in cycle_dir.iterdir() if (p / case_name).is_dir()):
    files = sorted((machine_dir / case_name).glob("m[0-9][0-9][0-9].npz"))
    if files:
      found[machine_dir.name] = [loadMetrics(f) for f in files]
  order = [m for m in MACHINE_COLOURS if m in found] + sorted(m for m in found if m not in MACHINE_COLOURS)
  return {m: found[m] for m in order}


def machineColours(machines):
  """! @brief A colour per machine.
  @param machines machine names
  @return dictionary from machine name to colour
  """
  spare = iter(SPARE_COLOURS)
  return {m: MACHINE_COLOURS.get(m) or next(spare) for m in machines}


def figureBlock(file_name, caption):
  """! @brief A MyST figure block of a case page.
  @param file_name image file in the figures directory
  @param caption caption text
  @return Markdown text
  """
  return f"```{{figure}} figures/{file_name}\n:width: {FIGURE_WIDTH}\n:alt: {caption.split('.')[0]}\n\n{caption}\n```\n"


def metricFigure(case, metric, members, references, out_dir):
  """! @brief The figure of one metric, with every machine.
  @param case Case
  @param metric Metric
  @param members dictionary from machine name to a list of metric dictionaries
  @param references reference curves from the .npz files of the case
  @param out_dir output directory
  @return (file name, caption)
  """
  colours = machineColours(members)
  ensembles = [
    (f"{m} ({len(runs)})", colours[m], np.array([np.atleast_1d(r[metric.name]) for r in runs]))
    for m, runs in members.items()
  ]
  reference = references.get(metric.name, metric.reference if not isinstance(metric.reference, str) else None)
  half_width = None
  if reference is not None and metric.test in ("reference", "invariant") and metric.tolerance:
    half_width = metric.tolerance * (metric.scale or float(np.max(np.abs(reference))))
  label = metric.label or metric.name
  file_name = f"{case.name}_{metric.name}.svg"
  if metric.test == "invariant" and reference is not None and np.ndim(reference) == 0:
    ensembles = [(n, c, v - float(reference)) for n, c, v in ensembles]
    label, reference = f"{label} minus {float(reference):g}", 0.0
  if ensembles[0][2].shape[1] == 1:
    plots.plotScalarEnsembles(
      [(n, c, v[:, 0]) for n, c, v in ensembles], reference, half_width, label, out_dir / file_name
    )
  else:
    first = next(iter(members.values()))[0]
    coordinate = np.atleast_1d(first[metric.coordinate]) if metric.coordinate else np.arange(ensembles[0][2].shape[1])
    plots.plotEnsembles(
      coordinate,
      ensembles,
      reference,
      half_width,
      label,
      coordinateLabel(metric.coordinate),
      out_dir / file_name,
      metric.kind == "profile",
      metric.coordinate.startswith("radius"),
    )
  caption = f"{label}, {metric.test} test: mean of the members of each machine (line), two standard deviations (band)"
  if reference is not None:
    caption += "; reference dashed" + ("; tolerance dotted" if half_width else "")
  return file_name, caption + "."


def listedFigure(case, entry, machine, runs, out_dir):
  """! @brief The figure of one entry of the figures list of case.yaml.
  @param case Case
  @param entry dictionary of the entry
  @param machine machine the members come from
  @param runs list of metric dictionaries of that machine
  @param out_dir output directory
  @return (file name, caption)
  """
  coordinate = np.atleast_1d(runs[0][entry["x"]])
  vertical = bool(entry.get("vertical", False))
  figure, axes = plots.newAxes()
  for i, curve in enumerate(entry["curves"]):
    colour = CURVE_COLOURS[i % len(CURVE_COLOURS)]
    if curve.get("reference", False):
      values = np.atleast_1d(runs[0][curve["key"]])
      xy = (values, coordinate) if vertical else (coordinate, values)
      axes.plot(*xy, color=colour, linestyle="--", linewidth=1.2, label=curve.get("label", curve["key"]))
    else:
      values = np.array([np.atleast_1d(r[curve["key"]]) for r in runs])
      plots.drawEnsemble(axes, coordinate, values, colour, curve.get("label", curve["key"]), vertical)
  if entry.get("log_x", False):
    (axes.set_yscale if vertical else axes.set_xscale)("log")
  xlabel = entry.get("xlabel", coordinateLabel(entry["x"]))
  axes.set_xlabel(entry["ylabel"] if vertical else xlabel)
  axes.set_ylabel(xlabel if vertical else entry["ylabel"])
  axes.legend(loc="best")
  file_name = f"{case.name}_{entry['name']}.svg"
  plots.save(figure, out_dir / file_name)
  caption = entry.get("caption", entry["ylabel"]).rstrip(".")
  members = f"{len(runs)} member" + ("s" if len(runs) != 1 else "")
  return file_name, f"{caption}. {machine}, {members}: mean (line) and two standard deviations (band)."


def plotfileFigures(case, results_dir, cycle_id, machine, out_dir):
  """! @brief Copy the figures that plot.py made from the first member of one machine.
  @param case Case
  @param results_dir results directory of the site
  @param cycle_id cycle id
  @param machine machine name
  @param out_dir output directory
  @return list of (file name, caption)
  """
  source = Path(results_dir) / "cycles" / cycle_id / machine / case.name / "figures"
  listing = source / "figures.yaml"
  if not listing.is_file():
    return []
  found = []
  for item in yaml.safe_load(listing.read_text()) or []:
    file_name = f"{case.name}_{item['file']}"
    shutil.copyfile(source / item["file"], out_dir / file_name)
    found.append((file_name, f"{item['caption'].rstrip('.')}. {machine}, first member."))
  return found


def writeCaseFigures(case, results_dir, cycle_id, out_dir):
  """! @brief Write the figures of a case and the figure blocks of its page.
  @param case Case
  @param results_dir results directory of the site
  @param cycle_id cycle id
  @param out_dir output directory
  @return list of the files written
  """
  out_dir = Path(out_dir)
  out_dir.mkdir(parents=True, exist_ok=True)
  members = cycleMembers(results_dir, cycle_id, case.name)
  if not members:
    raise FileNotFoundError(f"{case.name}: no members in cycle {cycle_id}")
  machine, runs = next(iter(members.items()))
  references = loadReference(case)
  figures = [metricFigure(case, m, members, references, out_dir) for m in case.metrics]
  figures += [listedFigure(case, e, machine, runs, out_dir) for e in case.extra.get("figures", [])]
  figures += plotfileFigures(case, results_dir, cycle_id, machine, out_dir)
  text = f"Members of cycle `{cycle_id}`.\n\n" + "\n".join(figureBlock(f, c) for f, c in figures)
  (out_dir / f"{case.name}.md").write_text(text)
  return [out_dir / f for f, _ in figures] + [out_dir / f"{case.name}.md"]


def writePlotfileFigures(case_dir, run_dir, log_path, out_dir):
  """! @brief Run plot.py of a case on one member and list its figures in figures.yaml.
  @param case_dir case directory
  @param run_dir run directory of the member
  @param log_path screen output of the member
  @param out_dir output directory
  @return list of (file name, caption)
  """
  out_dir = Path(out_dir)
  out_dir.mkdir(parents=True, exist_ok=True)
  made = loadCaseModule(case_dir, "plot").figures(Path(run_dir), Path(log_path), out_dir)
  (out_dir / "figures.yaml").write_text(yaml.safe_dump([{"file": f, "caption": c} for f, c in made]))
  return made
