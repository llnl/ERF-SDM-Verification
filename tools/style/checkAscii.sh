#!/usr/bin/env bash
# Check that code, build and CI files contain only ASCII characters (documentation in Markdown
# may use Unicode). Run from the repository root.

set -o nounset -o pipefail

status=0
while IFS= read -r -d '' file; do
  [[ -f "${file}" ]] || continue
  if LC_ALL=C grep -nP '[^\x00-\x7F]' "${file}" >/dev/null; then
    echo "non-ASCII characters: ${file}:$(LC_ALL=C grep -nP '[^\x00-\x7F]' "${file}" | head -3 | cut -d: -f1 | paste -sd, -)"
    status=1
  fi
done < <(git ls-files -z --cached --others --exclude-standard -- \
             '*.h' '*.cpp' '*.c' '*.cu' '*.in' '*.cmake' 'CMakeLists.txt' '*/CMakeLists.txt' \
             '*.sh' '*.py' '*.yml' '*.yaml' '*.toml' ':!:thirdParty/')

[[ ${status} -eq 0 ]] && echo "ascii: clean"
exit ${status}
