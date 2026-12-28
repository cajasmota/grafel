#!/bin/bash
# tools/build.sh   Grammars, SQLite and ./grafel; only what is out of date.
# tools/build.sh --universal   On macOS: both programs and both grammars, joined and signed, in dist/macos-universal/.
cd "$(dirname "$0")/.." || exit 1; . tools/env.sh; set -e

if [ "${1:-}" = "--universal" ]; then
  [ $# = 1 ] || { echo "usage: tools/build.sh [--universal]" >&2; exit 2; }
  [ "$(uname -s)" = Darwin ] || { echo "tools/build.sh --universal is only for macOS" >&2; exit 2; }
  stage=dist/macos-universal
  work=dist/.universal
  mkdir -p "$stage" "$work"

  run_logged() {
    local log=$1; shift
    if ! "$@" > "$log" 2>&1; then cat "$log" >&2; rm -f "$log"; exit 1; fi
  }
  run_logged "$work/grammars-arm.log" tools/build-grammars.sh arm64
  run_logged "$work/grammars-x86.log" tools/build-grammars.sh x86_64
  rm -f "$work/grammars-arm.log" "$work/grammars-x86.log"

  # One SQLite library with both halves, for the two programs that package.blood links.
  libs/bloody-sqlite/tools/build-libs.sh arm64
  libs/bloody-sqlite/tools/build-libs.sh x86_64
  lib_arm=libs/bloody-sqlite/vendor/built/libbloodysqlite.a
  lib_x86=libs/bloody-sqlite/vendor/built-x86_64/libbloodysqlite.a
  [ -e "$lib_arm" ] && [ -e "$lib_x86" ] || { echo "tools/build.sh: the SQLite libraries are missing" >&2; exit 1; }
  rm -f "$work/sqlite-arm.a" "$work/sqlite-x86.a" "$work/sqlite.a"
  if [ "$(lipo -archs "$lib_arm")" = arm64 ]; then cp "$lib_arm" "$work/sqlite-arm.a"; else lipo -thin arm64 "$lib_arm" -output "$work/sqlite-arm.a"; fi
  cp "$lib_x86" "$work/sqlite-x86.a"
  lipo -create "$work/sqlite-arm.a" "$work/sqlite-x86.a" -output "$work/sqlite.a"
  if ! cmp -s "$work/sqlite.a" "$lib_arm"; then cp "$work/sqlite.a" "$lib_arm.tmp"; mv "$lib_arm.tmp" "$lib_arm"; fi
  rm -f "$work/sqlite-arm.a" "$work/sqlite-x86.a" "$work/sqlite.a"

  # stale <target> <input>...: true if the target is missing or an input is newer.
  stale() { local t=$1; shift; [ ! -e "$t" ] || [ -n "$(find "$@" -type f -newer "$t" | head -1)" ]; }
  inputs=(src package.blood libs/bloody-sqlite libs/bloody-treesitter vendor/core tools/build.sh "$lib_arm")

  if stale "$work/grafel-arm64" "${inputs[@]}"; then
    rm -f "$work/grafel-arm64.new"
    if ! $BLOOD build grafel.main -o "$work/grafel-arm64.new" > "$work/arm.log" 2>&1; then
      grep -v '^warning: ignoring "' "$work/arm.log" >&2 || true; rm -f "$work/arm.log" "$work/grafel-arm64.new" "$work/grafel-arm64"
      echo "the build failed: there is no $work/grafel-arm64 now" >&2; exit 1
    fi
    grep -vE '^warning: ignoring "|^ok:' "$work/arm.log" || true
    rm -f "$work/arm.log"; mv "$work/grafel-arm64.new" "$work/grafel-arm64"
  fi

  if stale "$work/grafel-x86_64" "${inputs[@]}"; then
    rm -f "$work/grafel-x86_64.new"
    if ! $BLOOD build grafel.main --target macos-x64 --lto=full -o "$work/grafel-x86_64.new" > "$work/x86.log" 2>&1; then
      grep -v '^warning: ignoring "' "$work/x86.log" >&2 || true; rm -f "$work/x86.log" "$work/grafel-x86_64.new" "$work/grafel-x86_64"
      echo "the build failed: there is no $work/grafel-x86_64 now" >&2; exit 1
    fi
    grep -vE '^warning: ignoring "|^ok:' "$work/x86.log" || true
    rm -f "$work/x86.log"; mv "$work/grafel-x86_64.new" "$work/grafel-x86_64"
  fi

  if [ ! -e "$stage/grafel" ] || [ "$work/grafel-arm64" -nt "$stage/grafel" ] || [ "$work/grafel-x86_64" -nt "$stage/grafel" ] || [ tools/build.sh -nt "$stage/grafel" ]; then
    rm -f "$stage/grafel.new"
    lipo -create "$work/grafel-arm64" "$work/grafel-x86_64" -output "$stage/grafel.new"
    codesign --force --sign - "$stage/grafel.new" >/dev/null 2>&1
    chmod +x "$stage/grafel.new"
    mv "$stage/grafel.new" "$stage/grafel"
  fi

  # Join each grammar's two libraries, sign it, and copy what goes beside it. Skip the broken test packs.
  gout=$stage/grammars/built
  mkdir -p "$gout"
  for json in grammars/built/*/*/grammar.json; do
    [ -e "$json" ] || continue
    rel=${json#grammars/built/}
    langver=${rel%/grammar.json}
    lang=${langver%%/*}
    [ "$lang" = test-broken ] && continue
    src_arm=grammars/built/$langver
    src_x86=grammars/built-x86_64/$langver
    dst=$gout/$langver
    mkdir -p "$dst"
    for f in grammar.json query.scm; do
      cmp -s "$src_arm/$f" "$dst/$f" 2>/dev/null || { cp "$src_arm/$f" "$dst/$f.tmp"; mv "$dst/$f.tmp" "$dst/$f"; }
    done
    if [ ! -e "$dst/grammar.dylib" ] || [ "$src_arm/grammar.dylib" -nt "$dst/grammar.dylib" ] || [ "$src_x86/grammar.dylib" -nt "$dst/grammar.dylib" ] || [ tools/build.sh -nt "$dst/grammar.dylib" ]; then
      rm -f "$dst/grammar.dylib.new"
      lipo -create "$src_arm/grammar.dylib" "$src_x86/grammar.dylib" -output "$dst/grammar.dylib.new"
      codesign --force --sign - "$dst/grammar.dylib.new" >/dev/null 2>&1
      mv "$dst/grammar.dylib.new" "$dst/grammar.dylib"
    fi
  done

  "$work/grafel-$(uname -m)" support . rules
  mkdir -p "$stage/rules"
  cp -R rules/. "$stage/rules/"
  rm -f "$stage/rules/.written"
  cp LICENSE "$stage/LICENSE"
  exit 0
fi

# The packages of package.lock: by network once for each cache; tools/prepare.sh hands them to new copies.
for h in $(grep -o "blake3:[0-9a-f]*" package.lock | cut -d: -f2); do [ -d "$BLOOD_CACHE_DIR/v1/pkgs/$h" ] || { $BLOOD pkg fetch > /dev/null; break; }; done
libs/bloody-sqlite/tools/build-libs.sh > /dev/null
libs/bloody-treesitter/tools/build-fixtures.sh > /dev/null
tools/build-grammars.sh > /dev/null
rm -f ./grafel.new
if ! $BLOOD build grafel.main -o ./grafel.new > /tmp/build.$$ 2>&1; then grep -v '^warning: ignoring "' /tmp/build.$$; rm -f /tmp/build.$$ ./grafel; echo "the build failed: there is no ./grafel now"; exit 1; fi
grep -vE '^warning: ignoring "|^ok:' /tmp/build.$$ || true; rm -f /tmp/build.$$; mv ./grafel.new ./grafel
# The tables of support/ go to rules/, where the program reads them.
./grafel support . rules
