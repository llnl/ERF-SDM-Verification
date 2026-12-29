"""! @file test_scheduler.py
@brief Job scripts of Slurm and Flux.
"""

from sdmVerify.config import loadMachine
from sdmVerify.schedulers import JobSpec, schedulerFor


def job(tmp_path, after=None):
  """! @brief A one-node job in a temporary directory."""
  return JobSpec("name", 1, 4, "00:30:00", "pdebug", tmp_path, tmp_path / "out", ["echo hi"], after)


def test_slurm_script(site, tmp_path):
  """! @brief A Slurm script has the bank, the chain dependency, the profile options and the body."""
  text = schedulerFor(loadMachine("matrix"), site).script(job(tmp_path, after=["123"]))
  assert "#SBATCH -A testbank" in text
  assert "#SBATCH --gpus-per-task=1" in text
  assert "#SBATCH --dependency=afterany:123" in text
  assert text.index("source ") < text.index("echo hi")


def test_flux_script(site, tmp_path):
  """! @brief A Flux script gives the time limit in minutes and sources the machine's env.sh."""
  text = schedulerFor(loadMachine("tuolumne"), site).script(job(tmp_path, after=["f1", "f2"]))
  assert "#flux: --time-limit=30m" in text
  assert "#flux: --dependency=afterany:f1\n#flux: --dependency=afterany:f2" in text
  assert "#flux: --bank=testbank" in text
  assert "machines/tuolumne/env.sh" in text
