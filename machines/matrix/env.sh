# Modules and variables of Matrix, sourced first in every job and before every command.
module reset > /dev/null 2>&1
module load gcc/12.1.1-magic mvapich2/2.3.7 cuda/12.9.1 cmake/3.30.5 python/3.13.2
export OMP_NUM_THREADS=1
export CUDAHOSTCXX=$(command -v g++)
export MV2_USE_ZCOPY_BCAST=0
source "$(dirname "${BASH_SOURCE[0]}")/../activatePython.sh"
