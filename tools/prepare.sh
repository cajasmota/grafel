#!/bin/bash
# tools/prepare.sh [--save|--drop]   A new working copy starts with what the last one had built, instead of building for a minute.
# --save keeps the built grammars, SQLite and the compiler's cache of this copy for the next ones; --drop removes this copy's cache.
cd "$(dirname "$0")/.." || exit 1; . tools/env.sh; warm=$HOME/.cache/grafel-dev/warm
clone() { mkdir -p "$(dirname "$2")"; cp -cR "$1" "$2" 2>/dev/null || cp -R "$1" "$2"; }
case ${1:-} in
--drop) rm -rf "${BLOOD_CACHE_DIR:?}";;
--save) tools/build.sh; new=$warm.$$; mkdir -p "$new"; clone grammars/built "$new/grammars"; clone vendor/built "$new/vendor"; clone "$BLOOD_CACHE_DIR" "$new/blood"; rm -rf "${warm:?}"; mv "$new" "$warm";;
"") if [ -d "$warm" ] && [ ! -d grammars/built ]; then
      clone "$warm/grammars" grammars/built; clone "$warm/vendor" vendor/built; [ -d "$BLOOD_CACHE_DIR" ] || clone "$warm/blood" "$BLOOD_CACHE_DIR"
      find grammars/built vendor/built -type f -exec touch {} +   # the checkout is newer than what was built from the same sources
    fi
    tools/build.sh;;
esac
