#!/usr/bin/env bash
# Check that no tracked file contains an absolute path of a person's home or work directory
# (the repository is public; machines and users are given by environment variables or
# path/to/... placeholders). Run from the repository root.

set -o nounset -o pipefail

patterns=(
  '/home/[A-Za-z0-9_.-]+/'
  '/Users/[A-Za-z0-9_.-]+/'
  '/g/g[0-9]+/'
  '/usr/workspace/'
  '/usr/WS[0-9]/'
  '/p/(vast|lustre)[0-9]*/[a-z][A-Za-z0-9_]*'
)
regex=$(IFS='|'; echo "${patterns[*]}")

status=0
while IFS= read -r -d '' file; do
  [[ -f "${file}" ]] || continue
  if grep -nE "${regex}" "${file}" >/dev/null; then
    echo "absolute personal path: ${file}:$(grep -nE "${regex}" "${file}" | head -3 | cut -d: -f1 | paste -sd, -)"
    status=1
  fi
done < <(git ls-files -z --cached --others --exclude-standard -- . ':!:thirdParty/' ':!:tools/style/checkPaths.sh')

[[ ${status} -eq 0 ]] && echo "paths: clean"
exit ${status}
