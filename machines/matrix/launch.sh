#!/usr/bin/env bash
# Runs a command on Matrix, one GPU per rank. Usage: launch.sh <nodes> <ranks> <log file> <command> [arguments...]
nodes=$1 ranks=$2 log=$3
shift 3
srun --exclusive --mpibind=off -N "${nodes}" -n "${ranks}" -G "${ranks}" "$@" > "${log}" 2>&1
