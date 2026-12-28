#!/usr/bin/env bash
# Advances the active cycle on this machine; called by the periodic trigger.
# Usage: tick.sh <machine>
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
source "${repo}/machines/$1/env.sh" || exit 1
set -eo pipefail
exec "${repo}/sdmverify" --machine "$1" tick
