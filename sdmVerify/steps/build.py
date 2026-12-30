"""! @file build.py
@brief Step build: configure and build ERF with its tests, in one job.

The build directory is keyed by the ERF commit. A build is reused by later cycles when its
build.key matches: a hash of the machine's CMake files and the gold-file directory. build.cycle
names the cycle whose build job is queued or running; another cycle on the same commit waits for it.
"""

import hashlib

from ..config import REPO_ROOT
from ..schedulers import JobSpec
from .common import command


def goldDirectory(machine, site):
  """! @brief The gold-file directory of a machine: its gpu/ or cpu/ subdirectory when present.
  @param machine Machine
  @param site Site
  @return the Path, or None without ERF_SDM_VERIF_GOLD_FILES
  """
  if not site.gold_files_dir:
    return None
  base = site.gold_files_dir / machine.name
  sub = base / ("gpu" if machine.gpus_per_rank > 0 else "cpu")
  return sub if sub.is_dir() else base


def buildKey(machine, gold):
  """! @brief What a build depends on besides the ERF commit.
  @param machine Machine
  @param gold gold-file directory, or an empty string
  @return hex digest of the machine's CMake files and the gold-file directory
  """
  digest = hashlib.sha256()
  for path in (REPO_ROOT / "machines" / machine.name / "erf.cmake", REPO_ROOT / "machines" / "erfCommon.cmake"):
    digest.update(path.read_bytes())
  digest.update(str(gold).encode())
  return digest.hexdigest()[:16]


def start(ticker, step):
  """! @brief Reuse a matching build of an earlier cycle, or submit the build job.
  @param ticker Ticker
  @param step Step
  """
  machine, paths = ticker.machine, ticker.paths
  walltime = machine.build["walltime"]
  gold = goldDirectory(machine, ticker.site) or ""
  key = buildKey(machine, gold)
  exe, key_file = paths.build / "erf_exec.path", paths.build / "build.key"
  if exe.is_file() and exe.read_text().strip() and key_file.is_file() and key_file.read_text().strip() == key:
    step.setState("done", "green", "reused the build of an earlier cycle")
    return
  owner = paths.build / "build.cycle"
  if owner.is_file() and owner.read_text().strip() != ticker.cycle_id:
    step.setState("pending", "grey", f"waiting for the build of cycle {owner.read_text().strip()} ({owner})")
    return
  job = JobSpec(
    name=f"sdmv-build-{ticker.cycle_id}",
    nodes=1,
    ranks=machine.ranks_per_node,
    walltime=walltime,
    queue=machine.queueFor(1, walltime).name,
    workdir=paths.build.parent,
    output=paths.jobs / "build.out",
    body=[
      command(
        "buildERF.sh",
        machine.name,
        paths.source,
        paths.build,
        machine.build["jobs"],
        machine.build["test_ranks"],
        key,
        gold,
      )
    ],
  )
  paths.build.mkdir(parents=True, exist_ok=True)
  owner.write_text(ticker.cycle_id + "\n")
  ticker.submitJobs(step, [job])


def finish(ticker, step, failed_jobs):
  """! @brief The build is done when it found the ERF executable.
  @param ticker Ticker
  @param step Step
  @param failed_jobs ids of jobs that did not complete
  """
  exe, owner = ticker.paths.build / "erf_exec.path", ticker.paths.build / "build.cycle"
  if owner.is_file() and owner.read_text().strip() == ticker.cycle_id:
    owner.unlink()
  if exe.is_file() and exe.read_text().strip():
    step.setState("done", "green", "built")
  else:
    step.setState("failed", "red", f"build failed; see build.log in {ticker.paths.build}")
