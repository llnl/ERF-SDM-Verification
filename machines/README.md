# Machines

One directory per machine, named as the environment variable `LCHOST` (or
`ERF_SDM_VERIF_MACHINE`) names the machine. Adding a machine means adding a directory with the
four files below; no code changes, unless the machine uses a scheduler that `sdmVerify/schedulers/`
does not have yet.

| Entry | Contents |
|---|---|
| `dane/` | Intel Sapphire Rapids CPU nodes, Slurm |
| `matrix/` | NVIDIA H100 nodes, Slurm |
| `tuolumne/` | AMD MI300A nodes, Flux |
| `erfCommon.cmake` | ERF build options of every machine |
| `moduleCommand.sh` | defines `module` in a shell without it, sourced by every `env.sh` |
| `activatePython.sh` | activates the Python environment `ERF_SDM_VERIF_VENV`, when set |

Files of a machine directory:

- `profile.yaml`: `scheduler` (a module name in `sdmVerify/schedulers/`), `ranks_per_node`,
  `gpus_per_rank`, `queues` (`debug` and `batch`, with `name`, `max_nodes`, `max_walltime`),
  `job_options`, `erf_run_options`, `build` (`jobs`, `walltime`, `test_ranks`).
- `env.sh`: module loads and variables; ends by sourcing `../activatePython.sh`.
- `erf.cmake`: CMake initial cache; includes `../erfCommon.cmake`, then sets the GPU backend and
  the MPI launcher that CTest uses. `MPIEXEC_EXECUTABLE` may hold a program and its subcommand
  (`"flux run"`); `MPIEXEC_PREFLAGS` is one space-separated string, not a CMake list.
- `launch.sh <nodes> <ranks> <log file> <command> [arguments...]`: runs a command in parallel
  and writes its output to the log file.
- `checkBuild.sh <ERF executable>` (optional): checks the linked libraries after the build; a
  failure fails the build step.
