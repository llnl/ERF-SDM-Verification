"""! @file config.py
@brief Settings from the environment, machine profiles and cases.

The installation is described by environment variables (SITE_VARIABLES), so that the
repository holds no paths, banks or user names. The repository holds one directory per
machine (machines/{name}/profile.yaml with its scripts) and the cases
(cases/layer{n}/{case}/case.yaml). Every reader checks the keys it needs and names the file
and the key in its error.
"""

import os
from dataclasses import dataclass
from pathlib import Path

import yaml

## Root of the repository (the directory above the package).
REPO_ROOT = Path(__file__).resolve().parent.parent

## Layers of the workflow and the directory names of their cases.
LAYERS = {1: "layer1", 2: "layer2", 3: "layer3"}

## Environment variables of an installation: name, required, meaning.
SITE_VARIABLES = (
  ("ERF_SDM_VERIF_PATH", True, "directory shared by every machine: cycle state, metrics, logs, reports"),
  ("ERF_SDM_VERIF_SCRATCH", True, "directory of this machine for ERF sources, builds and run directories"),
  ("ERF_SDM_VERIF_LCBANK", True, "scheduler account (bank) of every job"),
  ("ERF_SDM_VERIF_GOLD_FILES", False, "gold files of the ERF tests, one subdirectory per machine (layer 1)"),
  ("ERF_SDM_VERIF_VENV", False, "Python environment activated in every job (machines/activatePython.sh)"),
  ("ERF_SDM_VERIF_SUBMIT", False, "command that submits a job script given as {job_file}, instead of the scheduler's"),
  ("ERF_SDM_VERIF_MACHINE", False, "machine name, when LCHOST does not give it"),
  ("ERF_SDM_VERIF_ERF_REPO", False, "URL of the ERF repository (default: the erf-model repository on GitHub)"),
)

## Default ERF repository.
ERF_REPOSITORY = "https://github.com/erf-model/ERF.git"


class ConfigError(Exception):
  """! @brief Missing, unknown or malformed configuration."""


def loadYaml(path):
  """! @brief Read a YAML file into a dictionary.
  @param path file to read
  @return the dictionary (empty for an empty file)
  """
  path = Path(path)
  if not path.is_file():
    raise ConfigError(f"{path}: file not found")
  with path.open() as handle:
    data = yaml.safe_load(handle)
  if data is None:
    return {}
  if not isinstance(data, dict):
    raise ConfigError(f"{path}: expected a mapping at the top level")
  return data


def requireKeys(data, keys, source):
  """! @brief Check that a mapping holds every required key.
  @param data mapping read from a file
  @param keys required keys
  @param source file name for the error message
  """
  missing = [k for k in keys if k not in data]
  if missing:
    raise ConfigError(f"{source}: missing key(s) {', '.join(missing)}")


def walltimeMinutes(walltime):
  """! @brief Convert a walltime "HH:MM:SS" or "MM:SS" into whole minutes, rounded up.
  @param walltime walltime string
  @return minutes
  """
  parts = [int(p) for p in str(walltime).split(":")]
  while len(parts) < 3:
    parts.insert(0, 0)
  hours, minutes, seconds = parts
  return hours * 60 + minutes + (1 if seconds > 0 else 0)


@dataclass
class Queue:
  """! @brief A scheduler queue (partition) and its limits.
  @arg name queue name given to the scheduler
  @arg max_nodes largest node count of one job
  @arg max_walltime longest walltime of one job ("HH:MM:SS")
  """

  name: str
  max_nodes: int
  max_walltime: str


