"""! @file plots.py
@brief Figures of the results pages and the case pages: ensembles of members, references, histories.

One image per figure, drawn at the width it is shown at on the page (CONTENT_WIDTH_PX CSS
pixels) with text at the page's body size, as SVG. Colours are from the Okabe-Ito set: on the
results pages the baseline in blue and the test members in vermilion; the reference in black
and dashed. An ensemble is its mean and a semi-transparent two-sigma band.
"""

import textwrap

import matplotlib
import matplotlib.ticker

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

## Longest label on one line of the x and y axes, characters; longer labels wrap.
LABEL_CHARACTERS = {"x": 42, "y": 30}

## Powers of ten outside which a linear axis writes its ticks as a factor times a power of ten.
SCIENTIFIC_LIMITS = (-3, 5)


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
      "svg.hashsalt": "sdmVerify",
    }
  )
  figure, axes = plt.subplots(figsize=(width, 0.8 * width), layout="constrained")
  axes.set_axisbelow(True)
  axes.minorticks_on()
  axes.grid(which="major", color="0.85", linewidth=0.8)
  axes.grid(which="minor", color="0.93", linewidth=0.5)
  return figure, axes


def tidyAxes(axes):
  """! @brief Move the power of ten of long linear ticks into the units of the label, and wrap long labels.

  The power goes inside the units, the last parentheses of the label after a space, as in
  "water path (10^-4 kg m-2)", or in parentheses of its own at the end, as in "N(t) / N(0) (10^-3)",
  so that no offset text sits beside the axis; the axes must have been drawn.
  @param axes matplotlib axes
  """
  for name, axis in (("x", axes.xaxis), ("y", axes.yaxis)):
    label = axis.get_label().get_text()
    formatter = axis.get_major_formatter()
    if isinstance(formatter, matplotlib.ticker.ScalarFormatter) and axis.get_scale() == "linear":
      power = formatter.orderOfMagnitude
      if power != 0:
        factor = f"$10^{{{power}}}$"
        opening = label.rfind("(")
        if label.endswith(")") and opening > 0 and label[opening - 1] == " ":
          label = f"{label[: opening + 1]}{factor} {label[opening + 1 :]}"
        else:
          label = f"{label} ({factor})"
        axis.offsetText.set_visible(False)
    axis.set_label_text(textwrap.fill(label, LABEL_CHARACTERS[name]))


def save(figure, path):
  """! @brief Tidy the axes, write a figure as SVG and close it.
  @param figure matplotlib figure
  @param path output file
  """
  for axes in figure.axes:
    for axis in (axes.xaxis, axes.yaxis):
      formatter = axis.get_major_formatter()
      if isinstance(formatter, matplotlib.ticker.ScalarFormatter):
        formatter.set_powerlimits(SCIENTIFIC_LIMITS)
        formatter.set_useOffset(False)
  figure.canvas.draw()
  for axes in figure.axes:
    tidyAxes(axes)
  figure.savefig(path, format="svg", metadata={"Date": None, "Creator": None})
  plt.close(figure)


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


def drawEnsemble(axes, coordinate, values, colour, label, vertical, marker=None, markevery=None):
  """! @brief The mean of the members as a line and two standard deviations as a band.
  @param axes matplotlib axes
  @param coordinate coordinate of the points
  @param values 2-d array (members, points)
  @param colour colour of the line and the band
  @param label legend label
  @param vertical True to draw the coordinate on the vertical axis
  @param marker matplotlib marker on the line, or None
  @param markevery points that carry the marker (matplotlib markevery), or None for all
  """
  mean = values.mean(axis=0)
  sd = values.std(axis=0, ddof=1) if len(values) > 1 else np.zeros_like(mean)
  line = {"color": colour, "linewidth": 1.6, "label": label, "marker": marker, "markevery": markevery, "markersize": 5}
  if vertical:
    axes.fill_betweenx(coordinate, mean - 2 * sd, mean + 2 * sd, color=colour, alpha=0.25, linewidth=0)
    axes.plot(mean, coordinate, **line)
  else:
    axes.fill_between(coordinate, mean - 2 * sd, mean + 2 * sd, color=colour, alpha=0.25, linewidth=0)
    axes.plot(coordinate, mean, **line)


