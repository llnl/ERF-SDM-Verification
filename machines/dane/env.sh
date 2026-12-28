# Modules and variables of Dane, sourced first in every job and before every command.
module reset > /dev/null 2>&1
module load gcc/13.3.1-magic mvapich2/2.3.7 cmake/4.4.3 python/3.14.6
export OMP_NUM_THREADS=1
source "$(dirname "${BASH_SOURCE[0]}")/../activatePython.sh"
