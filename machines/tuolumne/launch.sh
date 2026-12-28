#!/usr/bin/env bash
# Runs a command on Tuolumne, one APU per rank. Usage: launch.sh <nodes> <ranks> <log file> <command> [arguments...]
# Flux writes the output itself (--output); a shell redirect would pass it through the Flux store.
nodes=$1 ranks=$2 log=$3
shift 3
flux run --exclusive --nodes="${nodes}" --ntasks="${ranks}" --gpus-per-task=1 --output="${log}" "$@"
