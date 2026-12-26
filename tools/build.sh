#!/bin/bash
# tools/build.sh   Grammars, SQLite and ./grafel; only what is out of date.
cd "$(dirname "$0")/.." || exit 1; . tools/env.sh; set -e
tools/build-grammars.sh > /dev/null
rm -f ./grafel.new
if ! $BLOOD build grafel.main -o ./grafel.new > /tmp/build.$$ 2>&1; then grep -v '^warning: ignoring "' /tmp/build.$$; rm -f /tmp/build.$$ ./grafel; echo "the build failed: there is no ./grafel now"; exit 1; fi
grep -vE '^warning: ignoring "|^ok:' /tmp/build.$$ || true; rm -f /tmp/build.$$; mv ./grafel.new ./grafel