@dataclass
class Machine:
  """! @brief A machine: machines/{name}/profile.yaml and the scripts beside it.
  @arg name machine name (the directory name)
  @arg directory machine directory
  @arg scheduler scheduler module name in sdmVerify/schedulers
  @arg ranks_per_node MPI ranks per node (one per GPU on GPU machines)
  @arg gpus_per_rank GPUs per rank (0 on CPU machines)
  @arg queues debug and batch Queues
  @arg job_options scheduler options of every job
  @arg erf_run_options ERF options added to every run on this machine
  @arg build build settings: jobs, walltime, test_ranks
  @arg arena_safety safety factor of the amrex.the_arena_init_size of every run, sized from its deck (0: none)
  @arg concurrent_runs True when launch.sh takes only its share of the node, so that runs can share a job
  """

  name: str
  directory: Path
  scheduler: str
  ranks_per_node: int
  gpus_per_rank: int
  queues: dict
  job_options: list
  erf_run_options: str
  build: dict
  arena_safety: float = 0.0
  concurrent_runs: bool = False

  @property
  def envScript(self):
    """! @brief Script that loads the machine's modules and variables.
    @return the Path
    """
    return self.directory / "env.sh"

  @property
  def launchScript(self):
    """! @brief Script that launches a parallel run.
    @return the Path
    """
    return self.directory / "launch.sh"

  def queueFor(self, nodes, walltime):
    """! @brief Pick the debug queue when the job fits it, otherwise the batch queue.
    @param nodes node count of the job
    @param walltime walltime of the job ("HH:MM:SS")
    @return the Queue
    """
    minutes = walltimeMinutes(walltime)
    debug = self.queues["debug"]
    if nodes <= debug.max_nodes and minutes <= walltimeMinutes(debug.max_walltime):
      return debug
    batch = self.queues["batch"]
    if nodes > batch.max_nodes or minutes > walltimeMinutes(batch.max_walltime):
      raise ConfigError(f"{self.name}: {nodes} nodes for {walltime} exceed the limits of queue {batch.name}")
    return batch


def machineNames():
  """! @brief Names of every machine with a profile.
  @return sorted list of names
  """
  return sorted(p.parent.name for p in (REPO_ROOT / "machines").glob("*/profile.yaml"))


def loadMachine(name):
  """! @brief Read a machine profile.
  @param name machine name
  @return the Machine
  """
  directory = REPO_ROOT / "machines" / name
  path = directory / "profile.yaml"
  data = loadYaml(path)
  keys = ["scheduler", "ranks_per_node", "gpus_per_rank", "queues", "job_options", "erf_run_options", "build"]
  requireKeys(data, keys, path)
  unknown = sorted(set(data) - set(keys) - {"arena_safety", "concurrent_runs"})
  if unknown:
    raise ConfigError(f"{path}: unknown key(s) {', '.join(unknown)}")
  if float(data.get("arena_safety", 0.0)) < 0:
    raise ConfigError(f"{path}: arena_safety must not be negative")
  queues = {}
  for kind in ("debug", "batch"):
    if kind not in data["queues"]:
      raise ConfigError(f"{path}: queues needs a {kind} entry")
    entry = data["queues"][kind]
    requireKeys(entry, ["name", "max_nodes", "max_walltime"], f"{path} (queues.{kind})")
    queues[kind] = Queue(entry["name"], int(entry["max_nodes"]), str(entry["max_walltime"]))
  requireKeys(data["build"], ["jobs", "walltime", "test_ranks"], f"{path} (build)")
  for script in ("env.sh", "launch.sh", "erf.cmake"):
    if not (directory / script).is_file():
      raise ConfigError(f"{directory}: missing {script}")
  return Machine(
    name=name,
    directory=directory,
    scheduler=data["scheduler"],
    ranks_per_node=int(data["ranks_per_node"]),
    gpus_per_rank=int(data["gpus_per_rank"]),
    queues=queues,
    job_options=list(data["job_options"] or []),
    erf_run_options=data["erf_run_options"] or "",
    build=data["build"],
    arena_safety=float(data.get("arena_safety", 0.0)),
    concurrent_runs=bool(data.get("concurrent_runs", False)),
  )


def currentMachine(name=None):
  """! @brief The machine to act on: the name given, ERF_SDM_VERIF_MACHINE, or LCHOST.
  @param name machine name, or None
  @return the Machine
  """
  name = name or os.environ.get("ERF_SDM_VERIF_MACHINE") or os.environ.get("LCHOST")
  if not name:
    raise ConfigError("no machine given; set ERF_SDM_VERIF_MACHINE or LCHOST, or pass --machine")
  if name not in machineNames():
    raise ConfigError(f"no profile for machine {name}; machines: {', '.join(machineNames())}")
  return loadMachine(name)


@dataclass
class Site:
  """! @brief The installation, from the environment variables SITE_VARIABLES.
  @arg results_dir shared directory: cycle state, manifests, metrics, logs, reports
  @arg scratch scratch directory of this machine
  @arg bank scheduler account of every job
  @arg gold_files_dir gold files of the ERF tests, or None
  @arg submit_command submission command with {job_file}, or None for the scheduler's own
  @arg erf_repository URL of the ERF repository
  """

  results_dir: Path
  scratch: Path
  bank: str
  gold_files_dir: Path = None
  submit_command: str = None
  erf_repository: str = ERF_REPOSITORY


