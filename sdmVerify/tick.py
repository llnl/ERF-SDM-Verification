"""! @file tick.py
@brief Starting a cycle, and advancing it on one machine (one tick).

A tick is idempotent and short. Under the machine's tick lock it reads the state of the active
cycle, asks the scheduler about the jobs it submitted, lets the module of each step kind
(sdmVerify/steps) judge the steps whose jobs ended, skips the steps behind a failure, then
starts every step that is ready, each at most once per tick. The state file is saved after
each submission, with the step already marked submitted, so that a tick that dies never submits
a job twice. A job that the scheduler no longer knows counts as ended UNKNOWN_GRACE_SECONDS
after its step was submitted.
"""

import time

import yaml

from . import erfSource
from .config import loadCases
from .cycleState import GREY, MachineState, TickLock, currentCycle, cyclesDir, setCurrentCycle, writeAtomic
from .schedulers import FINAL_STATES, schedulerFor
from .steps import buildGraph, stepModule
from .steps.common import Paths

## Time after the submission after which a job unknown to the scheduler counts as ended.
UNKNOWN_GRACE_SECONDS = 3600


def newCycle(site, ref, machines, mode="test", names=None):
  """! @brief Start a cycle on the commit a ref points to, and make it the active cycle.

  The cycle id is {date}-{sha8}[-baseline], with -2, -3, ... for further cycles of the same day,
  commit and mode. A baseline cycle leaves out layer 1, whose tests have gold files and no
  baselines, and which runs CTest in the build directory that cycles of one commit share.
  @param site Site
  @param ref branch, tag or SHA of ERF
  @param machines machine names
  @param mode test or baseline
  @param names names of the cases of the cycle (default: every case)
  @return cycle id
  """
  cases = loadCases()
  if names:
    unknown = sorted(set(names) - {c.name for c in cases})
    if unknown:
      raise SystemExit(f"no case {', '.join(unknown)}")
    cases = [c for c in cases if c.name in names]
  if mode == "baseline":
    cases = [c for c in cases if c.layer != 1]
  sha = erfSource.resolveCommit(site.erf_repository, ref)
  base = f"{time.strftime('%Y%m%d')}-{sha[:8]}" + ("-baseline" if mode == "baseline" else "")
  cycle_id, count = base, 1
  while (cyclesDir(site.results_dir) / cycle_id).exists():
    count += 1
    cycle_id = f"{base}-{count}"
  cycle_dir = cyclesDir(site.results_dir) / cycle_id
  cycle_dir.mkdir(parents=True)
  erfSource.writeManifest(cycle_dir, site, sha, ref, cases, machines, mode)
  setCurrentCycle(site.results_dir, cycle_id)
  return cycle_id


def cycleId(site, cycle_id=None):
  """! @brief A cycle given by its id, or the active cycle.
  @param site Site
  @param cycle_id cycle id, or None for the active cycle
  @return cycle id
  """
  cycle_id = cycle_id or currentCycle(site.results_dir)
  if cycle_id is None:
    raise SystemExit("no active cycle")
  if not (cyclesDir(site.results_dir) / cycle_id / "manifest.yaml").is_file():
    raise SystemExit(f"no cycle {cycle_id}")
  return cycle_id


def addCases(site, names, cycle_id=None):
  """! @brief Add cases to a cycle; the next tick of each machine adds their steps.
  @param site Site
  @param names case names
  @param cycle_id cycle id, or None for the active cycle
  @return names of the cases added (those already in the cycle are left out)
  """
  cycle_id = cycleId(site, cycle_id)
  cases = {c.name: c for c in loadCases()}
  unknown = sorted(set(names) - set(cases))
  if unknown:
    raise SystemExit(f"no case {', '.join(unknown)}")
  path = cyclesDir(site.results_dir) / cycle_id / "manifest.yaml"
  manifest = yaml.safe_load(path.read_text())
  added = [n for n in names if n not in manifest["cases"]]
  for name in added:
    case = cases[name]
    manifest["cases"][name] = {
      "layer": case.layer,
      "hash": erfSource.fileHash(case.directory / "case.yaml"),
      "added": True,
    }
  writeAtomic(path, yaml.safe_dump(manifest, sort_keys=False))
  return added


