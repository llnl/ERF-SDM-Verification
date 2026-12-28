# Installation

## Requirements

- Python 3.10 or newer with the packages of `requirements.txt`.
- `git`; the modules of `machines/{machine}/env.sh` (compilers, MPI, CMake, GPU toolkit).
- Read access to the gold files of the ERF test suite for each machine (layer 1).

## Environment variables

An installation is described by environment variables, so that the repository holds no paths
or accounts. `./sdmverify info --variables` lists them.

| Variable | Required | Meaning |
|---|---|---|
| `ERF_SDM_VERIF_PATH` | yes | directory shared by every machine: cycle state, metrics, logs, reports |
| `ERF_SDM_VERIF_SCRATCH` | yes | directory of this machine, on a parallel filesystem, for ERF sources, builds and run directories |
| `ERF_SDM_VERIF_LCBANK` | yes | scheduler account (bank) of every job |
| `ERF_SDM_VERIF_GOLD_FILES` | no | gold files of the ERF tests, with one subdirectory per machine and its `cpu/` or `gpu/` subdirectory; without it layer 1 is grey |
| `ERF_SDM_VERIF_VENV` | no | Python environment that `machines/activatePython.sh` activates in every job |
| `ERF_SDM_VERIF_SUBMIT` | no | command that submits a job script given as `{job_file}` and prints the job id last, instead of `sbatch` or `flux batch` |
| `ERF_SDM_VERIF_MACHINE` | no | machine name, when `LCHOST` does not give it |
| `ERF_SDM_VERIF_ERF_REPO` | no | URL of the ERF repository |

## Python

The Python of the machine's modules (`machines/{machine}/env.sh`) with the packages of
`requirements.txt`, usually in a virtual environment:

```console
source machines/<machine>/env.sh
python3 -m venv /path/to/venv
/path/to/venv/bin/pip install -r requirements.txt
export ERF_SDM_VERIF_VENV=/path/to/venv
```

## Check

```console
./sdmverify info
```

prints the machine, the directories and the cases that run on the machine.

## Periodic trigger

A tick advances the active cycle on one machine and returns within seconds. A periodic
trigger calls it on each machine, for example every 30 minutes:

- Slurm: a `scrontab` entry that runs `scripts/tick.sh <machine>` in a one-core job.
- Flux: a job that runs `scripts/tick.sh <machine>` and resubmits itself with
  `flux batch --begin-time`.
- A scheduled CI pipeline with a runner on each machine.
