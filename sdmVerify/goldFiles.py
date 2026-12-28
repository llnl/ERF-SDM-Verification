"""! @file goldFiles.py
@brief The workflow's own gold files of the ERF regression tests, taken from a layer-1 run.

ERF compares the plotfile {test}/{plotfile} of each regression test with the same path under the
gold-file directory (ERF_TEST_GOLD_FILES_DIRECTORY). After a layer-1 run whose tests all ran
cleanly, save copies the plotfile of every test that the current gold files hold from the build
directory into {out}/{machine}[/gpu|/cpu]/{test}/{plotfile}, the layout that
ERF_SDM_VERIF_GOLD_FILES expects, so that later cycles compare with this commit and toolchain.
"""

import shutil
from pathlib import Path


def goldEntries(gold_dir):
  """! @brief The (test, plotfile) pairs of a gold-file directory of one machine.
  @param gold_dir directory with one subdirectory per test, each holding plotfile directories
  @return sorted list of (test name, plotfile name)
  """
  return sorted(
    (test.name, plot.name)
    for test in Path(gold_dir).iterdir()
    if test.is_dir()
    for plot in test.iterdir()
    if plot.is_dir() and plot.name.startswith("plt")
  )


def saveGoldFiles(build_dir, gold_dir, out_dir, tests):
  """! @brief Copy the plotfiles of the given tests from the build directory into a new gold set.
  @param build_dir ERF build directory of the layer-1 run
  @param gold_dir current gold-file directory of the machine (gives the plotfile of each test)
  @param out_dir new gold-file directory of the machine; must not exist yet
  @param tests names of the tests to copy (those that ran cleanly)
  @return (copied (test, plotfile) pairs, pairs of the gold set not copied)
  """
  out_dir = Path(out_dir)
  if out_dir.exists():
    raise FileExistsError(f"{out_dir} exists; a gold set is written once")
  copied, missing = [], []
  for test, plot in goldEntries(gold_dir):
    source = Path(build_dir) / "Tests" / "test_files" / test / plot
    if test in tests and source.is_dir():
      shutil.copytree(source, out_dir / test / plot)
      copied.append((test, plot))
    else:
      missing.append((test, plot))
  return copied, missing
