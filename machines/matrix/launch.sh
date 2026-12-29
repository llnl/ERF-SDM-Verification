#!/usr/bin/env bash
# Runs a command on Matrix, one GPU per rank. Usage: launch.sh <nodes> <ranks> <log file> <command> [arguments...]
nodes=$1 ranks=$2 log=$3
# A step gets the memory of its cores (about 4.6 GB each): a rank holds the 28 cores of its GPU, 128 GB.
shift 3
srun --exclusive --mpibind=off --cpus-per-task=28 -N "${nodes}" -n "${ranks}" -G "${ranks}" "$@" > "${log}" 2>&1
