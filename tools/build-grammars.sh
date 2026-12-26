#!/bin/bash
# tools/build-grammars.sh [arm64|x86_64]   Compiles each grammars/<lang>/ into the folder of that processor:
# <folder>/<lang>/<version>/ (library, query.scm, grammar.json), and the broken packs the tests use.
# Without a processor, that of the machine. Does only what is out of date. Linux has one folder, as before.
cd "$(dirname "$0")/.." || exit 1
set -eu
flags=
arch=
case $(uname -s) in
Darwin)
  arch=$(uname -m)
  if [ $# -gt 0 ]; then arch=$1; fi
  case $arch in
    arm64|aarch64) arch=arm64; out=grammars/built ;;
    x86_64|amd64) arch=x86_64; out=grammars/built-x86_64 ;;
    *) echo "tools/build-grammars.sh: unknown processor: $arch" >&2; exit 2 ;;
  esac
  flags="-arch $arch -mmacosx-version-min=15.0"
  ;;
*)
  out=grammars/built
  ;;
esac
if [ -n "$arch" ]; then tools/build-libs.sh "$arch"; else tools/build-libs.sh; fi
case $(uname -s) in Darwin) so=dylib;; *) so=so;; esac
script=tools/build-grammars.sh
worked=0

# stale <target> <input file or folder>...: true if the target is missing or any input is newer.
stale() { local t=$1; shift; [ ! -e "$t" ] || [ -n "$(find "$@" -type f -newer "$t" | head -1)" ]; }

# library <target> <cc arguments>...: one compiler process, renamed into place only when it succeeded.
library() {
  local t=$1; shift
  ${CC:-cc} -O3 -w -shared -fPIC $flags "$@" -o "$t.tmp"
  mv "$t.tmp" "$t"
  echo "built $t"; worked=1
}

# copy <from> <to>
copy() { cmp -s "$1" "$2" 2>/dev/null || { cp "$1" "$2.tmp"; mv "$2.tmp" "$2"; echo "copied $2"; worked=1; }; }

# A generated parser of tens of megabytes is kept compressed.
for z in vendor/*/src/parser.c.gz; do [ -e "${z%.gz}" ] && [ ! "$z" -nt "${z%.gz}" ] || { gunzip -c "$z" > "${z%.gz}.tmp"; mv "${z%.gz}.tmp" "${z%.gz}"; }; done

for dir in grammars/*/; do
  dir=${dir%/}; lang=${dir##*/}
  case $lang in built|built-*) continue;; esac
  version=$(sed -n 's/.*"version" *: *"\([^"]*\)".*/\1/p' "$dir/grammar.json")
  [ -n "$version" ] || { echo "no version in $dir/grammar.json" >&2; exit 1; }
  pack=$out/$lang/$version
  mkdir -p "$pack"
  # tsx is vendored with typescript (same release), so its sources live under vendor/typescript.
  vendored=vendor/$lang; [ "$lang" = tsx ] && vendored=vendor/typescript
  if stale "$pack/grammar.$so" "$dir"/*.c "$vendored" "$script"; then
    extra=
    [ "$lang" = typescript ] && extra=-Ivendor/typescript/typescript/src
    [ "$lang" = tsx ] && extra=-Ivendor/typescript/tsx/src
    library "$pack/grammar.$so" $extra "$dir"/*.c
  fi
  copy "$dir/query.scm" "$pack/query.scm"
  copy "$dir/grammar.json" "$pack/grammar.json"
done

# Packs for the tests. None of them copies or changes anything in vendor/.
broken=$out/test-broken

# describe <folder> <version> <abi> <extractor>: grammar.json and an empty query.
describe() {
  mkdir -p "$1"
  local json="{\"language\":\"java\",\"source\":\"test\",\"version\":\"$2\",\"abi\":$3,\"extractor\":$4}"
  [ "$(cat "$1/grammar.json" 2>/dev/null)" = "$json" ] || { echo "$json" > "$1/grammar.json"; echo "wrote $1/grammar.json"; worked=1; }
  [ -e "$1/query.scm" ] || : > "$1/query.scm"
}

# Not a library.
pack=$broken/notlib/java/v1
describe "$pack" v1 14 1
[ -e "$pack/grammar.$so" ] || { echo "this is not a library" > "$pack/grammar.$so"; worked=1; }

# A library without the grammar function.
pack=$broken/nosymbol/java/v1
describe "$pack" v1 14 1
if stale "$pack/grammar.$so" "$script"; then
  echo 'int unrelated(void) { return 0; }' > "$broken/nosymbol.c"
  library "$pack/grammar.$so" "$broken/nosymbol.c"
fi

# A grammar whose version field, the first of a TSLanguage, is 99. The rest is zeros.
pack=$broken/version99/java/v1
describe "$pack" v1 14 1
if stale "$pack/grammar.$so" "$script"; then
  echo 'static const unsigned language[1024] = {99}; const void *tree_sitter_java(void) { return language; }' > "$broken/version99.c"
  library "$pack/grammar.$so" "$broken/version99.c"
fi

# Choosing a pack reads only grammar.json: v0.10.0 is the newest that fits.
describe "$broken/choose/java/v0.9.0" v0.9.0 14 1
describe "$broken/choose/java/v0.10.0" v0.10.0 15 1
describe "$broken/choose/java/v0.11.0" v0.11.0 15 2
describe "$broken/choose/java/v0.12.0" v0.12.0 99 1
describe "$broken/nofit/java/v1" v1 99 1

[ $worked = 1 ] || echo "grammars up to date"
