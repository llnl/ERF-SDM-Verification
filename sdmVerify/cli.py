"""! @file cli.py
@brief Command line of the workflow (sdmverify {command}).

Commands:

- info: the machine, the site and the cases as read.
- cycle new: start a cycle on an ERF ref (test or baseline mode) and make it the active one.
- cycle retry: make a failed or skipped step pending again on this machine (after a fix).
- tick: advance the active cycle on this machine (--no-submit writes the job scripts only).
- status: the state of every step of the active cycle.
- reduce: reduce one run to its metrics (called inside the run jobs).
- plot: run plot.py of a case on one run (called inside the run jobs for the first member).
- figures: write the figures of a case page from the members of a cycle (layer 1: its test pages).
- report: write status.json and the results pages of a cycle.
- baseline save: store the members of a baseline cycle as a new epoch (not signed off).
- gold save: copy the plotfiles of the clean layer-1 tests of the active cycle into a new gold set.
"""

import argparse
import sys
from pathlib import Path

import yaml

from . import __version__
from .baselines import saveEpoch
from .caseFigures import writeCaseFigures, writePlotfileFigures
from .config import REPO_ROOT, SITE_VARIABLES, ConfigError, currentMachine, loadCases, loadSite, machineNames
from .cycleState import MachineState, TickLock, currentCycle, cyclesDir
from .goldFiles import saveGoldFiles
from .layer1Pages import writeLayer1Pages
from .reduction import reduceRun
from .report import writeReport
from .schedulers import FINAL_STATES, schedulerFor
from .steps.build import goldDirectory
from .steps.common import Paths
from .tick import Ticker, addCases, cycleId, newCycle

## Help text of the --cycle options.
CYCLE_HELP = "cycle id (default: the active cycle)"


def commandInfo(args):
  """! @brief Print the environment variables, or the machine, the site and the cases.
  @param args parsed arguments
  """
  if args.variables:
    for name, required, meaning in SITE_VARIABLES:
      print(f"{name:28s} {'required' if required else 'optional'}  {meaning}")
    return
  machine = currentMachine(args.machine)
  site = loadSite()
  print(f"sdmVerify {__version__}; machine {machine.name} ({machine.scheduler}); bank {site.bank}")
  print(f"results {site.results_dir}; scratch {site.scratch}; gold files {site.gold_files_dir}")
  for case in loadCases():
    where = "runs here" if case.runsOn(machine.name) else "not on this machine"
    print(f"  layer {case.layer}  {case.name:32s} {where}: {case.description}")


def commandCycleNew(args):
  """! @brief Start a cycle.
  @param args parsed arguments
  """
  site = loadSite()
  machines = args.machines.split(",") if args.machines else machineNames()
  names = [n.strip() for n in args.cases.split(",") if n.strip()] if args.cases is not None else None
  if names == []:
    raise SystemExit("--cases names no case")
  cycle_id = newCycle(site, args.erf_ref, machines, args.mode, names)
  print(cycle_id)


def commandTick(args):
  """! @brief Advance a cycle (default: the active one) on this machine.
  @param args parsed arguments
  """
  Ticker(currentMachine(args.machine), loadSite(), submit=not args.no_submit).run(args.cycle)


def commandCycleAdd(args):
  """! @brief Add cases to a cycle (default: the active one).
  @param args parsed arguments
  """
  added = addCases(loadSite(), args.cases, args.cycle)
  print(f"added {', '.join(added)}" if added else "every case is already in the cycle")


