# Guide for AI coding agents

This file tells an AI coding agent (and its user) what it needs to work in this repository:
what the code does, how it is laid out, how to run and test it, and the rules that every
change follows.

## What the repository does

It verifies the super-droplet method (SDM) of the atmospheric code ERF on HPC machines. A
cycle takes one ERF commit, builds it on every machine, runs three layers of cases (the SDM
tests of the ERF test suite, 0D/1D process cases, 2D/3D cloud cases), reduces each run to a few
metrics, compares them with references and baseline ensembles, and writes results pages. The
SDM is stochastic, so most comparisons are statistical: see `docs/acceptance.md`.

## Layout

| Path | Contents |
|---|---|
| `sdmverify` | command line (`./sdmverify --help`) |
| `sdmVerify/` | Python package; `README.md` there lists the modules |
| `sdmVerify/steps/` | one module per step kind of a cycle (source, build, layer1, smoke, run, accept) |
| `sdmVerify/schedulers/` | one module per scheduler (Slurm, Flux) |
| `machines/{name}/` | one directory per machine: `profile.yaml`, `env.sh`, `erf.cmake`, `launch.sh` |
| `scripts/` | small shell scripts that the jobs run |
| `cases/layer{n}/{case}/` | one directory per case: `case.yaml`, ERF inputs, `reduce.py` |
| `baselines/{machine}/` | reduced baseline ensembles (`{case}-e{NNN}.npz` and `.yaml`) |
| `docs/` | Sphinx guide (MyST Markdown); `docs/results/` is generated |
| `tests/` | pytest unit tests; they need no scheduler and no ERF |
| `tools/style/` | source-hygiene checks (`checkAll.sh`) |

## Language choice

- Python 3.10 (standard library, NumPy, SciPy, Matplotlib, PyYAML, yt) for everything generic:
  cycle state, steps, statistics, reports. NumPy 1.x and 2.x both work; avoid features newer
  than Python 3.10 (for example `tomllib`).
- Shell (bash) and CMake only for what is native to a machine: module loads (`env.sh`), the
  launch line (`launch.sh`), ERF build options (`erf.cmake`), and the small job scripts in
  `scripts/`.
- No branches on machine or case names in code. Machine differences live in `machines/{name}/`;
  case differences in `cases/.../case.yaml` and `reduce.py`. Step kinds and schedulers are
  modules chosen by name.

## Setting up and running

1. Source the machine's environment: `source machines/{machine}/env.sh`.
2. Set the environment variables (`./sdmverify info --variables` lists them):
   `ERF_SDM_VERIF_PATH`, `ERF_SDM_VERIF_SCRATCH`, `ERF_SDM_VERIF_LCBANK` (required),
   `ERF_SDM_VERIF_GOLD_FILES`, `ERF_SDM_VERIF_VENV`, `ERF_SDM_VERIF_SUBMIT`,
   `ERF_SDM_VERIF_MACHINE`, `ERF_SDM_VERIF_ERF_REPO` (optional).
3. Python packages: `pip install -r requirements.txt` into the environment `ERF_SDM_VERIF_VENV`.
4. Commands: `./sdmverify info`, `./sdmverify cycle new --erf-ref development`,
   `./sdmverify tick [--no-submit]`, `./sdmverify status`, `./sdmverify report`.

`tick --no-submit` writes the job scripts of the ready steps without submitting them: use it
to inspect what a change produces before anything runs.

## Rules for every change

- **Nothing personal or site-specific in the repository**: no home or project paths, bank or
  account names, user names, host-specific module paths. Paths and accounts come from the
  `ERF_SDM_VERIF_*` variables; `tools/style/checkPaths.sh` checks for personal paths.
- **Computation runs through the scheduler**, never on login nodes. Run unit tests and style
  checks where they are cheap; ERF builds and runs only in jobs.
- **Respect the site's access rules.** Many HPC centres block an address after repeated SSH
  logins: reuse one connection, do not open parallel sessions to one host, and never retry a
  failed or timed-out login automatically.
- **Do not change ERF from this repository.** The workflow tests ERF as it is; a defect found
  in ERF is reported upstream.
- **Statistics**: the thresholds in `sdmVerify/acceptance.py` set the false-alarm rate (1 % per
  case). A change to them, to the tests or to the member counts comes with the false-alarm rate
  and the detection power it gives, measured on synthetic ensembles (`tests/test_acceptance.py`).
- **Baselines** change only by a new epoch that a person signs off (`signed_off_by` in its
  record). Never overwrite an epoch or re-baseline to make a case pass.
- **Seeds**: member seeds are spaced by 1000 (`sdmVerify/steps/common.py`) because ERF seeds
  rank r with seed + r + 1; keep the spacing above the rank count of every run.
- **Published output** (the results pages, `status.json`) holds metrics, colours and figures,
  not screen output or paths.

## Style

- Indentation: 2 spaces in every file (Python, shell, YAML, CMake, Markdown lists); no tabs.
- Python: `ruff` (lint and format, settings in `pyproject.toml`, line length 120), `codespell`.
- Names: camelCase functions and module files (`cycleState.py`, `loadCase`), snake_case
  variables and YAML keys, PascalCase classes, UPPER_SNAKE constants; acronyms keep their
  capitals (`erfSource`, `SDM`).
- Docstrings: Doxygen style on every module (`"""! @file name.py` and `@brief`), class and
  function (`@brief`, `@param`, `@return`), dataclass fields as `@arg`, a `##` comment above each
  module constant, a docstring on every test.
- Comments: none by default; one short sentence when the reason is not obvious.
- Every directory has a `README.md` with a one-line purpose and an `| Entry | Contents |` table;
  no directory deeper than three levels.
- ASCII only in code and configuration files.
- Docs follow the code in the same change: a new option, variable, case or machine is
  documented in `docs/` and in the `README.md` of its directory.

## Checks before a commit

```console
python3 -m pytest tests
tools/style/checkAll.sh
```

Both must pass. Commit messages are one short line, `<Area>: <what changed>`
(for example `Steps: chained segments restart from the newest checkpoint`).

## Adding things

- A case: `docs/developer.md`, section "A case".
- A machine: `docs/developer.md`, section "A machine".
- A step kind: a module in `sdmVerify/steps/` with `start(ticker, step)` (and
  `finish(ticker, step, failed_jobs)` if it runs as jobs), and its place in `buildGraph`.
- A scheduler: a module in `sdmVerify/schedulers/` with a class `Scheduler` derived from
  `base.Scheduler`.
