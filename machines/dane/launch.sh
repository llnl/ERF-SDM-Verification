#!/usr/bin/env bash
# Runs a command on Dane. Usage: launch.sh <nodes> <ranks> <log file> <command> [arguments...]
nodes=$1 ranks=$2 log=$3
# --mem=0: a step otherwise gets only the memory of its cores.
shift 3
srun --mem=0 -N "${nodes}" -n "${ranks}" "$@" > "${log}" 2>&1
