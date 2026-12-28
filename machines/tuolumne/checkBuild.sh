#!/usr/bin/env bash
# Checks that ERF links one ROCm runtime and the GPU transport library of the loaded cray-mpich.
# Usage: checkBuild.sh <ERF executable>
set -euo pipefail
libs=$(ldd "$1")
echo "${libs}" | grep -E "amdhip|gtl|mpi_cray"
test "$(echo "${libs}" | grep -c 'libamdhip64')" -eq 1
echo "${libs}" | grep -q "libmpi_gtl_hsa"
! echo "${libs}" | grep -E "mpi_cray|gtl" | grep -q "/opt/cray/pe/lib64/"