class Ticker:
  """! @brief One tick of one machine; the step modules read the cycle through it."""

  def __init__(self, machine, site, submit=True, log=print):
    """! @brief Prepare a tick.
    @param machine Machine
    @param site Site
    @param submit False to write job scripts without submitting them
    @param log function that prints a line
    """
    self.machine = machine
    self.site = site
    self.submit = submit
    self.log = log
    self.scheduler = schedulerFor(machine, site)

  def load(self, cycle_id):
    """! @brief Read the cycle and the state of this machine.
    @param cycle_id cycle id
    @return False when the cycle does not run on this machine
    """
    self.cycle_id = cycle_id
    self.cycle_dir = cyclesDir(self.site.results_dir) / cycle_id
    manifest = yaml.safe_load((self.cycle_dir / "manifest.yaml").read_text())
    if self.machine.name not in manifest["machines"]:
      return False
    self.sha = manifest["erf"]["sha"]
    self.mode = manifest.get("mode", "test")
    self.cases = {c.name: c for c in loadCases() if c.name in manifest["cases"]}
    self.paths = Paths(self.site, self.machine.name, cycle_id, self.sha)
    self.state = MachineState(self.cycle_dir, self.machine.name)
    buildGraph(self.state, list(self.cases.values()), self.machine.name)
    return True

  def run(self, cycle_id=None):
    """! @brief Advance a cycle on this machine.
    @param cycle_id cycle id, or None for the active cycle
    @return the MachineState, or None when there is no active cycle or it does not run here
    """
    with TickLock(self.site.results_dir, self.machine.name) as lock:
      if not lock.acquired:
        self.log("another tick holds the lock")
        return None
      if cycle_id is None and currentCycle(self.site.results_dir) is None:
        self.log("no active cycle")
        return None
      cycle_id = cycleId(self.site, cycle_id)
      if not self.load(cycle_id):
        self.log(f"cycle {cycle_id} does not run on {self.machine.name}")
        return None
      self.updateSubmitted()
      started = set()
      while True:
        self.state.propagateSkips()
        ready = [s for s in self.state.ready() if s.step_id not in started]
        if not ready:
          break
        for step in ready:
          started.add(step.step_id)
          self.start(step)
          self.state.save()
      self.state.save()
      return self.state

  def updateSubmitted(self):
    """! @brief Judge the submitted steps whose jobs have all ended."""
    submitted = [s for s in self.state.steps.values() if s.state == "submitted"]
    states = self.scheduler.queryStates([j for s in submitted for j in s.data.get("pending_jobs", [])])
    now = time.time()
    for step in submitted:
      pending = step.data.get("pending_jobs", [])
      lost = now - step.updated > UNKNOWN_GRACE_SECONDS
      if not all(states.get(j) in FINAL_STATES or (lost and states.get(j) == "unknown") for j in pending):
        continue
      step.data.pop("pending_jobs", None)
      failed = [j for j in pending if states.get(j) != "completed"]
      try:
        stepModule(step.kind).finish(self, step, failed)
      except Exception as error:
        step.setState("failed", GREY, f"judging failed: {type(error).__name__}: {error}")
      if failed:
        step.message += f"; job(s) {', '.join(failed)} did not complete"
      self.log(f"{step.step_id}: {step.state} {step.status} {step.message}")

  def start(self, step):
    """! @brief Start a ready step; an error marks it failed (grey).
    @param step Step
    """
    try:
      stepModule(step.kind).start(self, step)
    except Exception as error:
      step.setState("failed", GREY, f"{type(error).__name__}: {error}")
      self.log(f"{step.step_id}: failed to start: {error}")

  def submitJobs(self, step, jobs):
    """! @brief Write and submit the jobs of a step; a job waits for the earlier jobs at its wait_on positions.
    @param step Step
    @param jobs list of JobSpecs
    """
    new_ids = []
    note = ""
    for number, job in enumerate(jobs):
      if job.wait_on and new_ids:
        job.after = [new_ids[position] for position in job.wait_on]
      script = self.paths.jobs / f"{step.step_id.replace('/', '.')}.{step.attempts}.{number}.sh"
      self.scheduler.writeScript(job, script)
      if not self.submit:
        self.log(f"{step.step_id}: wrote {script}")
        continue
      try:
        job_id = self.scheduler.submit(script)
      except RuntimeError as error:
        if not new_ids:
          raise
        note = f"; {len(jobs) - number} job(s) not submitted: {error}"
        break
      new_ids.append(job_id)
      step.jobs.append(job_id)
      step.data["pending_jobs"] = list(new_ids)
      submitted = step.data.setdefault("submitted_members", [])
      submitted.extend(m for m in job.covers if m not in submitted)
      step.setState("submitted", GREY, f"job(s) {', '.join(new_ids)}")
      self.state.save()
    if new_ids:
      step.message += note
      self.log(f"{step.step_id}: submitted {', '.join(new_ids)}{note}")