def commandCycleCancel(args):
  """! @brief Cancel the jobs of a submitted step on this machine and mark it failed.
  @param args parsed arguments
  """
  site, machine = loadSite(), currentMachine(args.machine)
  cycle_id = cycleId(site, args.cycle)
  with TickLock(site.results_dir, machine.name) as lock:
    if not lock.acquired:
      raise SystemExit(f"a tick holds the lock of {machine.name}; try again after it")
    state = MachineState(cyclesDir(site.results_dir) / cycle_id, machine.name)
    step = state.steps.get(args.step)
    if step is None or step.state != "submitted":
      raise SystemExit(f"{machine.name}: step {args.step} is not submitted")
    scheduler = schedulerFor(machine, site)
    states = scheduler.queryStates(list(step.jobs))
    code, output = scheduler.cancel([j for j, s in states.items() if s not in FINAL_STATES])
    if code != 0:
      raise SystemExit(f"{machine.name}: cancelling {', '.join(step.jobs)} failed: {output}")
    jobs = state.cancel(args.step)
    state.save()
  print(f"{machine.name}: cancelled {args.step} (jobs {', '.join(jobs)})")


def commandCycleRetry(args):
  """! @brief Make a failed or skipped step pending again on this machine.
  @param args parsed arguments
  """
  site, machine = loadSite(), currentMachine(args.machine)
  cycle_id = cycleId(site, args.cycle)
  with TickLock(site.results_dir, machine.name) as lock:
    if not lock.acquired:
      raise SystemExit(f"a tick holds the lock of {machine.name}; try again after it")
    state = MachineState(cyclesDir(site.results_dir) / cycle_id, machine.name)
    try:
      reset = state.retry(args.step, redo=args.redo, keep_points=args.keep_points, alone=args.alone)
    except (KeyError, ValueError) as error:
      raise SystemExit(error.args[0]) from None
    state.save()
  print(f"{machine.name}: pending again: {', '.join(reset)}")


def commandGoldSave(args):
  """! @brief Copy the plotfiles of the clean layer-1 tests of a cycle on this machine into a new gold set.
  @param args parsed arguments
  """
  site, machine = loadSite(), currentMachine(args.machine)
  cycle_id = cycleId(site, args.cycle)
  gold = goldDirectory(machine, site)
  if gold is None:
    raise SystemExit("ERF_SDM_VERIF_GOLD_FILES is not set: no gold set to take the test list from")
  ticker = Ticker(machine, site, log=lambda line: None)
  if not ticker.load(cycle_id):
    raise SystemExit(f"cycle {cycle_id} does not run on {machine.name}")
  layer1 = ticker.state.steps.get("layer1")
  if layer1 is None or layer1.state != "done":
    raise SystemExit(f"{machine.name}: layer1 is not done")
  tests = {name for name, colour in layer1.data.get("tests", {}).items() if colour in ("green", "orange")}
  out = Path(args.out) if args.out else site.results_dir / "goldFiles" / ticker.sha[:12]
  out_dir = out / gold.relative_to(site.gold_files_dir)
  copied, missing = saveGoldFiles(ticker.paths.build, gold, out_dir, tests)
  print(f"{machine.name}: {len(copied)} gold plotfiles in {out_dir}; not copied: {len(missing)}")
  for test, plot in missing:
    print(f"  not copied: {test}/{plot}")


def commandStatus(args):
  """! @brief Print the steps of the active cycle on every machine.
  @param args parsed arguments
  """
  site = loadSite()
  cycle_id = args.cycle or currentCycle(site.results_dir)
  if not cycle_id:
    print("no active cycle")
    return
  cycle_dir = cyclesDir(site.results_dir) / cycle_id
  print(f"cycle {cycle_id}")
  for path in sorted(cycle_dir.glob("state.*.json")):
    state = MachineState(cycle_dir, path.stem.split(".", 1)[1])
    print(f"{state.machine}:")
    for step in state.steps.values():
      print(f"  {step.step_id:40s} {step.state:9s} {step.status:6s} {step.message}")


def commandReduce(args):
  """! @brief Reduce one run.
  @param args parsed arguments
  """
  reduceRun(args.case_dir, args.run_dir, args.log, args.out)


