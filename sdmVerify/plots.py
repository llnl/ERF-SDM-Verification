"""! @file plots.py
@brief Figures of the results pages: test members over the baseline ensemble.

One image per figure, drawn at the width it is shown at on the results page (CONTENT_WIDTH_PX
CSS pixels) with text at the page's body size, as SVG. Colours are from the Okabe-Ito set:
the baseline in blue, the test members in vermilion, the reference in black and dashed.
Spreads are semi-transparent bands.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

## Width of one figure on the results page, CSS pixels.
CONTENT_WIDTH_PX = 480

## Body font size of the page in points (16 CSS pixels).
BODY_POINTS = 12

## Colour of the baseline ensemble (Okabe-Ito blue).
BASELINE_COLOUR = "#0072B2"

## Colour of the test members (Okabe-Ito vermilion).
TEST_COLOUR = "#D55E00"

## Colour of a reference value or curve.
REFERENCE_COLOUR = "#000000"


def newAxes():
  """! @brief A figure at the page width with major and minor grid lines.
  @return (figure, axes)
  """
  width = CONTENT_WIDTH_PX / 96.0
  plt.rcParams.update(
    {
      "font.size": BODY_POINTS - 1,
      "axes.labelsize": BODY_POINTS,
      "legend.fontsize": BODY_POINTS - 1,
      "svg.fonttype": "none",
    }
  )
  figure, axes = plt.subplots(figsize=(width, 0.8 * width), layout="constrained")
  axes.set_axisbelow(True)
  axes.minorticks_on()
  axes.grid(which="major", color="0.85", linewidth=0.8)
  axes.grid(which="minor", color="0.93", linewidth=0.5)
  return figure, axes


def save(figure, path):
  """! @brief Write a figure as SVG and close it.
  @param figure matplotlib figure
  @param path output file
  """
  figure.savefig(path, format="svg")
  plt.close(figure)


def plotCurve(coordinate, test, baseline, reference, label, coordinate_label, path, vertical):
  """! @brief A curve metric: baseline mean and two-sigma band, test members and their mean.
  @param coordinate coordinate of the points
  @param test 2-d array (members, points)
  @param baseline 2-d array (members, points), or None
  @param reference reference curve, or None
  @param label label of the metric, with units
  @param coordinate_label label of the coordinate, with units
  @param path output file
  @param vertical True to draw the coordinate on the vertical axis (profiles)
  """
  figure, axes = newAxes()

  def draw(values, *args, **kwargs):
    """! @brief Plot values against the coordinate, on the axis the orientation asks for."""
    if vertical:
      return axes.plot(values, coordinate, *args, **kwargs)
    return axes.plot(coordinate, values, *args, **kwargs)

  if baseline is not None and len(baseline):
    mean, sd = baseline.mean(axis=0), baseline.std(axis=0, ddof=1) if len(baseline) > 1 else 0
    band = (mean - 2 * sd, mean + 2 * sd)
    if vertical:
      axes.fill_betweenx(coordinate, *band, color=BASELINE_COLOUR, alpha=0.25, linewidth=0)
    else:
      axes.fill_between(coordinate, *band, color=BASELINE_COLOUR, alpha=0.25, linewidth=0)
    draw(mean, color=BASELINE_COLOUR, linewidth=1.6, label=f"baseline ({len(baseline)})")
  for row in test:
    draw(row, color=TEST_COLOUR, linewidth=0.6, alpha=0.6)
  draw(test.mean(axis=0), color=TEST_COLOUR, linewidth=1.6, label=f"test ({len(test)})")
  if reference is not None:
    draw(np.broadcast_to(reference, coordinate.shape), color=REFERENCE_COLOUR, linestyle="--", label="reference")
  axes.set_xlabel(label if vertical else coordinate_label)
  axes.set_ylabel(coordinate_label if vertical else label)
  axes.legend(loc="best")
  save(figure, path)


def plotScalar(test, baseline, reference, label, path):
  """! @brief A scalar metric: baseline members and test members side by side.
  @param test 1-d array of test values
  @param baseline 1-d array of baseline values, or None
  @param reference reference value, or None
  @param label label of the metric, with units
  @param path output file
  """
  figure, axes = newAxes()
  rng = np.random.default_rng(0)
  if baseline is not None and len(baseline):
    axes.scatter(rng.uniform(-0.15, 0.15, len(baseline)), baseline, s=14, color=BASELINE_COLOUR, label="baseline")
  axes.scatter(1 + rng.uniform(-0.15, 0.15, len(test)), test, s=18, color=TEST_COLOUR, marker="D", label="test")
  if reference is not None:
    axes.axhline(float(reference), color=REFERENCE_COLOUR, linestyle="--", label="reference")
  axes.set_xticks([0, 1], ["baseline", "test"])
  axes.set_xlim(-0.6, 1.6)
  axes.set_ylabel(label)
  axes.legend(loc="best")
  save(figure, path)


def plotHistory(values, labels, quantity, path):
  """! @brief A performance quantity over the recent cycles.
  @param values one value per cycle, oldest first
  @param labels cycle ids
  @param quantity label of the quantity, with units
  @param path output file
  """
  figure, axes = newAxes()
  axes.plot(range(len(values)), values, color=BASELINE_COLOUR, marker="o")
  axes.set_xticks(range(len(values)), labels, rotation=45, ha="right")
  axes.set_ylabel(quantity)
  save(figure, path)
