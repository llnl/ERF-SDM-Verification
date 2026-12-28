"""! @file __init__.py
@brief Schedulers, one module each, chosen by the scheduler name of a machine profile.

A scheduler module (slurm.py, flux.py) defines a class Scheduler derived from base.Scheduler.
A new scheduler is a new module; nothing else changes.
"""

import importlib

from ..config import ConfigError
from .base import FINAL_STATES, JOB_STATES, JobSpec

__all__ = ["FINAL_STATES", "JOB_STATES", "JobSpec", "schedulerFor"]


def schedulerFor(machine, site):
  """! @brief The scheduler of a machine.
  @param machine Machine
  @param site Site
  @return a Scheduler
  """
  try:
    module = importlib.import_module(f"{__name__}.{machine.scheduler}")
  except ModuleNotFoundError as error:
    raise ConfigError(f"{machine.name}: no scheduler module {machine.scheduler}") from error
  return module.Scheduler(machine, site)
