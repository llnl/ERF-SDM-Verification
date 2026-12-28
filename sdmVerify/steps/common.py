"""! @file common.py
@brief Directories of a cycle on a machine, member seeds, and the commands that jobs call.

Member seeds are spaced by SEED_SPACING, larger than any rank count, because ERF seeds rank r
with seed + r + 1 and consecutive seeds would share streams across ranks. Test members use
seeds that no baseline member uses.
"""

import shlex

from ..config import REPO_ROOT

## Distance between the seeds of consecutive members; must exceed the rank count of any run.
SEED_SPACING = 1000

## Seed of the first baseline member.
BASE_SEED = 1000

## Offset of the test-member seeds from the baseline-member seeds.
TEST_SEED_OFFSET = 500000

## Directory of the job scripts.
SCRIPTS = REPO_ROOT / "scripts"


def memberSeed(index, test=True):
  """! @brief The ERF random seed of an ensemble member.
  @param index member index, from 0
  @param test True for a test member, False for a baseline member
  @return seed
  """
  return BASE_SEED + (TEST_SEED_OFFSET if test else 0) + index * SEED_SPACING


def command(script, *args):
  """! @brief A shell line that calls a script of scripts/ with quoted arguments.
  @param script script name
  @param args arguments
  @return shell line
  """
  return " ".join([shlex.quote(str(SCRIPTS / script)), *(shlex.quote(str(a)) for a in args)])


class Paths:
  """! @brief Directories of one cycle on one machine."""

  def __init__(self, site, machine, cycle_id, sha):
    """! @brief Derive the directories from the site, the machine and the cycle.
    @param site Site
    @param machine machine name
    @param cycle_id cycle id
    @param sha ERF commit
    """
    self.source = site.scratch / "sources" / f"ERF-{sha[:12]}"
    self.build = site.scratch / "builds" / machine / sha[:12]
    self.runs = site.scratch / "runs" / cycle_id
    self.cycle = site.results_dir / "cycles" / cycle_id
    self.results = self.cycle / machine
    self.jobs = self.results / "jobs"

  @property
  def executable(self):
    """! @brief Shell expression of the ERF executable of the build.
    @return text that a job line expands
    """
    return f'"$(cat {shlex.quote(str(self.build / "erf_exec.path"))})"'

  def caseResults(self, case_name):
    """! @brief Directory of the metrics and logs of a case.
    @param case_name case name
    @return the Path
    """
    return self.results / case_name