def drawReference(axes, coordinate, reference, half_width, vertical):
  """! @brief A reference dashed in black and its tolerance dotted.
  @param axes matplotlib axes
  @param coordinate coordinate of the points
  @param reference reference value or curve
  @param half_width half-width of the tolerance band, or None
  @param vertical True to draw the coordinate on the vertical axis
  """
  reference = np.broadcast_to(np.asarray(reference, dtype=float), coordinate.shape)
  curves = [(reference, "--", "reference")]
  if half_width:
    curves += [(reference - half_width, ":", "tolerance"), (reference + half_width, ":", None)]
  for values, style, label in curves:
    xy = (values, coordinate) if vertical else (coordinate, values)
    axes.plot(*xy, color=REFERENCE_COLOUR, linestyle=style, linewidth=1.0, label=label)


def plotEnsembles(
  coordinate, ensembles, reference, half_width, label, coordinate_label, path, vertical, log_x, value_limits=None
):
  """! @brief A curve quantity: one mean and band per ensemble, a reference and its tolerance.
  @param coordinate coordinate of the points
  @param ensembles list of (legend label, colour, 2-d array (members, points))
  @param reference reference value or curve, or None
  @param half_width half-width of the tolerance band, or None
  @param label label of the quantity, with units
  @param coordinate_label label of the coordinate, with units
  @param path output file
  @param vertical True to draw the coordinate on the vertical axis (profiles)
  @param log_x True for a logarithmic coordinate axis
  @param value_limits [lower, upper] of the value axis, or None for the data range
  """
  figure, axes = newAxes()
  for name, colour, values in ensembles:
    drawEnsemble(axes, coordinate, values, colour, name, vertical)
  if reference is not None:
    drawReference(axes, coordinate, reference, half_width, vertical)
  if log_x:
    (axes.set_yscale if vertical else axes.set_xscale)("log")
  if value_limits is not None:
    (axes.set_xlim if vertical else axes.set_ylim)(*value_limits)
  axes.set_xlabel(label if vertical else coordinate_label)
  axes.set_ylabel(coordinate_label if vertical else label)
  axes.legend(loc="best")
  save(figure, path)


def plotScalarEnsembles(ensembles, reference, half_width, label, path):
  """! @brief A scalar quantity: the members of each ensemble as points over a two-sigma band.
  @param ensembles list of (name, colour, 1-d array of values)
  @param reference reference value, or None
  @param half_width half-width of the tolerance band, or None
  @param label label of the quantity, with units
  @param path output file
  """
  figure, axes = newAxes()
  rng = np.random.default_rng(0)
  for i, (_, colour, values) in enumerate(ensembles):
    mean = values.mean()
    sd = values.std(ddof=1) if len(values) > 1 else 0.0
    axes.fill_between([i - 0.3, i + 0.3], mean - 2 * sd, mean + 2 * sd, color=colour, alpha=0.25, linewidth=0)
    axes.plot([i - 0.3, i + 0.3], [mean, mean], color=colour, linewidth=1.6)
    axes.scatter(i + rng.uniform(-0.15, 0.15, len(values)), values, s=14, color=colour)
  if reference is not None:
    drawReference(axes, np.array([-0.6, len(ensembles) - 0.4]), float(reference), half_width, False)
    axes.legend(loc="best")
  axes.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
  axes.set_xticks(range(len(ensembles)), [name for name, _, _ in ensembles])
  axes.set_xlim(-0.6, len(ensembles) - 0.4)
  axes.set_ylabel(label)
  save(figure, path)
