#!/usr/bin/env bash
# Runs one member of a case, or one segment of a chained member.
# Usage: runMember.sh <machine> <ERF executable> <case dir> <input deck> <run dir> <log file>
#                     <nodes> <ranks> <segment> [ERF options...]
# Segment 0 makes the run directory and copies the case files into it. A later segment (log
# {stem}.s{k}.log) does nothing when an earlier segment finished the run; otherwise it restarts from
# the newest checkpoint that an earlier segment finished writing (its log shows the step after the
# checkpoint) and deletes the other checkpoints.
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
  stem=${log%.s${segment}.log}
  for ((k = 0; k < segment; k++)); do
    if grep -qE 'AMReX \(.*\) finalized' "${stem}.s${k}.log" 2> /dev/null; then
      echo "Segment ${k} finished the run; segment ${segment} has nothing to run." > "${log}"
      exit 0
    fi
  done
  earlier=()
  for ((k = 0; k < segment; k++)); do earlier+=("${stem}.s${k}.log"); done
  checkpoint=""
  for name in $(ls -d chk* 2> /dev/null | grep -E '^chk[0-9]+$' | sort -rV); do
    if grep -qs "Coarse STEP $((10#${name#chk} + 1)) starts" "${earlier[@]}"; then
      checkpoint=${name}
      break
    fi
  done
  if [[ -z "${checkpoint}" ]]; then
    echo "No complete checkpoint in ${run_dir} for segment ${segment}." > "${log}"
    exit 1
  fi
  find . -maxdepth 1 -name 'chk*' ! -name "${checkpoint}" -exec rm -rf {} +
  restart=("erf.restart=${checkpoint}")
fi
"${repo}/machines/${machine}/launch.sh" "${nodes}" "${ranks}" "${log}" \
  "${exe}" "${inputs}" "${restart[@]}" "$@"
