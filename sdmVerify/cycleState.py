"""! @file cycleState.py
@brief State of a cycle: its steps on each machine, kept in JSON files, and the tick lock.

A cycle tests one ERF commit. Its directory, results_dir/cycles/{cycle_id}, holds the manifest
(manifest.yaml), one state file per machine (state.{machine}.json) and one subdirectory per
machine for reduced data and logs. The file results_dir/current names the active cycle.

The state of a machine is a list of steps. A step has a kind (source, build, layer1, smoke,
run, accept), the ids of the steps it depends on, its jobs, a state and a status:

- state: pending, submitted, done, failed or skipped. A step runs once every dependency is
  done; a failed or skipped dependency skips it.
- status: the colour of the result, green (pass), orange (inconclusive), red (fail) or grey
  (not run, or an infrastructure failure).

Writes are atomic (write to a temporary file, then rename), so that a reader never sees a
partial file. The tick lock is a directory, made with mkdir, which is atomic on NFS as well.
"""

import json
import os
import shutil
import socket
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

## States of a step.
STEP_STATES = ("pending", "submitted", "done", "failed", "skipped")

## Status colours of a result, from best to worst; grey is set apart (not a result).
STATUS_ORDER = ("green", "orange", "red")

## Status of a step that did not run, or failed for a reason outside the code under test.
GREY = "grey"

## Age in seconds after which a tick lock counts as abandoned.
LOCK_STALE_SECONDS = 3600


def writeAtomic(path, text):
  """! @brief Write a file so that readers see the old or the new content, never a part.
  @param path file to write
  @param text content
  """
  path = Path(path)
  path.parent.mkdir(parents=True, exist_ok=True)
  temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
  temporary.write_text(text)
  temporary.replace(path)


def worstStatus(statuses):
  """! @brief The worst colour of a set of results; grey when none ran.
  @param statuses iterable of colours
  @return colour
  """
  ran = [s for s in statuses if s in STATUS_ORDER]
  if not ran:
    return GREY
  return max(ran, key=STATUS_ORDER.index)


@dataclass
class Step:
  """! @brief One step of a cycle on one machine.
  @arg step_id unique id within the machine, for example "run/layer2/coalescenceGolovin"
  @arg kind source, build, layer1, smoke, run or accept
  @arg case case name, or "" for steps that belong to no case
  @arg depends_on ids of the steps that must be done first
  @arg state one of STEP_STATES
  @arg status green, orange, red or grey
  @arg jobs scheduler job ids, in submission order
  @arg attempts submissions so far (a rerun with more members counts as one)
  @arg message one-line explanation of the state or status
  @arg updated time of the last change (seconds since the epoch)
  @arg data step-specific values (member seeds, run directories, metrics file)
  """

  step_id: str
  kind: str
  case: str = ""
  depends_on: list = field(default_factory=list)
  state: str = "pending"
  status: str = GREY
  jobs: list = field(default_factory=list)
  attempts: int = 0
  message: str = ""
  updated: float = 0.0
  data: dict = field(default_factory=dict)

  def setState(self, state, status=None, message=None):
    """! @brief Change the state, and optionally the status and the message.
    @param state new state
    @param status new status, or None to keep it
    @param message new message, or None to keep it
    """
    if state not in STEP_STATES:
      raise ValueError(f"unknown step state {state}")
    self.state = state
    if status is not None:
      self.status = status
    if message is not None:
      self.message = message
    self.updated = time.time()


