"""! @file test_layer1.py
@brief Judging the CTest results of layer 1: a crashed regression test blocks, a failed unit test does not.
"""

from types import SimpleNamespace

from sdmVerify.cycleState import Step
from sdmVerify.steps import layer1


def judge(tmp_path, cases):
  """! @brief Run the layer-1 finish on a JUnit file with the given (name, failed) cases."""
  results = tmp_path / "results"
  results.mkdir()
  body = "".join(
    f'<testcase name="{n}" status="{"fail" if f else "run"}">' + ("<failure/>" if f else "") + "</testcase>"
    for n, f in cases
  )
  (results / "ctest.xml").write_text(f"<testsuite>{body}</testsuite>")
  ticker = SimpleNamespace(paths=SimpleNamespace(caseResults=lambda case: results, build=tmp_path / "build"))
  step = Step("layer1", "layer1", "sdmRegression")
  layer1.finish(ticker, step, [])
  return step


def test_failed_unit_test_does_not_block(tmp_path):
  """! @brief A failed unit test makes the step red and done, so layers 2 and 3 run."""
  step = judge(tmp_path, [("SDM_Box", False), ("Suite.Case", True)])
  assert (step.state, step.status) == ("done", "red")


def test_crashed_regression_test_blocks(tmp_path):
  """! @brief A regression test without a clean log fails the step."""
  step = judge(tmp_path, [("SDM_Box", True), ("Suite.Case", False)])
  assert (step.state, step.status) == ("failed", "red")