def loadSite(environ=None):
  """! @brief Read the installation from the environment.
  @param environ mapping of environment variables (default: os.environ)
  @return the Site
  """
  environ = os.environ if environ is None else environ
  missing = [name for name, required, _ in SITE_VARIABLES if required and not environ.get(name)]
  if missing:
    raise ConfigError(f"environment variable(s) not set: {', '.join(missing)} (see sdmverify info --variables)")
  gold = environ.get("ERF_SDM_VERIF_GOLD_FILES")
  return Site(
    results_dir=Path(environ["ERF_SDM_VERIF_PATH"]),
    scratch=Path(environ["ERF_SDM_VERIF_SCRATCH"]),
    bank=environ["ERF_SDM_VERIF_LCBANK"],
    gold_files_dir=Path(gold) if gold else None,
    submit_command=environ.get("ERF_SDM_VERIF_SUBMIT") or None,
    erf_repository=environ.get("ERF_SDM_VERIF_ERF_REPO") or ERF_REPOSITORY,
  )


@dataclass
class Metric:
  """! @brief A derived quantity that a case compares.
  @arg name metric name (snake_case), as written by the case's reducer
  @arg kind scalar, profile, series or spectrum
  @arg test reference (against a reference value or curve), invariant (a conserved quantity,
       every run on its own), baseline (against the baseline mean, for seed-independent output)
       or ensemble (against the baseline ensemble)
  @arg tolerance relative tolerance of a reference, invariant or baseline test
  @arg reference reference value or curve of a reference or invariant test, or the name of an
       .npz file in the case directory that holds it under the metric name
  @arg coordinate key of the coordinate of a curve (for example z), written by the reducer
  @arg label axis label with units, for the results pages
  @arg scale fixed magnitude that divides the deviation of a reference, invariant or baseline
       test, for quantities whose natural reference is zero (a difference of fractions); the
       largest magnitude of the reference when None
  @arg value_limits [lower, upper] of the value axis of the metric's figure, or None for the data range
  """

  name: str
  kind: str
  test: str
  tolerance: float = None
  reference: object = None
  coordinate: str = ""
  label: str = ""
  scale: float = None
  value_limits: list = None


## Metric kinds and tests that the acceptance module knows.
METRIC_KINDS = ("scalar", "profile", "series", "spectrum")
METRIC_TESTS = ("reference", "invariant", "baseline", "ensemble")


@dataclass
class Case:
  """! @brief A verification case (cases/layer{n}/{case}/case.yaml).
  @arg name case name (the directory name)
  @arg layer layer number (1, 2 or 3)
  @arg directory case directory
  @arg description one-line description
  @arg processes microphysical processes the case exercises
  @arg stochastic whether the case output depends on the random seed
  @arg inputs ERF input deck; every file of the case directory but case.yaml, reduce.py and
       README.md is copied into the run directory
  @arg erf_options ERF options added to every run of the case
  @arg resources per machine: nodes, ranks, walltime; a machine without an entry skips the case
  @arg members baseline and test member counts
  @arg segments chained jobs per run (restart from the newest checkpoint)
  @arg smoke_steps step count of the smoke run (layer 3), 0 for none
  @arg metrics the Metrics of the case
  @arg extra case-specific settings (for example the CTest regex of layer 1)
  """

  name: str
  layer: int
  directory: Path
  description: str
  processes: list
  stochastic: bool
  inputs: str
  erf_options: str
  resources: dict
  members: dict
  segments: int
  smoke_steps: int
  metrics: list
  extra: dict

  def runsOn(self, machine):
    """! @brief Whether the case runs on a machine.
    @param machine machine name
    @return True when the case has resources for it
    """
    return machine in self.resources


## Keys of case.yaml that map onto Case fields; any other key goes to Case.extra.
CASE_KEYS = (
  "layer",
  "description",
  "processes",
  "stochastic",
  "inputs",
  "erf_options",
  "resources",
  "members",
  "segments",
  "smoke_steps",
  "metrics",
)


