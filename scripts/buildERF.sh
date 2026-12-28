#!/usr/bin/env bash
# Configures and builds ERF with its tests.
# Usage: buildERF.sh <machine> <source dir> <build dir> <build jobs> <test ranks> [gold-file dir]
set -euo pipefail
machine=$1 source_dir=$2 build_dir=$3 jobs=$4 test_ranks=$5 gold_dir=${6:-}
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
options=(-C "${repo}/machines/${machine}/erf.cmake" -D "ERF_TEST_NRANKS=${test_ranks}")
if [[ -n "${gold_dir}" ]]; then
  options+=(-D "ERF_TEST_GOLD_FILES_DIRECTORY=${gold_dir}" -D ERF_TEST_ENABLE_EXTRA_SDM_TESTS=ON)
fi
mkdir -p "${build_dir}"
rm -f "${build_dir}/erf_exec.path"
cmake -S "${source_dir}" -B "${build_dir}" "${options[@]}" > "${build_dir}/configure.log" 2>&1
cmake --build "${build_dir}" --parallel "${jobs}" > "${build_dir}/build.log" 2>&1
find "${build_dir}" -name erf_exec -type f -perm -u+x | head -1 > "${build_dir}/erf_exec.path"
test -s "${build_dir}/erf_exec.path"
