#!/usr/bin/env bash
# Runs a command on Matrix, one GPU per rank. Usage: launch.sh <nodes> <ranks> <log file> <command> [arguments...]
nodes=$1 ranks=$2 log=$3
# --mem=0: a step otherwise gets only the memory of its cores (about 4.6 GB per core).
shift 3
srun --exclusive --mpibind=off --mem=0 -N "${nodes}" -n "${ranks}" -G "${ranks}" "$@" > "${log}" 2>&1
