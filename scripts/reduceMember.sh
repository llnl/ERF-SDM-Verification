#!/usr/bin/env bash
# Reduces one member to its metrics, runs plot.py of the case when a figure directory is given,
# then deletes the run directory unless asked to keep it or the reduction failed.
# Usage: reduceMember.sh <case dir> <run dir> <log file> <metrics file> <keep run dir: 0 or 1> [<figure dir>]
set -uo pipefail
case_dir=$1 run_dir=$2 log=$3 metrics=$4 keep=$5 figures=${6:-}
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
"${repo}/sdmverify" reduce --case-dir "${case_dir}" --run-dir "${run_dir}" --log "${log}" --out "${metrics}"
status=$?
if [[ -n "${figures}" ]]; then
  "${repo}/sdmverify" plot --case-dir "${case_dir}" --run-dir "${run_dir}" --log "${log}" --out "${figures}" \
    || echo "plot.py failed; the metrics stand"
fi
if [[ "${keep}" == 0 && "${status}" == 0 ]]; then
  rm -rf "${run_dir}"
fi
exit ${status}
