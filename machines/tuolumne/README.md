# tuolumne

AMD MI300A nodes (4 APUs), Flux.

| Entry | Contents |
|---|---|
| `profile.yaml` | scheduler, ranks and GPUs per node, batch queue and its limits, job options, ERF run options, build settings |
| `env.sh` | modules and variables, sourced first in every job |
| `erf.cmake` | ERF build options (CMake initial cache) |
| `launch.sh` | launch line of a parallel run; cancels and relaunches once a run that has not initialized AMReX after 20 minutes (a failed Spindle bootstrap of Flux leaves the job idle until its time limit) |
| `checkBuild.sh` | one ROCm runtime and the GPU transport library of the loaded `cray-mpich` |
