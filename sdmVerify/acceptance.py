"""! @file acceptance.py
@brief Acceptance tests on reduced metrics: pass (green), inconclusive (orange), fail (red).

Tests, per metric (case.yaml, metrics[].test):

- reference: the test members, or their mean for a stochastic case, against a reference value
  or curve, with a relative tolerance. Within the tolerance green, within twice orange.
- invariant: every member on its own against an expected value (a conserved quantity).
- baseline: the test mean against the baseline mean with a relative tolerance (cases whose
  output does not depend on the seed, where runs differ by round-off only).
- ensemble: the test members against the baseline members. A scalar takes a two-sided t test on
  the mean, with the baseline standard deviation, and an F test on the variance (Bonferroni over the two). A curve takes
  the largest deviation of the test mean from the baseline mean over the curve, in standard
  errors of the difference, and calibrates it on subsets of the baseline members held out
  against the rest (as many members as the test has, leaving at least MIN_BASELINE_MEMBERS).

Each case controls its family-wise false-alarm rate: a p value below CASE_ALPHA divided by the
number of ensemble tests of the case is orange, below GROSS_ALPHA red. An orange case is rerun
with more test members; orange again after the rerun is red. A deviation above GROSS_FACTOR
times the largest one seen in the calibration is red at once.
"""

import numpy as np
from scipy import stats

## Family-wise false-alarm rate of one case.
CASE_ALPHA = 0.01

## p value below which a single run is red without a rerun.
GROSS_ALPHA = 1.0e-6

## Curve deviation, relative to the largest of the calibration, that is red without a rerun.
GROSS_FACTOR = 2.0

## Baseline subsets drawn to calibrate a curve deviation.
CALIBRATION_DRAWS = 2000

## Fraction of the largest baseline standard deviation of a curve used as its floor.
SIGMA_FLOOR = 0.01

## Minimum baseline members for an ensemble test.
MIN_BASELINE_MEMBERS = 5


def stack(members, name):
  """! @brief The values of a metric over members, one row per member.
  @param members list of metric dictionaries
  @param name metric name
  @return 2-d array (members, points); a scalar has one point
  """
  return np.array([np.atleast_1d(m[name]) for m in members], dtype=float)


def toleranceStatus(error, tolerance):
  """! @brief Colour of a relative error against a tolerance.
  @param error relative error
  @param tolerance relative tolerance
  @return green, orange or red
  """
  if error <= tolerance:
    return "green"
  return "orange" if error <= 2 * tolerance else "red"


def relativeError(values, reference, scale=None):
  """! @brief Largest relative deviation of values from a reference, over the points.
  @param values array of points
  @param reference reference array (same shape) or scalar
  @param scale magnitude that divides the deviation; the largest magnitude of the reference when None
  @return relative error
  """
  reference = np.broadcast_to(np.asarray(reference, dtype=float), np.shape(values))
  if scale is None:
    scale = np.abs(reference).max()
  return float(np.abs(np.asarray(values) - reference).max() / max(scale, np.finfo(float).tiny))


def referenceTest(test, reference, tolerance, stochastic, scale=None):
  """! @brief Test members against a reference value or curve.
  @param test 2-d array (members, points)
  @param reference reference value or curve
  @param tolerance relative tolerance
  @param stochastic compare the member mean when True, every member when False
  @param scale magnitude that divides the deviation, or None (see relativeError)
  @return result dictionary
  """
  if stochastic:
    error = relativeError(test.mean(axis=0), reference, scale)
  else:
    error = max(relativeError(row, reference, scale) for row in test)
  return {"status": toleranceStatus(error, tolerance), "error": error, "tolerance": tolerance}


def scalarEnsembleTest(test, baseline, alpha):
  """! @brief t test on the mean and F test on the variance of a scalar.
  @param test 1-d array of test values
  @param baseline 1-d array of baseline values
  @param alpha significance level of this test
  @return result dictionary
  """
  n_t, n_b = len(test), len(baseline)
  mean_b, sd_b = baseline.mean(), baseline.std(ddof=1)
  if sd_b == 0.0:
    same = bool(np.allclose(test, mean_b, rtol=1e-12, atol=0.0))
    return {"status": "green" if same else "red", "p_mean": 1.0 if same else 0.0, "p_var": 1.0}
  t_value = (test.mean() - mean_b) / (sd_b * np.sqrt(1.0 / n_t + 1.0 / n_b))
  p_mean = float(2.0 * stats.t.sf(abs(t_value), df=n_b - 1))
  p_var = 1.0
  if n_t >= 3:
    ratio = test.var(ddof=1) / sd_b**2
    tail = stats.f.sf(ratio, n_t - 1, n_b - 1) if ratio > 1 else stats.f.cdf(ratio, n_t - 1, n_b - 1)
    p_var = float(min(1.0, 2.0 * tail))
  p = min(1.0, 2.0 * min(p_mean, p_var))
  status = "green" if p >= alpha else ("red" if p < GROSS_ALPHA else "orange")
  return {"status": status, "p_mean": p_mean, "p_var": p_var, "t": float(t_value)}


