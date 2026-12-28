"""! @file baselines.py
@brief Baseline ensembles: one epoch per machine and case, with its record and sign-off.

An epoch stores the reduced metrics of every baseline member, not only their mean and spread,
in baselines/{machine}/{case}-e{NNN}.npz (each metric as an array with one row per member),
with baselines/{machine}/{case}-e{NNN}.yaml: the ERF commit, the cycle, the date, the member
seeds and the person who signed it off. Acceptance uses the newest signed-off epoch. A new
epoch is made from a baseline cycle by hand; nothing re-baselines on its own.
"""

import time
from pathlib import Path

import numpy as np
import yaml

from .acceptance import evaluateCase
from .config import REPO_ROOT
from .cycleState import writeAtomic
from .reduction import loadMetrics

## Directory of the baseline epochs.
BASELINE_ROOT = REPO_ROOT / "baselines"


def epochFiles(machine, case_name, root=BASELINE_ROOT):
  """! @brief Record files of the epochs of a case on a machine, oldest first.
  @param machine machine name
  @param case_name case name
  @param root baseline directory
  @return list of Paths to .yaml records
  """
  return sorted((Path(root) / machine).glob(f"{case_name}-e[0-9][0-9][0-9].yaml"))


def loadEpoch(record_path):
  """! @brief Read an epoch.
  @param record_path .yaml record of the epoch
  @return (record dictionary, list of metric dictionaries, one per member)
  """
  record = yaml.safe_load(Path(record_path).read_text())
  with np.load(Path(record_path).with_suffix(".npz"), allow_pickle=False) as data:
    arrays = {k: data[k] for k in data.files}
  count = len(record["seeds"])
  members = [{k: v[i] for k, v in arrays.items()} for i in range(count)]
  return record, members


def currentEpoch(machine, case_name, root=BASELINE_ROOT):
  """! @brief The newest signed-off epoch of a case on a machine.
  @param machine machine name
  @param case_name case name
  @param root baseline directory
  @return (record, members), or (None, None) when there is none
  """
  for path in reversed(epochFiles(machine, case_name, root)):
    record = yaml.safe_load(path.read_text())
    if record.get("signed_off_by"):
      return loadEpoch(path)
  return None, None


def saveEpoch(machine, case_name, member_files, seeds, erf_sha, cycle_id, root=BASELINE_ROOT):
  """! @brief Store a new epoch, not yet signed off.
  @param machine machine name
  @param case_name case name
  @param member_files .npz metric files of the members
  @param seeds seeds of the members, in the same order
  @param erf_sha ERF commit of the members
  @param cycle_id cycle that ran them
  @param root baseline directory
  @return path of the record
  """
  members = [loadMetrics(p) for p in member_files]
  names = sorted(set.intersection(*(set(m) for m in members)))
  arrays = {n: np.stack([np.asarray(m[n]) for m in members]) for n in names}
  existing = epochFiles(machine, case_name, root)
  number = int(existing[-1].stem.rsplit("-e", 1)[1]) + 1 if existing else 1
  record_path = Path(root) / machine / f"{case_name}-e{number:03d}.yaml"
  record_path.parent.mkdir(parents=True, exist_ok=True)
  np.savez(record_path.with_suffix(".npz"), **arrays)
  record = {
    "case": case_name,
    "machine": machine,
    "epoch": number,
    "erf_sha": erf_sha,
    "cycle": cycle_id,
    "created": time.strftime("%Y-%m-%d"),
    "seeds": [int(s) for s in seeds],
    "signed_off_by": "",
    "notes": "",
  }
  writeAtomic(record_path, yaml.safe_dump(record, sort_keys=False))
  return record_path


def crossMachineCheck(case, machines, root=BASELINE_ROOT):
  """! @brief Compare the newest epochs of a case on different machines with each other.

  Each pair is tested as a test ensemble against a baseline ensemble. A stochastic case may
  differ between CPU and GPU only by its sampling noise; a red pair holds the epochs back.
  @param case Case
  @param machines machine names
  @param root baseline directory
  @return dictionary from "a/b" to (colour, per-metric results)
  """
  epochs = {}
  for machine in machines:
    paths = epochFiles(machine, case.name, root)
    if paths:
      epochs[machine] = loadEpoch(paths[-1])[1]
  results = {}
  names = sorted(epochs)
  for i, a in enumerate(names):
    for b in names[i + 1 :]:
      results[f"{a}/{b}"] = evaluateCase(case, epochs[a], epochs[b])
  return results
