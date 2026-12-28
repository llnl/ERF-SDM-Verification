#!/usr/bin/env bash
# Reduces one member to its metrics, then deletes its run directory unless asked to keep it.
# Usage: reduceMember.sh <case dir> <run dir> <log file> <metrics file> <keep run dir: 0 or 1>
set -uo pipefail
case_dir=$1 run_dir=$2 log=$3 metrics=$4 keep=$5
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
"${repo}/sdmverify" reduce --case-dir "${case_dir}" --run-dir "${run_dir}" --log "${log}" --out "${metrics}"
status=$?
if [[ "${keep}" == 0 ]]; then
  rm -rf "${run_dir}"
fi
exit ${status}
