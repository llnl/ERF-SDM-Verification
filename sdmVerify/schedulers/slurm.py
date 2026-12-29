"""! @file slurm.py
@brief Slurm: sbatch, sacct.
"""

import subprocess
from typing import ClassVar

from .base import Scheduler as BaseScheduler


class Scheduler(BaseScheduler):
  """! @brief Slurm: sbatch, sacct."""

  PREFIX = "#SBATCH"

  ## Slurm job states mapped onto JOB_STATES (the first word of the sacct State field).
  STATE_MAP: ClassVar[dict] = {
    "PENDING": "queued",
    "REQUEUED": "queued",
    "CONFIGURING": "queued",
    "RUNNING": "running",
    "COMPLETING": "running",
    "COMPLETED": "completed",
    "FAILED": "failed",
    "NODE_FAIL": "failed",
    "OUT_OF_MEMORY": "failed",
    "BOOT_FAIL": "failed",
    "PREEMPTED": "cancelled",
    "CANCELLED": "cancelled",
    "TIMEOUT": "timeout",
    "DEADLINE": "timeout",
  }

  def header(self, job):
    """! @brief The #SBATCH directives of a job.
    @param job JobSpec
    @return list of header lines
    """
    lines = [
      f"{self.PREFIX} -J {job.name}",
      f"{self.PREFIX} -N {job.nodes}",
      f"{self.PREFIX} -n {job.ranks}",
      f"{self.PREFIX} -t {job.walltime}",
      f"{self.PREFIX} -p {job.queue}",
      f"{self.PREFIX} -A {self.site.bank}",
      f"{self.PREFIX} -o {job.output}",
    ]
    lines += [f"{self.PREFIX} {option}" for option in self.machine.job_options]
    if job.after:
      lines.append(f"{self.PREFIX} --dependency=afterany:{':'.join(job.after)}")
    return lines

  def submitCommand(self):
    """! @brief sbatch, printing the job id only.
    @return list of command words
    """
    return ["sbatch", "--parsable"]

  def cancelCommand(self):
    """! @brief scancel.
    @return list of command words
    """
    return ["scancel"]

  def queryStates(self, job_ids):
    """! @brief Job states from sacct.
    @param job_ids job ids
    @return dictionary from job id to state
    """
    if not job_ids:
      return {}
    command = ["sacct", "-n", "-P", "-X", "-o", "JobID,State", "-j", ",".join(job_ids)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    states = dict.fromkeys(job_ids, "unknown")
    for line in result.stdout.splitlines():
      job_id, _, state = line.partition("|")
      if job_id in states:
        states[job_id] = self.STATE_MAP.get(state.split()[0] if state else "", "unknown")
    return states
