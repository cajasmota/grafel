#!/bin/bash
# tools/check.sh   Check and test the library, then build and run its example.
cd "$(dirname "$0")/.." || exit 1; set -eo pipefail
BLOOD="${BLOOD:-blood}"
$BLOOD check 2>&1 | tail -1
$BLOOD test 2>&1 | tail -1
# Every MUST row is met, delegated to the program, or an optional feature left out.
awk -F'|' '
  /^\|/ && $0 !~ /^\|---/ {
    status = $4; gsub(/^ +| +$/, "", status)
    if ($3 ~ /MUST/ && status != "yes" && status != "by the program" && status != "not offered") {
      print "STANDARD.md: MUST row has status \"" status "\": " $0
      bad = 1
    }
  }
  END { exit bad }
' STANDARD.md
# Every not offered row names a feature from the list at the top of STANDARD.md.
awk -F'|' '
  FNR == NR {
    if ($0 ~ /^Features a server may leave out/) { in_list = 1; next }
    if (in_list && $0 ~ /^- /) { sub(/^- /, ""); n += 1; feature[n] = $0; next }
    if (in_list) { in_list = 0 }
    next
  }
  /^\|/ && $0 !~ /^\|---/ {
    status = $4; gsub(/^ +| +$/, "", status)
    if (status == "not offered") {
      ok = 0
      for (i = 1; i <= n; i += 1) {
        if (index($5, feature[i]) > 0) { ok = 1; break }
      }
      if (!ok) {
        print "STANDARD.md: not offered row names no listed feature: " $0
        bad = 1
      }
    }
  }
  END { exit bad }
' STANDARD.md STANDARD.md
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
$BLOOD build bloody.mcp.example.main -o "$tmp/example" > /dev/null
"$tmp/example" > "$tmp/out"
cmp "$tmp/out" example/expected.txt