class MachineState:
  """! @brief The steps of a cycle on one machine, read from and written to its state file."""

  def __init__(self, cycle_dir, machine):
    """! @brief Bind to the state file of a machine; read it when it exists.
    @param cycle_dir directory of the cycle
    @param machine machine name
    """
    self.path = Path(cycle_dir) / f"state.{machine}.json"
    self.machine = machine
    self.steps = {}
    if self.path.is_file():
      data = json.loads(self.path.read_text())
      for entry in data["steps"]:
        step = Step(**entry)
        self.steps[step.step_id] = step

  def add(self, step):
    """! @brief Add a step unless a step of the same id exists.
    @param step Step
    @return the step held in the state
    """
    return self.steps.setdefault(step.step_id, step)

  def ready(self):
    """! @brief Pending steps whose dependencies are all done.
    @return list of Steps
    """
    return [
      s
      for s in self.steps.values()
      if s.state == "pending" and all(self.steps[d].state == "done" for d in s.depends_on)
    ]

  def propagateSkips(self):
    """! @brief Skip every pending step with a failed or skipped dependency.
    @return number of steps skipped
    """
    skipped = 0
    changed = True
    while changed:
      changed = False
      for step in self.steps.values():
        if step.state != "pending":
          continue
        blocked = [d for d in step.depends_on if self.steps[d].state in ("failed", "skipped")]
        if blocked:
          step.setState("skipped", GREY, f"not run: {blocked[0]} did not succeed")
          skipped += 1
          changed = True
    return skipped

  def retry(self, step_id, redo=False, keep_points=False, alone=False):
    """! @brief Make a failed or skipped step pending again, with the steps it had skipped.

    The step loses its jobs and step-specific data and keeps its attempt count; each step that
    was skipped because of it, directly or through other skipped steps, becomes pending too.
    With keep_points the step's data marks it resumed, so that a run step keeps the sweep points that
    ran cleanly.
    With redo, a done step may be retried as well, and every step that depends on it, directly or
    not, becomes pending whatever its state (after a fix that changes what the step produced).
    With alone, a done step is retried and the steps after it keep their state (after a change that
    only adds to what the step writes, which no later step reads).
    @param step_id id of the step
    @param redo True to also retry a done step and everything after it
    @param keep_points True to keep the sweep points of a split_sweep run step that ran cleanly
    @param alone True to retry a done step without the steps after it
    @return ids of the steps made pending
    """
    step = self.steps.get(step_id)
    if step is None:
      raise KeyError(f"{self.machine}: no step {step_id}")
    allowed = ("done",) if alone else ("failed", "skipped", "done") if redo else ("failed", "skipped")
    if step.state not in allowed:
      raise ValueError(f"{self.machine}: step {step_id} is {step.state}, not {' or '.join(allowed)}")
    reset = [step_id]
    changed = not alone
    while changed:
      changed = False
      for other in self.steps.values():
        follows = any(d in reset for d in other.depends_on)
        if other.step_id not in reset and follows and (redo or other.state == "skipped"):
          reset.append(other.step_id)
          changed = True
    running = [name for name in reset if self.steps[name].state == "submitted"]
    if running:
      raise ValueError(f"{self.machine}: {', '.join(running)} still running; wait for the jobs or cancel them")
    for name in reset:
      target = self.steps[name]
      target.jobs, target.data = [], ({"resume": True} if name == step_id and keep_points else {})
      target.setState("pending", GREY, "retried")
    return reset

  def cancel(self, step_id):
    """! @brief Mark a submitted step failed after its jobs were cancelled; the next tick skips the steps after it.
    @param step_id id of the step
    @return job ids of the step
    """
    step = self.steps.get(step_id)
    if step is None:
      raise KeyError(f"{self.machine}: no step {step_id}")
    if step.state != "submitted":
      raise ValueError(f"{self.machine}: step {step_id} is {step.state}, not submitted")
    jobs = list(step.jobs)
    step.setState("failed", GREY, "cancelled")
    return jobs

  def finished(self):
    """! @brief Whether every step has reached done, failed or skipped.
    @return True when nothing is pending or submitted
    """
    return all(s.state in ("done", "failed", "skipped") for s in self.steps.values())

  def save(self):
    """! @brief Write the state file."""
    data = {"machine": self.machine, "steps": [asdict(s) for s in self.steps.values()]}
    writeAtomic(self.path, json.dumps(data, indent=1) + "\n")


class TickLock:
  """! @brief Lock that keeps two ticks of one machine from overlapping.

  Use as a context manager. The lock directory holds a file with the host, the process id and
  the time; a lock older than LOCK_STALE_SECONDS is taken over, since a tick that held it that
  long has died. A lock directory that cannot be removed on release (a network filesystem may
  still list the deleted file) is renamed out of the way and removed by a later lock.
  """

  def __init__(self, results_dir, machine):
    """! @brief Name the lock of a machine.
    @param results_dir results directory of the site
    @param machine machine name
    """
    self.path = Path(results_dir) / "locks" / f"tick.{machine}"
    self.acquired = False

  def __enter__(self):
    """! @brief Take the lock.
    @return the lock; its acquired member says whether it was taken
    """
    self.path.parent.mkdir(parents=True, exist_ok=True)
    for released in self.path.parent.glob(f"{self.path.name}.released.*"):
      shutil.rmtree(released, ignore_errors=True)
    try:
      self.path.mkdir()
    except FileExistsError:
      if time.time() - self.path.stat().st_mtime < LOCK_STALE_SECONDS:
        return self
      self.path.touch()
    info = f"{socket.gethostname()} {os.getpid()} {time.time():.0f}\n"
    (self.path / "owner").write_text(info)
    self.acquired = True
    return self

  def __exit__(self, *exc):
    """! @brief Release the lock if this tick holds it."""
    if self.acquired:
      (self.path / "owner").unlink(missing_ok=True)
      try:
        self.path.rmdir()
      except OSError:
        self.path.rename(self.path.with_name(f"{self.path.name}.released.{os.getpid()}.{time.time():.0f}"))
      self.acquired = False
    return False


def cyclesDir(results_dir):
  """! @brief Directory that holds every cycle.
  @param results_dir results directory of the site
  @return the Path
  """
  return Path(results_dir) / "cycles"


def currentCycle(results_dir):
  """! @brief The id of the active cycle, or None.
  @param results_dir results directory of the site
  @return cycle id or None
  """
  path = Path(results_dir) / "current"
  return path.read_text().strip() if path.is_file() else None


def setCurrentCycle(results_dir, cycle_id):
  """! @brief Make a cycle the active one.
  @param results_dir results directory of the site
  @param cycle_id cycle id
  """
  writeAtomic(Path(results_dir) / "current", cycle_id + "\n")
