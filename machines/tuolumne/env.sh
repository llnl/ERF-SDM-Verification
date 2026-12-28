# Modules and variables of Tuolumne, sourced first in every job and before every command.
module reset > /dev/null 2>&1
module load cmake/3.29.2 rocm/7.2.1 rocmcc/7.2.1-cce-21.0.2-magic cray-mpich/9.1.0 cray-python/3.11.7
export OMP_NUM_THREADS=1
export CC=$(command -v mpicc) CXX=$(command -v mpicxx) HIPCXX=$(command -v mpicxx)
export HSA_XNACK=1
export MPICH_GPU_SUPPORT_ENABLED=1
source "$(dirname "${BASH_SOURCE[0]}")/../activatePython.sh"
