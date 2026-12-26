#!/bin/bash
# tools/check.sh   Build the grammar fixtures, check and test the library, then build and run its example.
cd "$(dirname "$0")/.." || exit 1; set -eo pipefail
BLOOD="${BLOOD:-blood}"
tools/build-fixtures.sh
$BLOOD check 2>&1 | tail -1
$BLOOD test 2>&1 | tail -1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
$BLOOD build bloody.treesitter.example.main -o "$tmp/example" > /dev/null
"$tmp/example" > "$tmp/out"
cmp "$tmp/out" example/expected.txt
