#!/usr/bin/env bash
# Runs the ERF tests whose names match a regular expression, with JUnit output, and lists their
# commands and properties (ctest.json) for the docs pages.
# Usage: runCtests.sh <build dir> <test-name regex> <timeout per test (s)> <output dir>
set -euo pipefail
build_dir=$1 regex=$2 timeout=$3 out_dir=$4
mkdir -p "${out_dir}"
cd "${build_dir}"
ctest -R "${regex}" --show-only=json-v1 > "${out_dir}/ctest.json" 2> /dev/null || true
ctest -R "${regex}" --timeout "${timeout}" --output-junit "${out_dir}/ctest.xml" \
  > "${out_dir}/ctest.log" 2>&1 || true
