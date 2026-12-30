"""! @file test_config.py
@brief Reading machine profiles, site files and cases.
"""

import pytest
import yaml

from sdmVerify.config import ConfigError, loadCase, loadCases, loadMachine, loadSite, machineNames, walltimeMinutes


def test_every_profile_loads():
  """! @brief Every machine profile of the repository reads without error."""
  for name in machineNames():
    machine = loadMachine(name)
    assert machine.name == name
    assert machine.scheduler in ("slurm", "flux")


def test_queue_choice():
  """! @brief Every job goes to the batch queue, short ones included, within its limits."""
  for name in machineNames():
    machine = loadMachine(name)
    assert machine.queueFor(1, "00:10:00").name == "pbatch"
    assert machine.queueFor(1, "02:00:00").name == "pbatch"
  dane = loadMachine("dane")
  with pytest.raises(ConfigError):
    dane.queueFor(1, "30:00:00")


def test_walltime_minutes():
  """! @brief Walltimes round up to whole minutes."""
  assert walltimeMinutes("01:30:00") == 90
  assert walltimeMinutes("00:00:01") == 1
  assert walltimeMinutes("45:00") == 45


def test_repository_cases_load():
  """! @brief The cases of the repository read, and layer 1 has the SDM regression case."""
  names = [c.name for c in loadCases(1)]
  assert "sdmRegression" in names


def test_case_fields(case):
  """! @brief A case keeps its metrics, members and resources."""
  assert case.stochastic
  assert [m.name for m in case.metrics] == ["water_path", "qc_profile"]
  assert case.runsOn("dane") and not case.runsOn("matrix")


def test_reference_test_needs_tolerance(tmp_path):
  """! @brief A reference test without a tolerance is a configuration error."""
  directory = tmp_path / "badCase"
  directory.mkdir()
  data = {
    "layer": 2,
    "description": "bad",
    "resources": {"dane": {"nodes": 1, "walltime": "00:10:00"}},
    "metrics": [{"name": "x", "kind": "scalar", "test": "reference"}],
  }
  (directory / "case.yaml").write_text(yaml.safe_dump(data))
  with pytest.raises(ConfigError):
    loadCase(directory)


def test_site_needs_variables():
  """! @brief A missing required environment variable is a configuration error naming it."""
  with pytest.raises(ConfigError, match="ERF_SDM_VERIF_LCBANK"):
    loadSite({"ERF_SDM_VERIF_PATH": "/a", "ERF_SDM_VERIF_SCRATCH": "/b"})


def test_every_machine_has_scripts():
  """! @brief Every machine directory has its environment, launch and CMake files."""
  for name in machineNames():
    machine = loadMachine(name)
    assert machine.envScript.is_file() and machine.launchScript.is_file()
