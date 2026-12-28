# Modules and variables of Tuolumne, sourced first in every job and before every command.
source "$(dirname "${BASH_SOURCE[0]}")/../moduleCommand.sh" || return 1
module reset > /dev/null 2>&1
module load cmake/4.4.3 rocm/10.2 rocmcc/10.2-cce-22.0.1d-magic cray-mpich/9.2.2 python/3.14.6 || return 1
export OMP_NUM_THREADS=1
export CC=$(command -v mpicc) CXX=$(command -v mpicxx) HIPCXX=$(command -v mpicxx)
export HSA_XNACK=1
export MPICH_GPU_SUPPORT_ENABLED=1
source "$(dirname "${BASH_SOURCE[0]}")/../activatePython.sh"
