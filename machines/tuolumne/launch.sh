#!/usr/bin/env bash
# Runs a command on Tuolumne, one APU per rank. Usage: launch.sh <nodes> <ranks> <log file> <command> [arguments...]
# Flux writes the output itself (--output); a shell redirect would pass it through the Flux store.
# A launch whose program has not initialized AMReX after startup_limit seconds is cancelled and started
# once more: a failed Spindle bootstrap ("Could not get bootstrap args from flux") left jobs idle until
# their time limit.
nodes=$1 ranks=$2 log=$3
shift 3
startup_limit=1200
rm -f "${log}"
for attempt in 1 2; do
  id=$(flux submit --exclusive --nodes="${nodes}" --ntasks="${ranks}" --gpus-per-task=1 --output="${log}" "$@") || exit 1
  flux job attach "${id}" &
  attach=$!
  waited=0
  while kill -0 "${attach}" 2> /dev/null && ! grep -qs 'AMReX (.*) initialized' "${log}" \
    && ((waited < startup_limit)); do
    sleep 10
    waited=$((waited + 10))
  done
  if kill -0 "${attach}" 2> /dev/null && ! grep -qs 'AMReX (.*) initialized' "${log}"; then
    flux cancel "${id}"
    wait "${attach}"
    echo "launch.sh: no AMReX start in ${startup_limit} s (attempt ${attempt}); job ${id} cancelled" | tee -a "${log}"
    continue
  fi
  wait "${attach}"
  exit $?
done
exit 1
