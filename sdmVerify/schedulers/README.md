# Schedulers

One module per scheduler, named as `scheduler` in a machine profile. Each defines a class
`Scheduler` derived from `base.Scheduler`: the header of a job script, the submission command and
the query of job states.

| Entry | Contents |
|---|---|
| `__init__.py` | `schedulerFor(machine, site)`: the scheduler module of a machine |
| `base.py` | `JobSpec`, job states, the base class (script, submission) |
| `slurm.py` | Slurm: `#SBATCH` header, `sbatch`, `sacct` |
| `flux.py` | Flux: `#flux:` header, `flux batch`, `flux jobs` (through `flux --parent` inside a job) |
