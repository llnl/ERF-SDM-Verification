#!/usr/bin/env bash
# Runs a command on Dane. Usage: launch.sh <nodes> <ranks> <log file> <command> [arguments...]
nodes=$1 ranks=$2 log=$3
shift 3
srun -N "${nodes}" -n "${ranks}" "$@" > "${log}" 2>&1
