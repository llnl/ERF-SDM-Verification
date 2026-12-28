"""! @file conftest.py
@brief Shared fixtures: a temporary site file and a temporary case.
"""

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sdmVerify.config import loadCase, loadSite


@pytest.fixture
def site(tmp_path):
  """! @brief A site with its directories under a temporary directory."""
  environ = {
    "ERF_SDM_VERIF_PATH": str(tmp_path / "results"),
    "ERF_SDM_VERIF_SCRATCH": str(tmp_path / "scratch"),
    "ERF_SDM_VERIF_LCBANK": "testbank",
  }
  return loadSite(environ)


@pytest.fixture
def case(tmp_path):
  """! @brief A stochastic layer-2 case with a scalar and a profile metric."""
  directory = tmp_path / "cases" / "layer2" / "toyCase"
  directory.mkdir(parents=True)
  data = {
    "layer": 2,
    "description": "toy case",
    "stochastic": True,
    "inputs": "inputs",
    "members": {"baseline": 50, "test": 5},
    "resources": {"dane": {"nodes": 1, "walltime": "00:30:00"}},
    "metrics": [
      {"name": "water_path", "kind": "scalar", "test": "ensemble"},
      {"name": "qc_profile", "kind": "profile", "test": "ensemble", "coordinate": "z"},
    ],
  }
  (directory / "case.yaml").write_text(yaml.safe_dump(data))
  (directory / "inputs").write_text("max_step = 10\n")
  return loadCase(directory)
