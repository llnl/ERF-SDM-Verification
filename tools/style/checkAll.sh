#!/usr/bin/env bash
# Run every source-hygiene check, as CI does. Run from anywhere inside the repository.
# A code adds its own checks here (for example checkExamples.sh for its example layout).

set -o nounset -o pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "$(git rev-parse --show-toplevel)" || exit 1
status=0
"${here}/checkWhitespace.sh" || status=1
"${here}/checkAscii.sh" || status=1
"${here}/checkPaths.sh" || status=1
if compgen -G "*.py" > /dev/null || [[ -f pyproject.toml ]]; then
  python3 "${here}/checkDocstrings.py" . || status=1
  python3 -m ruff check --quiet . && echo "ruff check: clean" || status=1
  python3 -m ruff format --check --quiet . && echo "ruff format: clean" || status=1
fi
python3 "${here}/checkLayout.py" . || status=1
"${here}/checkFormat.sh" || status=1
if command -v codespell > /dev/null; then
  codespell && echo "codespell: clean" || status=1
fi
exit ${status}
