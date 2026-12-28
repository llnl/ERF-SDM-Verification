#!/usr/bin/env bash
# Check (or apply) clang-format on the code's C and C++ sources. CI uses clang-format 23.1.5
# (pip install clang-format==23.1.5); other versions may format differently.
#
#   tools/style/checkFormat.sh          check
#   tools/style/checkFormat.sh --fix    format in place

set -o nounset -o pipefail

mapfile -d '' files < <(git ls-files -z --cached --others --exclude-standard -- \
              '*.h' '*.cpp' '*.c' '*.cu' ':!:thirdParty/')
echo "clang-format $(clang-format --version | sed -E 's/.*version ([0-9.]+).*/\1/'), ${#files[@]} files"
if [[ ${#files[@]} -eq 0 ]]; then
  echo "format: clean"
  exit 0
fi
if [[ "${1:-}" == "--fix" ]]; then
  clang-format -i "${files[@]}"
  exit 0
fi
clang-format --dry-run -Werror "${files[@]}" && echo "format: clean"
