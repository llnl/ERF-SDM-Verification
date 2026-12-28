"""! @file test_goldFiles.py
@brief A new gold set holds the plotfiles of the clean tests that the current gold set holds."""

import pytest

from sdmVerify.goldFiles import goldEntries, saveGoldFiles


def test_save_gold_files(tmp_path):
  """! @brief Clean tests with a plotfile in the build are copied; others are listed as not copied."""
  gold, build, out = tmp_path / "gold", tmp_path / "build", tmp_path / "new" / "dane"
  for test in ("SDM_A", "SDM_B", "SDM_C"):
    (gold / test / "plt00010").mkdir(parents=True)
  for test in ("SDM_A", "SDM_B"):
    plot = build / "Tests" / "test_files" / test / "plt00010"
    plot.mkdir(parents=True)
    (plot / "Header").write_text(test)
  copied, missing = saveGoldFiles(build, gold, out, tests={"SDM_A", "SDM_C"})
  assert copied == [("SDM_A", "plt00010")]
  assert missing == [("SDM_B", "plt00010"), ("SDM_C", "plt00010")]
  assert (out / "SDM_A" / "plt00010" / "Header").read_text() == "SDM_A"
  assert goldEntries(out) == [("SDM_A", "plt00010")]
  with pytest.raises(FileExistsError):
    saveGoldFiles(build, gold, out, tests={"SDM_A"})
