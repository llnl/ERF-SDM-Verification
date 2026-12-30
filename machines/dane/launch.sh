#!/usr/bin/env bash
# Runs a command on Dane. Usage: launch.sh <nodes> <ranks> <log file> <command> [arguments...]
nodes=$1 ranks=$2 log=$3
shift 3
if (( ${ERF_SDM_VERIF_CONCURRENT_RUNS:-1} > 1 )); then
  # Runs that share the job: a step holds only its cores (--exact) and 2 GB per rank.
  unset SLURM_MEM_PER_NODE
  srun --exact --mem-per-cpu=2048 -N "${nodes}" -n "${ranks}" "$@" > "${log}" 2>&1
else
  # --mem=0: a step otherwise gets only the memory of its cores.
  srun --mem=0 -N "${nodes}" -n "${ranks}" "$@" > "${log}" 2>&1
fi
