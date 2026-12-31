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
  `gpus_per_rank`, `queue` (the batch queue of every job, with `name`, `max_nodes`, `max_walltime`),
  `job_options`, `erf_run_options`, `build` (`jobs`, `walltime`, `test_ranks`), and optionally
  `arena_safety`: the safety factor of the `amrex.the_arena_init_size` that each run then gets,
  estimated from its deck (`sdmVerify.steps.run.arenaOption`); without it AMReX reserves three
  quarters of the GPU memory, which on an APU is also the memory of MPI and the network; and
  `concurrent_runs: true` when `launch.sh` takes only its share of the node, which
  `points_per_job` needs.
- `env.sh`: module loads and variables; ends by sourcing `../activatePython.sh`.
- `erf.cmake`: CMake initial cache; includes `../erfCommon.cmake`, then sets the GPU backend and
  the MPI launcher that CTest uses. `MPIEXEC_EXECUTABLE` may hold a program and its subcommand
  (`"flux run"`); `MPIEXEC_PREFLAGS` is one space-separated string, not a CMake list.
- `launch.sh <nodes> <ranks> <log file> <command> [arguments...]`: runs a command in parallel
  and writes its output to the log file. On Slurm a step gets the memory of the cores it holds:
  Dane gives its one run per job the memory of the node (`--mem=0`), and each of the runs that share
  a job only its cores and 2 GB per rank; a Matrix GPU rank holds the 28 cores of its GPU and their
  memory, so that four runs can share a node. A `points_per_job` job sets
  `ERF_SDM_VERIF_CONCURRENT_RUNS` to the number of its runs before it starts them.
  On Tuolumne, a run whose log shows no `AMReX (...) initialized` after 20 minutes is cancelled and
  launched once more.
- `checkBuild.sh <ERF executable>` (optional): checks the linked libraries after the build; a
  failure fails the build step.
