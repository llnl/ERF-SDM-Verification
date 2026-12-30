# ERF-SDM-Verification

Periodic verification of the super-droplet method (SDM) cloud microphysics in
[`ERF`](https://github.com/erf-model/ERF) on CPU (MPI only), NVIDIA GPU and AMD GPU machines.
The SDM is stochastic, and GPU runs are not bitwise reproducible, so a fixed tolerance on fields
cannot tell a correct run from a wrong one. This workflow instead compares derived quantities
(water paths, precipitation, vertical profiles, size-spectrum moments) with analytic solutions,
laboratory data and baseline ensembles, and reports each case as pass, fail or inconclusive.

Documentation and results: <https://erf-sdm-verification.readthedocs.io>.

## Status

Under construction: the workflow driver, the machine profiles and the case layout exist; the
cases and their baselines are being added.

## Layers

Each cycle tests one `ERF` commit on every machine, in three layers:

1. **SDM regression tests**: the SDM tests and unit tests of the `ERF` test suite, compared with
   machine-specific gold files. They have no stochastic input; GPU runs differ by the order of
   floating-point operations only.
2. **Process tests**: 0D and 1D cases, one per microphysical process (condensation, coalescence,
   sedimentation, freezing, deposition, sublimation, riming, aggregation, melting). Deterministic
   processes are compared with analytic solutions or laboratory data; stochastic processes with
   baseline ensembles.
3. **Simulation tests**: 2D and 3D warm and cold cloud cases (shallow cumulus, cumulus
   congestus, stratocumulus, tropical deep convection), compared with baseline ensembles. Wall
   time and memory are compared with the recent history of each case.

A layer starts on a machine once the previous layer has built and run there without a crash or
a NaN; a failed comparison does not stop the cycle.

## Layout

```
ERF-SDM-Verification/
|-- sdmverify        command-line entry (runs python3 -m sdmVerify)
|-- requirements.txt Python packages
|-- AGENTS.md        guide for AI coding agents working in this repository
|-- sdmVerify/       Python package: settings, cycle state, steps, schedulers, reduction, acceptance, reports
|-- machines/        one directory per machine: profile, module loads, ERF build options, launch line
|-- scripts/         small shell scripts that the jobs run (build, tests, one member, reduction)
|-- cases/           verification cases, one directory per case, grouped by layer
|-- baselines/       reduced baseline ensembles, per machine, case and baseline epoch
|-- docs/            Sphinx documentation and the generated results pages
|-- tests/           unit tests of the package (pytest)
`-- tools/style/     source-hygiene checks
```

## Requirements

- Python 3.10 or newer with the packages of `requirements.txt` (`NumPy` 1.x or 2.x, `SciPy`,
  `Matplotlib`, `PyYAML`, `yt`), for example in a virtual environment named by
  `ERF_SDM_VERIF_VENV`.
- `git`; the modules that `machines/{machine}/env.sh` loads provide the compilers, MPI and
  CMake.
- The environment variables of the installation:

  | Variable | Required | Meaning |
  |---|---|---|
  | `ERF_SDM_VERIF_PATH` | yes | directory shared by every machine: cycle state, metrics, logs, reports |
  | `ERF_SDM_VERIF_SCRATCH` | yes | directory of this machine for `ERF` sources, builds and run directories |
  | `ERF_SDM_VERIF_LCBANK` | yes | scheduler account (bank) of every job |
  | `ERF_SDM_VERIF_GOLD_FILES` | no | gold files of the `ERF` tests, one subdirectory per machine (layer 1) |
  | `ERF_SDM_VERIF_VENV` | no | Python environment activated in every job |
  | `ERF_SDM_VERIF_SUBMIT` | no | command that submits a job script given as `{job_file}` |
  | `ERF_SDM_VERIF_MACHINE` | no | machine name, when `LCHOST` does not give it |
  | `ERF_SDM_VERIF_ERF_REPO` | no | URL of the `ERF` repository |

## Usage

```
source machines/dane/env.sh                      # modules of the machine
./sdmverify info --variables                     # environment variables of an installation
./sdmverify info                                 # machine, directories and cases as read
./sdmverify cycle new --erf-ref development      # start a cycle on the newest commit
./sdmverify tick                                 # advance the cycle on this machine
./sdmverify status                               # state of every step on every machine
./sdmverify report                               # write the results pages
```

`tick` is idempotent: it submits the steps whose inputs are ready, records the jobs it
submitted, and never submits a step twice. A periodic trigger (a Slurm `scrontab` entry, a
self-resubmitting Flux job, or a scheduled CI pipeline) calls it on each machine.

## Machines

Each directory of `machines/` holds the profile of a machine (scheduler, batch queue, ranks and GPUs
per node), its module loads (`env.sh`), its `ERF` build options (`erf.cmake`) and its launch
line (`launch.sh`). A new machine is a new directory:

- `dane`: Intel Sapphire Rapids, 112 cores per node, Slurm.
- `matrix`: NVIDIA H100, 4 GPUs per node, Slurm.
- `tuolumne`: AMD MI300A, 4 APUs per node, Flux.

## Testing

```
python3 -m pytest tests          # unit tests of the package
tools/style/checkAll.sh          # source-hygiene checks
```

## Documentation

The guide is in `docs/` (Sphinx, MyST Markdown): how a cycle runs, the acceptance tests, the
cases, and how to add a case or a machine. The results pages of the latest cycle are generated
into `docs/results/`.

## References

- Shima, S., Kusano, K., Kawano, A., Sugiyama, T., and Kawahara, S. (2009). The super-droplet
  method for the numerical simulation of clouds and precipitation: a particle-based and
  probabilistic microphysics model coupled with a non-hydrostatic model. Q. J. R. Meteorol.
  Soc., 135, 1307-1320. https://doi.org/10.1002/qj.441
