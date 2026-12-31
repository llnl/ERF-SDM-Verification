"""! @file test_cloudReduction.py
@brief Data-log profiles after a restart, water paths, cloud-top heights, missing plotfile fields.
"""

import numpy as np
import pytest

from sdmVerify.cloudReduction import (
  MEAN_COLUMNS,
  cloudStatistics,
  layerThickness,
  readProfileLog,
  topHeight,
  waterPath,
  windowMean,
)

HEIGHTS = np.array([25.0, 75.0, 125.0])


def writeLog(path, blocks):
  """! @brief A mean data log from (time, qc per level) blocks; a block may be cut short."""
  lines = []
  for time, qc in blocks:
    for z, value in zip(HEIGHTS, qc, strict=False):
      row = [time, z] + [0.0] * (len(MEAN_COLUMNS) - 2)
      row[MEAN_COLUMNS.index("rho")] = 1.0
      row[MEAN_COLUMNS.index("qc")] = value
      lines.append(" ".join(f"{v:.6e}" for v in row))
  path.write_text("\n".join(lines) + "\n")


def test_lines_cut_by_a_kill(tmp_path):
  """! @brief A line cut short, and one run into the next line after a restart, are left out."""
  path = tmp_path / "mean"
  writeLog(path, [(0.0, [0.0, 0.0, 0.0]), (60.0, [1e-4, 0.0, 0.0])])
  lines = path.read_text().splitlines()
  cut = lines[3][: len(lines[3]) // 2]
  path.write_text("\n".join([*lines[:3], cut + lines[3], *lines[4:], cut]) + "\n")
  times, _, profiles = readProfileLog(path)
  assert list(times) == [0.0]
  assert np.allclose(profiles["qc"], 0.0)


def test_restart_copies_and_cut_blocks(tmp_path):
  """! @brief A time written twice keeps its last copy; a time cut short by a kill is left out or replaced."""
  path = tmp_path / "mean"
  writeLog(
    path,
    [
      (0.0, [0.0, 0.0, 0.0]),
      (60.0, [1e-4, 0.0, 0.0]),
      (120.0, [9.0, 9.0]),
      (60.0, [2e-4, 0.0, 0.0]),
      (120.0, [3e-4, 1e-4, 0.0]),
      (180.0, [9.0]),
    ],
  )
  times, heights, profiles = readProfileLog(path)
  assert list(times) == [0.0, 60.0, 120.0]
  assert np.allclose(heights, HEIGHTS)
  assert np.allclose(profiles["qc"][:, 0], [0.0, 2e-4, 3e-4])
  assert np.allclose(waterPath(heights, profiles["rho"], profiles["qc"]), [0.0, 10.0, 20.0])
  assert np.allclose(topHeight(heights, profiles["qc"], 5e-5), [0.0, 25.0, 75.0])
  assert np.isclose(windowMean(times, profiles["qc"][:, 0], 60.0, 120.0), 2.5e-4)


def test_layer_thickness_of_a_stretched_grid():
  """! @brief Thicknesses follow from the cell centres, from the ground up."""
  assert np.allclose(layerThickness([25.0, 75.0, 150.0]), [50.0, 50.0, 100.0])


def test_missing_plotfile_field(tmp_path):
  """! @brief A plotfile without a requested field stops the reduction instead of counting the field as zero."""
  (tmp_path / "plt00000").mkdir()
  (tmp_path / "plt00000" / "Header").write_text("HyperCLaw-V1.1\n3\nqc\nz_velocity\nqrain\n3\n")
  with pytest.raises(KeyError, match="rain_accum"):
    cloudStatistics(tmp_path)
