#!/bin/bash
# tools/check.sh   Everything that must hold before a merge. It has 60 seconds: who passes them removes or merges tests in the same change.
cd "$(dirname "$0")/.." || exit 1; . tools/env.sh; set -eo pipefail; t=$SECONDS
python3 tools/limits.py --self-test
python3 tools/limits.py
tools/build.sh
$BLOOD check 2>&1 | tail -1
$BLOOD test 2>&1 | tail -1
libs/bloody-sqlite/tools/check.sh
libs/bloody-treesitter/tools/check.sh
python3 tools/examples.py | tail -30
python3 tools/examples.py --edit java calls cdk multi ts python js go | tail -12   # all of them: 25 s, before a milestone ends
python3 tools/work/test_work.py | tail -1
echo "check: $((SECONDS - t)) s"