def commandPlot(args):
  """! @brief Make the plotfile figures of one run.
  @param args parsed arguments
  """
  writePlotfileFigures(args.case_dir, args.run_dir, args.log, args.out)


def commandFigures(args):
  """! @brief Write the figures of a case page.
  @param args parsed arguments
  """
  site = loadSite()
  cycle_id = args.cycle or currentCycle(site.results_dir)
  cases = {c.name: c for c in loadCases()}
  if args.case not in cases:
    raise ConfigError(f"no case {args.case}")
  out = Path(args.out) if args.out else site.results_dir / "caseFigures"
  case = cases[args.case]
  if case.layer == 1:
    out = out / case.name
    manifest = cyclesDir(site.results_dir) / cycle_id / "manifest.yaml"
    sha = yaml.safe_load(manifest.read_text())["erf"]["sha"]
    source = Paths(site, currentMachine(None).name, cycle_id, sha).source
    written = writeLayer1Pages(case, site.results_dir, cycle_id, source, out, hidden=[site.bank])
  else:
    written = writeCaseFigures(case, site.results_dir, cycle_id, out)
  print(f"{args.case}: {len(written)} files in {out}")


def commandReport(args):
  """! @brief Write the results of a cycle.
  @param args parsed arguments
  """
  site = loadSite()
  cycle_id = args.cycle or currentCycle(site.results_dir)
  out = Path(args.out) if args.out else REPO_ROOT / "docs" / "results"
  status = writeReport(site.results_dir, cycle_id, out, logs=args.logs)
  print(f"cycle {cycle_id}: {'running' if status['running'] else 'finished'}; pages in {out}")


def commandBaselineSave(args):
  """! @brief Store the members of a case from a baseline cycle as a new epoch.
  @param args parsed arguments
  """
  site = loadSite()
  machine = currentMachine(args.machine)
  cycle_dir = cyclesDir(site.results_dir) / args.cycle
  state = MachineState(cycle_dir, machine.name)
  run = state.steps[f"run/{args.case}"]
  members = run.data["members"]
  files = [cycle_dir / machine.name / args.case / f"m{i:03d}.npz" for i, _ in members]
  sha = yaml.safe_load((cycle_dir / "manifest.yaml").read_text())["erf"]["sha"]
  path = saveEpoch(machine.name, args.case, files, [s for _, s in members], sha, args.cycle)
  print(f"wrote {path}; set signed_off_by after review")