def curveDeviation(test_mean, n_test, baseline):
  """! @brief Largest deviation of a test mean from the baseline mean, in standard errors of the difference.
  @param test_mean mean curve of the test members
  @param n_test number of test members
  @param baseline 2-d array (members, points)
  @return deviation
  """
  sd = baseline.std(axis=0, ddof=1)
  sd = np.maximum(sd, SIGMA_FLOOR * sd.max() + np.finfo(float).tiny)
  error = sd * np.sqrt(1.0 / n_test + 1.0 / len(baseline))
  return float((np.abs(test_mean - baseline.mean(axis=0)) / error).max())


def curveEnsembleTest(test, baseline, alpha, seed=0):
  """! @brief Largest normalized deviation of a curve, calibrated on baseline subsets.
  @param test 2-d array (members, points)
  @param baseline 2-d array (members, points)
  @param alpha significance level of this test
  @param seed seed of the subset draws
  @return result dictionary
  """
  n_t, n_b = len(test), len(baseline)
  observed = curveDeviation(test.mean(axis=0), n_t, baseline)
  held_size = min(n_t, n_b - MIN_BASELINE_MEMBERS)
  rng = np.random.default_rng(seed)
  draws = []
  for _ in range(CALIBRATION_DRAWS):
    pick = rng.permutation(n_b)
    held, rest = pick[:held_size], pick[held_size:]
    draws.append(curveDeviation(baseline[held].mean(axis=0), held_size, baseline[rest]))
  draws = np.array(draws)
  p = float((np.count_nonzero(draws >= observed) + 1) / (len(draws) + 1))
  status = "green" if p >= alpha else "orange"
  if observed > GROSS_FACTOR * draws.max():
    status = "red"
  return {"status": status, "p": p, "deviation": observed, "calibration_max": float(draws.max())}


def evaluateCase(case, test_members, baseline_members, reference=None, replicated=False):
  """! @brief Apply the acceptance tests of a case.
  @param case Case
  @param test_members list of metric dictionaries of the test members
  @param baseline_members list of metric dictionaries of the baseline members, or None
  @param reference dictionary from metric name to reference value or curve, or None
  @param replicated True when the test members include a rerun after an orange result
  @return (case colour, dictionary from metric name to result)
  """
  results = {}
  n_ensemble = sum(1 for m in case.metrics if m.test == "ensemble")
  alpha = CASE_ALPHA / max(n_ensemble, 1)
  for metric in case.metrics:
    test = stack(test_members, metric.name)
    if metric.test in ("reference", "invariant"):
      value = metric.reference if reference is None else reference.get(metric.name, metric.reference)
      if value is None:
        results[metric.name] = {"status": "grey", "message": "no reference"}
        continue
      stochastic = case.stochastic and metric.test == "reference"
      results[metric.name] = referenceTest(test, value, metric.tolerance, stochastic, metric.scale)
      continue
    if not baseline_members:
      results[metric.name] = {"status": "grey", "message": "no baseline"}
      continue
    base = stack(baseline_members, metric.name)
    if metric.test == "baseline":
      error = relativeError(test.mean(axis=0), base.mean(axis=0), metric.scale)
      results[metric.name] = {"status": toleranceStatus(error, metric.tolerance), "error": error}
    elif len(base) < MIN_BASELINE_MEMBERS or (test.shape[1] > 1 and len(base) < MIN_BASELINE_MEMBERS + 1):
      results[metric.name] = {"status": "grey", "message": f"{len(base)} baseline members"}
    elif test.shape[1] == 1:
      results[metric.name] = scalarEnsembleTest(test[:, 0], base[:, 0], alpha)
    else:
      results[metric.name] = curveEnsembleTest(test, base, alpha)
  colours = [r["status"] for r in results.values()]
  if replicated:
    colours = ["red" if c == "orange" else c for c in colours]
  ran = [c for c in colours if c != "grey"]
  if not ran:
    return "grey", results
  order = ("green", "orange", "red")
  return max(ran, key=order.index), results


def performanceStatus(value, history, window=10, min_history=3):
  """! @brief Colour of a time or memory value against the recent history of a case.

  Orange when the value exceeds the median of the last runs by more than three median absolute
  deviations and 10 %; red above 1.5 times the median. Grey without enough history.
  @param value current value
  @param history earlier values, oldest first
  @param window number of recent values used
  @param min_history fewest values needed
  @return (colour, ratio to the median)
  """
  recent = np.asarray(history[-window:], dtype=float)
  if value is None or len(recent) < min_history:
    return "grey", None
  median = float(np.median(recent))
  mad = float(np.median(np.abs(recent - median)))
  ratio = value / median
  if ratio > 1.5:
    return "red", ratio
  if value > median + max(3.0 * mad, 0.1 * median):
    return "orange", ratio
  return "green", ratio
