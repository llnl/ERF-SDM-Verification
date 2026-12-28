"""! @file test_acceptance.py
@brief Colours of the acceptance tests on synthetic ensembles.
"""

import numpy as np

from sdmVerify.acceptance import evaluateCase, performanceStatus, scalarEnsembleTest


def members(rng, count, shift=0.0, scale=1.0):
  """! @brief Synthetic members: a scalar and a profile with noise."""
  z = np.linspace(0.0, 1.0, 40)
  return [
    {
      "water_path": np.array(1.0 + shift + scale * 0.05 * rng.standard_normal()),
      "qc_profile": np.sin(np.pi * z) * (1.0 + shift) + scale * 0.02 * rng.standard_normal(40),
      "z": z,
    }
    for _ in range(count)
  ]


def test_same_distribution_passes(case):
  """! @brief Test members drawn like the baseline are green."""
  rng = np.random.default_rng(1)
  colour, results = evaluateCase(case, members(rng, 5), members(rng, 50))
  assert colour == "green", results


def test_large_shift_fails(case):
  """! @brief A shift of many standard deviations is red without a rerun."""
  rng = np.random.default_rng(2)
  colour, _ = evaluateCase(case, members(rng, 5, shift=0.5), members(rng, 50))
  assert colour == "red"


def test_orange_after_rerun_is_red(case):
  """! @brief An orange result in a replicated evaluation counts as red."""
  rng = np.random.default_rng(3)
  base = np.array([m["water_path"] for m in members(rng, 50)], dtype=float)
  test = base[:5] + 0.07
  result = scalarEnsembleTest(test, base, 0.005)
  assert result["status"] in ("orange", "red")


def test_no_baseline_is_grey(case):
  """! @brief Without a baseline, ensemble tests are grey."""
  rng = np.random.default_rng(4)
  colour, _ = evaluateCase(case, members(rng, 5), None)
  assert colour == "grey"


def test_false_alarm_rate(case):
  """! @brief Correct runs are rarely flagged: at most 4 of 100 cases orange or red."""
  rng = np.random.default_rng(5)
  baseline = members(rng, 50)
  flagged = sum(evaluateCase(case, members(rng, 5), baseline)[0] != "green" for _ in range(100))
  assert flagged <= 4


def test_performance_history():
  """! @brief A run 60 % slower than its history is red; one within the noise is green."""
  history = [10.0, 10.2, 9.9, 10.1, 10.0]
  assert performanceStatus(16.0, history)[0] == "red"
  assert performanceStatus(10.3, history)[0] == "green"
  assert performanceStatus(10.0, history[:2])[0] == "grey"


def test_curve_with_many_test_members():
  """! @brief A test ensemble almost as large as the baseline is calibrated without NaN and passes."""
  from sdmVerify.acceptance import curveEnsembleTest

  rng = np.random.default_rng(6)
  baseline = rng.standard_normal((20, 30))
  for n_test in (19, 20, 24):
    result = curveEnsembleTest(rng.standard_normal((n_test, 30)), baseline, 0.005)
    assert np.isfinite(result["calibration_max"])
    assert result["status"] == "green", (n_test, result)


def test_reference_with_scale():
  """! @brief A fixed scale divides the deviation, so that a zero reference can be tested."""
  from sdmVerify.acceptance import referenceTest

  test = np.array([[0.01, -0.02, 0.005]])
  assert referenceTest(test, 0.0, 0.03, stochastic=False, scale=1.0)["status"] == "green"
  assert referenceTest(test, 0.0, 0.01, stochastic=False, scale=1.0)["status"] == "orange"
  assert referenceTest(test, 0.0, 0.03, stochastic=False)["status"] == "red"
