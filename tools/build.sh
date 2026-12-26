#!/bin/bash
# tools/build.sh   Grammars, SQLite and ./grafel; only what is out of date.
cd "$(dirname "$0")/.." || exit 1; . tools/env.sh; set -e
tools/build-grammars.sh > /dev/null
$BLOOD build grafel.main -o ./grafel 2>&1 | grep -vE '^warning: ignoring "|^ok:' || true
test -x ./grafel
