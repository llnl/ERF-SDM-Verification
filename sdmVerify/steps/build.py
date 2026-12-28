"""! @file build.py
@brief Step build: configure and build ERF with its tests, in one job.
"""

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


def start(ticker, step):
  """! @brief Submit the build job.
  @param ticker Ticker
  @param step Step
  """
  machine, paths = ticker.machine, ticker.paths
  walltime = machine.build["walltime"]
  gold = goldDirectory(machine, ticker.site) or ""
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
        "buildERF.sh", machine.name, paths.source, paths.build, machine.build["jobs"], machine.build["test_ranks"], gold
      )
    ],
  )
  ticker.submitJobs(step, [job])


def finish(ticker, step, failed_jobs):
  """! @brief The build is done when it found the ERF executable.
  @param ticker Ticker
  @param step Step
  @param failed_jobs ids of jobs that did not complete
  """
  exe = ticker.paths.build / "erf_exec.path"
  if exe.is_file() and exe.read_text().strip():
    step.setState("done", "green", "built")
  else:
    step.setState("failed", "red", f"build failed; see build.log in {ticker.paths.build}")