def checkPointsPerJob(path, machine, entry, data):
  """! @brief Check resources.{machine}.points_per_job of a case: a split_sweep case, a machine whose launches
  share a job, and runs that fit in the job's nodes together.
  @param path case.yaml
  @param machine machine name
  @param entry resources of the machine
  @param data case.yaml contents
  """
  count = entry["points_per_job"]
  if not data.get("split_sweep"):
    raise ConfigError(f"{path}: resources.{machine}.points_per_job needs split_sweep")
  if not isinstance(count, int) or count < 1:
    raise ConfigError(f"{path}: resources.{machine}.points_per_job must be a whole number of at least 1")
  if count == 1 or machine not in machineNames():
    return
  profile = loadMachine(machine)
  if not profile.concurrent_runs:
    raise ConfigError(f"{path}: resources.{machine}.points_per_job: runs on {machine} cannot share a job")
  nodes = int(entry["nodes"])
  ranks = int(entry.get("ranks", nodes * profile.ranks_per_node))
  if ranks * count > nodes * profile.ranks_per_node:
    raise ConfigError(
      f"{path}: resources.{machine}.points_per_job: {count} runs of {ranks} ranks exceed {nodes} node(s)"
    )


def loadCase(directory):
  """! @brief Read one case.
  @param directory case directory (holds case.yaml)
  @return the Case
  """
  directory = Path(directory)
  path = directory / "case.yaml"
  data = loadYaml(path)
  requireKeys(data, ["layer", "description", "resources"], path)
  metrics = []
  for entry in data.get("metrics") or []:
    requireKeys(entry, ["name", "kind", "test"], f"{path} (metrics)")
    if entry["kind"] not in METRIC_KINDS:
      raise ConfigError(f"{path}: metric {entry['name']}: unknown kind {entry['kind']}")
    if entry["test"] not in METRIC_TESTS:
      raise ConfigError(f"{path}: metric {entry['name']}: unknown test {entry['test']}")
    if entry["test"] in ("reference", "invariant", "baseline") and entry.get("tolerance") is None:
      raise ConfigError(f"{path}: metric {entry['name']}: a {entry['test']} test needs a tolerance")
    limits = entry.get("value_limits")
    if limits is not None:
      numbers = isinstance(limits, list) and len(limits) == 2 and all(isinstance(v, (int, float)) for v in limits)
      if entry["kind"] == "scalar" or not numbers or limits[0] >= limits[1]:
        raise ConfigError(f"{path}: metric {entry['name']}: value_limits must be [lower, upper] of a curve metric")
    metrics.append(Metric(**entry))
  for machine, entry in data["resources"].items():
    requireKeys(entry, ["nodes", "walltime"], f"{path} (resources.{machine})")
    for key in ("point_walltime", "point_segments"):
      if entry.get(key) and not data.get("split_sweep"):
        raise ConfigError(f"{path}: resources.{machine}.{key} needs split_sweep")
      unknown = sorted(set(entry.get(key) or {}) - set(data.get("sweep") or {}))
      if unknown:
        raise ConfigError(f"{path}: resources.{machine}.{key} names no sweep point: {', '.join(unknown)}")
    if any(int(count) < 1 for count in (entry.get("point_segments") or {}).values()):
      raise ConfigError(f"{path}: resources.{machine}.point_segments must be at least 1")
    if "points_per_job" in entry:
      checkPointsPerJob(path, machine, entry, data)
  if float(data.get("peak_super_droplets", 0)) < 0:
    raise ConfigError(f"{path}: peak_super_droplets must not be negative")
  if data.get("sweep") and int(data.get("segments", 1)) > 1:
    raise ConfigError(f"{path}: a case with a sweep cannot have segments")
  environment = data.get("ctest_environment") or {}
  if not isinstance(environment, dict) or not all(isinstance(v, str) for v in environment.values()):
    raise ConfigError(f"{path}: ctest_environment must map variable names to strings")
  return Case(
    name=directory.name,
    layer=int(data["layer"]),
    directory=directory,
    description=data["description"],
    processes=list(data.get("processes") or []),
    stochastic=bool(data.get("stochastic", False)),
    inputs=data.get("inputs", ""),
    erf_options=data.get("erf_options", ""),
    resources=data["resources"],
    members=dict(data.get("members") or {"baseline": 1, "test": 1}),
    segments=int(data.get("segments", 1)),
    smoke_steps=int(data.get("smoke_steps", 0)),
    metrics=metrics,
    extra={k: v for k, v in data.items() if k not in CASE_KEYS},
  )


def loadCases(layer=None):
  """! @brief Read every case, or the cases of one layer.
  @param layer layer number, or None for all
  @return list of Cases, ordered by layer and name
  """
  layers = [layer] if layer else sorted(LAYERS)
  cases = []
  for number in layers:
    root = REPO_ROOT / "cases" / LAYERS[number]
    for path in sorted(root.glob("*/case.yaml")):
      case = loadCase(path.parent)
      if case.layer != number:
        raise ConfigError(f"{path}: layer {case.layer} in a directory of layer {number}")
      cases.append(case)
  return cases
