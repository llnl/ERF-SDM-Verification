"""! @file flux.py
@brief Flux: flux batch, flux jobs.

Inside a Flux job (FLUX_JOB_ID set), the commands go to the enclosing instance (flux --parent),
since a batch job runs its own instance.
"""

import os
import subprocess
from typing import ClassVar

from ..config import walltimeMinutes
from .base import Scheduler as BaseScheduler


def fluxCommand():
  """! @brief The flux command, addressed to the system instance also from inside a job.
  @return list of command words
  """
  return ["flux", "--parent"] if os.environ.get("FLUX_JOB_ID") else ["flux"]


class Scheduler(BaseScheduler):
  """! @brief Flux: flux batch, flux jobs."""

  PREFIX = "#flux:"

  ## Flux job states and results mapped onto JOB_STATES.
  STATE_MAP: ClassVar[dict] = {
    "DEPEND": "queued",
    "PRIORITY": "queued",
    "SCHED": "queued",
    "RUN": "running",
    "CLEANUP": "running",
    "COMPLETED": "completed",
    "FAILED": "failed",
    "CANCELED": "cancelled",
    "TIMEOUT": "timeout",
  }

  def header(self, job):
    """! @brief The #flux: directives of a job.
    @param job JobSpec
    @return list of header lines
    """
    lines = [
      f"{self.PREFIX} --job-name={job.name}",
      f"{self.PREFIX} --output={job.output}",
      f"{self.PREFIX} --nodes={job.nodes}",
      f"{self.PREFIX} --time-limit={walltimeMinutes(job.walltime)}m",
      f"{self.PREFIX} --queue={job.queue}",
      f"{self.PREFIX} --bank={self.site.bank}",
    ]
    lines += [f"{self.PREFIX} {option}" for option in self.machine.job_options]
    lines += [f"{self.PREFIX} --dependency=afterany:{job_id}" for job_id in job.after or []]
    return lines

  def submitCommand(self):
    """! @brief flux batch, which prints the job id.
    @return list of command words
    """
    return [*fluxCommand(), "batch"]

  def cancelCommand(self):
    """! @brief flux cancel.
    @return list of command words
    """
    return [*fluxCommand(), "cancel"]

  def queryStates(self, job_ids):
    """! @brief Job states from flux jobs.
    @param job_ids job ids
    @return dictionary from job id to state
    """
    if not job_ids:
      return {}
    command = [*fluxCommand(), "jobs", "-a", "-n", "-o", "{id.f58} {state} {result}", *job_ids]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    states = dict.fromkeys(job_ids, "unknown")
    for line in result.stdout.splitlines():
      words = line.split()
      if len(words) >= 2 and words[0] in states:
        key = words[2] if words[1] == "INACTIVE" and len(words) > 2 else words[1]
        states[words[0]] = self.STATE_MAP.get(key, "unknown")
    return states
