"""! @file __init__.py
@brief Steps of a cycle on one machine: the step graph, and one module per step kind.

Step kinds, in dependency order: source, build, layer1, smoke, run, accept. Each kind is a
module of this package with start(ticker, step), and finish(ticker, step, failed_jobs) when the
step runs as jobs. Layer-2 runs wait for layer1; layer-3 runs wait for their smoke run and for
every layer-2 run but those of cases with blocks_layer3: false (multi-day runs); accept waits for
its run.
"""

import importlib

from ..cycleState import Step


def stepModule(kind):
  """! @brief The module of a step kind.
  @param kind step kind
  @return the module
  """
  return importlib.import_module(f"{__name__}.{kind}")


def buildGraph(state, cases, machine):
  """! @brief Add the steps of a cycle on a machine to its state (existing steps are kept).
  @param state MachineState
  @param cases Cases of the cycle
  @param machine machine name
  """
  state.add(Step("source", "source"))
  state.add(Step("build", "build", depends_on=["source"]))
  here = [c for c in cases if c.runsOn(machine)]
  for case in (c for c in here if c.layer == 1):
    state.add(Step("layer1", "layer1", case.name, depends_on=["build"]))
  gate = ["layer1"] if "layer1" in state.steps else ["build"]
  holding = []
  for case in (c for c in here if c.layer == 2):
    run_id = state.add(Step(f"run/{case.name}", "run", case.name, depends_on=gate)).step_id
    if case.extra.get("blocks_layer3", True):
      holding.append(run_id)
  for case in (c for c in here if c.layer == 3):
    deps = list(holding) or list(gate)
    if case.smoke_steps > 0:
      deps.append(state.add(Step(f"smoke/{case.name}", "smoke", case.name, depends_on=["build"])).step_id)
    state.add(Step(f"run/{case.name}", "run", case.name, depends_on=deps))
  for case in (c for c in here if c.layer in (2, 3)):
    state.add(Step(f"accept/{case.name}", "accept", case.name, depends_on=[f"run/{case.name}"]))
