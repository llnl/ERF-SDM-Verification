#!/usr/bin/env bash
# Advances the active cycle on this machine, or the cycle of --cycle <id>; called by the periodic trigger.
# Usage: tick.sh <machine> [--cycle <id>]
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
source "${repo}/machines/$1/env.sh" || exit 1
set -eo pipefail
machine=$1
shift
exec "${repo}/sdmverify" --machine "${machine}" tick "$@"
