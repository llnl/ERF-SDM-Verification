#!/usr/bin/env bash
# Runs one member of a case, or one segment of a chained member.
# Usage: runMember.sh <machine> <ERF executable> <case dir> <input deck> <run dir> <log file>
#                     <nodes> <ranks> <segment> [ERF options...]
# Segment 0 makes the run directory and copies the case files into it; a later segment restarts
# from the newest checkpoint in the run directory.
set -euo pipefail
machine=$1 exe=$2 case_dir=$3 inputs=$4 run_dir=$5 log=$6 nodes=$7 ranks=$8 segment=$9
shift 9
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [[ "${segment}" == 0 ]]; then
  rm -rf "${run_dir}"
  mkdir -p "${run_dir}"
  find "${case_dir}" -maxdepth 1 -type f ! -name case.yaml ! -name reduce.py ! -name README.md \
    -exec cp {} "${run_dir}/" \;
fi
cd "${run_dir}"
restart=()
if [[ "${segment}" != 0 ]]; then
  restart=("erf.restart=$(ls -d chk[0-9]* | sort -V | tail -1)")
fi
"${repo}/machines/${machine}/launch.sh" "${nodes}" "${ranks}" "${log}" \
  "${exe}" "${inputs}" "${restart[@]}" "$@"