def parser():
  """! @brief The argument parser.
  @return argparse.ArgumentParser
  """
  top = argparse.ArgumentParser(prog="sdmverify", description="Verification of the SDM in ERF.")
  top.add_argument("--machine", help="machine name (default: $ERF_SDM_VERIF_MACHINE, then $LCHOST)")
  top.add_argument("--version", action="version", version=__version__)
  sub = top.add_subparsers(dest="command", required=True)
  info = sub.add_parser("info", help="machine, site and cases")
  info.add_argument("--variables", action="store_true", help="list the environment variables of an installation")
  info.set_defaults(func=commandInfo)
  cycle = sub.add_parser("cycle", help="cycles").add_subparsers(dest="action", required=True)
  new = cycle.add_parser("new", help="start a cycle")
  new.add_argument("--erf-ref", default="development", help="ERF branch, tag or SHA")
  new.add_argument("--machines", help="comma-separated machines (default: every profile)")
  new.add_argument("--mode", choices=("test", "baseline"), default="test")
  new.add_argument("--cases", help="comma-separated case names (default: every case)")
  new.set_defaults(func=commandCycleNew)
  add = cycle.add_parser("add", help="add cases to a cycle (the next tick of each machine adds their steps)")
  add.add_argument("cases", nargs="+", help="case names")
  add.add_argument("--cycle", help=CYCLE_HELP)
  add.set_defaults(func=commandCycleAdd)
  cancel = cycle.add_parser("cancel", help="cancel the jobs of a submitted step on this machine and mark it failed")
  cancel.add_argument("step", help="step id, for example run/iceShaft")
  cancel.add_argument("--cycle", help=CYCLE_HELP)
  cancel.set_defaults(func=commandCycleCancel)
  retry = cycle.add_parser("retry", help="make a failed or skipped step pending again on this machine")
  retry.add_argument("step", help="step id, for example build")
  retry.add_argument("--cycle", help=CYCLE_HELP)
  retry_mode = retry.add_mutually_exclusive_group()
  retry_mode.add_argument("--redo", action="store_true", help="also redo a done step and every step after it")
  retry_mode.add_argument(
    "--keep-points", action="store_true", help="keep the sweep points that ran cleanly (split_sweep run steps)"
  )
  retry_mode.add_argument(
    "--alone", action="store_true", help="redo a done step alone; the steps after it keep their state"
  )
  retry.set_defaults(func=commandCycleRetry)
  tick = sub.add_parser("tick", help="advance a cycle on this machine")
  tick.add_argument("--no-submit", action="store_true", help="write job scripts without submitting")
  tick.add_argument("--cycle", help=CYCLE_HELP)
  tick.set_defaults(func=commandTick)
  status = sub.add_parser("status", help="steps of a cycle")
  status.add_argument("--cycle", help="cycle id (default: the active cycle)")
  status.set_defaults(func=commandStatus)
  reduce = sub.add_parser("reduce", help="reduce one run (inside a job)")
  reduce.add_argument("--case-dir", required=True)
  reduce.add_argument("--run-dir", required=True)
  reduce.add_argument("--log", required=True)
  reduce.add_argument("--out", required=True)
  reduce.set_defaults(func=commandReduce)
  plot = sub.add_parser("plot", help="plotfile figures of one run (inside a job)")
  plot.add_argument("--case-dir", required=True)
  plot.add_argument("--run-dir", required=True)
  plot.add_argument("--log", required=True)
  plot.add_argument("--out", required=True)
  plot.set_defaults(func=commandPlot)

  figures = sub.add_parser("figures", help="figures of a case page (layer 1: its test pages)")
  figures.add_argument("--case", required=True, help="case name")
  figures.add_argument("--cycle", help="cycle id (default: the active cycle)")
  figures.add_argument("--out", help="output directory (default: $ERF_SDM_VERIF_PATH/caseFigures)")
  figures.set_defaults(func=commandFigures)

  report = sub.add_parser("report", help="status.json and results pages")
  report.add_argument("--cycle", help="cycle id (default: the active cycle)")
  report.add_argument("--out", help="output directory (default: docs/results)")
  report.add_argument("--logs", action="store_true", help="link the screen output of the members")
  report.set_defaults(func=commandReport)
  baseline = sub.add_parser("baseline", help="baseline epochs").add_subparsers(dest="action", required=True)
  save = baseline.add_parser("save", help="store a case of a baseline cycle as a new epoch")
  save.add_argument("--cycle", required=True)
  save.add_argument("--case", required=True)
  save.set_defaults(func=commandBaselineSave)
  gold = sub.add_parser("gold", help="gold files of the ERF regression tests").add_subparsers(
    dest="action", required=True
  )
  gold_save = gold.add_parser("save", help="copy the clean layer-1 plotfiles of a cycle into a new gold set")
  gold_save.add_argument("--cycle", help=CYCLE_HELP)
  gold_save.add_argument("--out", help="root of the new gold set (default: $ERF_SDM_VERIF_PATH/goldFiles/{ERF sha})")
  gold_save.set_defaults(func=commandGoldSave)
  return top


def main(argv=None):
  """! @brief Run a command.
  @param argv arguments (default: sys.argv)
  @return exit status
  """
  args = parser().parse_args(argv)
  try:
    args.func(args)
  except ConfigError as error:
    print(f"configuration error: {error}", file=sys.stderr)
    return 2
  return 0
