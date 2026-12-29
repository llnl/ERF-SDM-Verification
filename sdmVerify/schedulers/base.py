"""! @file base.py
@brief Job description and the base class of the schedulers.

A JobSpec describes a job independently of the scheduler. A Scheduler writes its script (the
scheduler header, the machine's env.sh, then the body), submits it, and reports the state of
submitted jobs in one vocabulary: queued, running, completed, failed, cancelled, timeout or
unknown.
"""

import shlex
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

## Job states reported by every scheduler.
JOB_STATES = ("queued", "running", "completed", "failed", "cancelled", "timeout", "unknown")

## States after which a job does not change any more.
FINAL_STATES = ("completed", "failed", "cancelled", "timeout")


@dataclass
class JobSpec:
  """! @brief A job, independent of the scheduler.
  @arg name job name
  @arg nodes node count
  @arg ranks MPI rank count of the allocation
  @arg walltime walltime ("HH:MM:SS")
  @arg queue queue name
  @arg workdir directory the job starts in
  @arg output scheduler output file
  @arg body shell lines of the job, after the environment set-up
  @arg after job ids after whose end, in any state, this job starts, or None
  @arg wait_for number of jobs submitted just before this one, in the same step, whose ids go into after
  @arg covers member indices that the job runs, recorded once it is submitted
  """

  name: str
  nodes: int
  ranks: int
  walltime: str
  queue: str
  workdir: Path
  output: Path
  body: list = field(default_factory=list)
  after: list = None
  wait_for: int = 0
  covers: list = field(default_factory=list)


class Scheduler:
  """! @brief Base class of the schedulers; a scheduler module defines a subclass named Scheduler."""

  def __init__(self, machine, site):
    """! @brief Bind a scheduler to a machine and a site.
    @param machine Machine
    @param site Site
    """
    self.machine = machine
    self.site = site

  def header(self, job):
    """! @brief The scheduler directives of a job.
    @param job JobSpec
    @return list of header lines
    """
    raise NotImplementedError

  def submitCommand(self):
    """! @brief The scheduler's own submission command, which prints the job id last.
    @return list of command words
    """
    raise NotImplementedError

  def queryStates(self, job_ids):
    """! @brief Ask the scheduler for the states of jobs.
    @param job_ids job ids
    @return dictionary from job id to state (one of JOB_STATES)
    """
    raise NotImplementedError

  def cancelCommand(self):
    """! @brief The scheduler's command that cancels the jobs given after it.
    @return list of command words
    """
    raise NotImplementedError

  def cancel(self, job_ids):
    """! @brief Cancel jobs.
    @param job_ids job ids
    @return (return code, combined output of the command)
    """
    if not job_ids:
      return 0, ""
    result = subprocess.run([*self.cancelCommand(), *job_ids], capture_output=True, text=True, check=False)
    return result.returncode, (result.stdout + result.stderr).strip()

  def script(self, job):
    """! @brief The full job script.
    @param job JobSpec
    @return script text
    """
    lines = ["#!/bin/bash", *self.header(job), ""]
    lines.append(f"source {shlex.quote(str(self.machine.envScript))} || exit 1")
    workdir = shlex.quote(str(job.workdir))
    lines += ["set -eo pipefail", f"mkdir -p {workdir}", f"cd {workdir}", *job.body]
    return "\n".join(lines) + "\n"

  def writeScript(self, job, path):
    """! @brief Write the job script to a file.
    @param job JobSpec
    @param path file to write
    @return the Path
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(self.script(job))
    path.chmod(0o750)
    return path

  def submit(self, path):
    """! @brief Submit a job script with ERF_SDM_VERIF_SUBMIT or the scheduler's command.
    @param path job script
    @return the job id (the last word that the command prints)
    """
    if self.site.submit_command:
      command = self.site.submit_command.format(job_file=shlex.quote(str(path)))
      result = subprocess.run(command, shell=True, capture_output=True, text=True, check=False)
    else:
      command = [*self.submitCommand(), str(path)]
      result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
      raise RuntimeError(f"submission failed ({command}): {result.stderr.strip()}")
    words = result.stdout.split()
    if not words:
      raise RuntimeError(f"submission printed no job id ({command})")
    return words[-1].split(";")[0]
