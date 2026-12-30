# tuolumne

AMD MI300A nodes (4 APUs), Flux.

| Entry | Contents |
|---|---|
| `profile.yaml` | scheduler, ranks and GPUs per node, batch queue and its limits, job options, ERF run options, build settings |
| `env.sh` | modules and variables, sourced first in every job |
| `erf.cmake` | ERF build options (CMake initial cache) |
| `launch.sh` | launch line of a parallel run |
| `checkBuild.sh` | one ROCm runtime and the GPU transport library of the loaded `cray-mpich` |
