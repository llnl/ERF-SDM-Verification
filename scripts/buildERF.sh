#!/usr/bin/env bash
# Configures ERF afresh (the CMake cache is removed, so that changes of the machine file apply)
# and builds it with its tests, then runs the machine's checkBuild.sh, if it has one. The build key
# (sdmVerify/steps/build.py) lets later cycles reuse the build.
# Usage: buildERF.sh <machine> <source dir> <build dir> <build jobs> <test ranks> <build key> [gold-file dir]
set -euo pipefail
machine=$1 source_dir=$2 build_dir=$3 jobs=$4 test_ranks=$5 key=$6 gold_dir=${7:-}
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
options=(-C "${repo}/machines/${machine}/erf.cmake" -D "ERF_TEST_NRANKS=${test_ranks}")
if [[ -n "${gold_dir}" ]]; then
  options+=(-D "ERF_TEST_GOLD_FILES_DIRECTORY=${gold_dir}" -D ERF_TEST_ENABLE_EXTRA_SDM_TESTS=ON)
fi
mkdir -p "${build_dir}"
rm -f "${build_dir}/erf_exec.path" "${build_dir}/build.key" "${build_dir}/CMakeCache.txt"
cmake -S "${source_dir}" -B "${build_dir}" "${options[@]}" > "${build_dir}/configure.log" 2>&1
cmake --build "${build_dir}" --parallel "${jobs}" > "${build_dir}/build.log" 2>&1
exe=$(find "${build_dir}" -name erf_exec -type f -perm -u+x | head -1)
test -n "${exe}"
check="${repo}/machines/${machine}/checkBuild.sh"
if [[ -x "${check}" ]]; then
  "${check}" "${exe}" > "${build_dir}/checkBuild.log" 2>&1
fi
echo "${exe}" > "${build_dir}/erf_exec.path"
echo "${key}" > "${build_dir}/build.key"
