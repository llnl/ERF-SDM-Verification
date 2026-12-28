# Modules and variables of Dane, sourced first in every job and before every command.
module reset > /dev/null 2>&1
module load gcc/12.1.1-magic mvapich2/2.3.7 cmake/3.30.5 python/3.10.8
export OMP_NUM_THREADS=1
source "$(dirname "${BASH_SOURCE[0]}")/../activatePython.sh"
