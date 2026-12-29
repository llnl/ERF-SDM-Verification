#!/usr/bin/env bash
# Check text files for trailing whitespace, tabs, CRLF line endings and a missing final
# newline. Run from the repository root; exit status 1 lists the offending files.
#
#   tools/style/checkWhitespace.sh          check
#   tools/style/checkWhitespace.sh --fix    remove trailing whitespace and add final newlines

set -o nounset -o pipefail

fix=0
[[ "${1:-}" == "--fix" ]] && fix=1

status=0
while IFS= read -r -d '' file; do
  [[ -f "${file}" ]] || continue
  # Text files only.
  grep -Iq . "${file}" 2>/dev/null || [[ ! -s "${file}" ]] || continue
  if grep -nE '[[:blank:]]+$' "${file}" >/dev/null; then
    if [[ ${fix} -eq 1 ]]; then
      sed -i -E 's/[[:blank:]]+$//' "${file}"
    else
      echo "trailing whitespace: ${file}:$(grep -nE '[[:blank:]]+$' "${file}" | head -3 | cut -d: -f1 | paste -sd, -)"
      status=1
    fi
  fi
  if grep -nP '\t' "${file}" >/dev/null; then
    echo "tab characters: ${file}:$(grep -nP '\t' "${file}" | head -3 | cut -d: -f1 | paste -sd, -)"
    status=1
  fi
  if grep -q $'\r' "${file}"; then
    echo "CRLF line endings: ${file}"
    status=1
  fi
  if [[ -s "${file}" && -n "$(tail -c 1 "${file}")" ]]; then
    if [[ ${fix} -eq 1 ]]; then
      echo >> "${file}"
    else
      echo "no newline at end of file: ${file}"
      status=1
    fi
  fi
done < <(git ls-files -z --cached --others --exclude-standard -- . ':!:thirdParty/' ':!:*.png' ':!:*.pdf' ':!:*.npy' ':!:*.svg' ':!:*.gif')

[[ ${status} -eq 0 ]] && echo "whitespace: clean"
exit ${status}
