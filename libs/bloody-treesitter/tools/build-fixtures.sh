#!/bin/bash
# tools/build-fixtures.sh   Builds the Java, JavaScript, Python and Go grammar packs and the broken packs the tests use.
cd "$(dirname "$0")/.." || exit 1; set -eu
case $(uname -s) in Darwin) so=dylib;; *) so=so;; esac
out=tests/built
stale() { local t=$1; shift; [ ! -e "$t" ] || [ -n "$(find "$@" -type f -newer "$t" | head -1)" ]; }
library() { local t=$1; shift; mkdir -p "$(dirname "$t")"; ${CC:-cc} -O3 -w -shared -fPIC "$@" -o "$t.tmp"; mv "$t.tmp" "$t"; }
for lang in java javascript python go; do
  version=$(sed -n 's/.*"version":"\([^"]*\)".*/\1/p' "tests/fixtures/$lang/grammar.json")
  pack=$out/$lang/$version
  mkdir -p "$pack"
  # The generated parsers lie beside the fixture, or, inside of a larger repository that has them already, in its vendor/.
  src=tests/fixtures/$lang/vendor; [ -d "$src" ] || src=../../vendor/$lang
  [ -f "$src/src/parser.c" ] || { echo "the parser of $lang is missing: $src/src/parser.c" >&2; exit 1; }
  if stale "$pack/grammar.$so" "tests/fixtures/$lang/grammar.c" "$src" tools/build-fixtures.sh; then
    library "$pack/grammar.$so" -I"tests/fixtures/$lang" -I"$src/.." -I"$src" -I"$src/src" "tests/fixtures/$lang/grammar.c"
  fi
  cmp -s "tests/fixtures/$lang/query.scm" "$pack/query.scm" 2>/dev/null || cp "tests/fixtures/$lang/query.scm" "$pack/query.scm"
  cmp -s "tests/fixtures/$lang/grammar.json" "$pack/grammar.json" 2>/dev/null || cp "tests/fixtures/$lang/grammar.json" "$pack/grammar.json"
done

broken=$out/test-broken
describe() {
  mkdir -p "$1"
  local json="{\"language\":\"java\",\"source\":\"test\",\"version\":\"$2\",\"abi\":$3,\"extractor\":$4}"
  [ "$(cat "$1/grammar.json" 2>/dev/null)" = "$json" ] || echo "$json" > "$1/grammar.json"
  [ -e "$1/query.scm" ] || : > "$1/query.scm"
}
pack=$broken/notlib/java/v1
describe "$pack" v1 14 1
[ -e "$pack/grammar.$so" ] || echo "this is not a library" > "$pack/grammar.$so"

pack=$broken/nosymbol/java/v1
describe "$pack" v1 14 1
if stale "$pack/grammar.$so" tests/fixtures/broken/nosymbol.c tools/build-fixtures.sh; then
  library "$pack/grammar.$so" tests/fixtures/broken/nosymbol.c
fi

pack=$broken/version99/java/v1
describe "$pack" v1 14 1
if stale "$pack/grammar.$so" tests/fixtures/broken/version99.c tools/build-fixtures.sh; then
  library "$pack/grammar.$so" tests/fixtures/broken/version99.c
fi

describe "$broken/choose/java/v0.9.0" v0.9.0 14 1
describe "$broken/choose/java/v0.10.0" v0.10.0 15 1
describe "$broken/choose/java/v0.11.0" v0.11.0 15 2
describe "$broken/choose/java/v0.12.0" v0.12.0 99 1
describe "$broken/nofit/java/v1" v1 99 1
