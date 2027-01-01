#!/bin/bash
# tools/build-windows.sh   Makes dist/windows-x64/ on a Mac or Linux host: grafel.exe, grammar DLLs, rules and LICENSE.
# GRAFEL_WINSDK names a Windows SDK folder and GRAFEL_LLD an LLVM folder with lld-link and llvm-lib.
# Nothing is downloaded here.
orig=$PWD
root=$(cd "$(dirname "$0")/.." && pwd) || exit 1
cd "$root" || exit 1
. tools/env.sh
set -eu

give_up() {
  echo "build-windows: set GRAFEL_WINSDK to a Windows SDK folder and GRAFEL_LLD to an LLVM folder with lld-link and llvm-lib." >&2
  echo "build-windows: get the SDK from https://github.com/Jake-Shadle/xwin and LLVM from https://github.com/llvm/llvm-project/releases." >&2
  exit 3
}

[ -n "${GRAFEL_WINSDK:-}" ] || give_up
[ -n "${GRAFEL_LLD:-}" ] || give_up
case $GRAFEL_WINSDK in /*) winsdk=$GRAFEL_WINSDK ;; *) winsdk="$orig/$GRAFEL_WINSDK" ;; esac
case $GRAFEL_LLD in /*) lld=$GRAFEL_LLD ;; *) lld="$orig/$GRAFEL_LLD" ;; esac
winsdk=$(cd "$winsdk" 2>/dev/null && pwd) || give_up
lld=$(cd "$lld" 2>/dev/null && pwd) || give_up
if [ -x "$lld/lld-link" ] && { [ -x "$lld/llvm-lib" ] || [ -x "$lld/llvm-ar" ]; }; then
  lldbin=$lld
elif [ -x "$lld/bin/lld-link" ] && { [ -x "$lld/bin/llvm-lib" ] || [ -x "$lld/bin/llvm-ar" ]; }; then
  lldbin=$lld/bin
else
  give_up
fi

for d in "$winsdk/crt/include" "$winsdk/sdk/include/ucrt" "$winsdk/sdk/include/shared" "$winsdk/sdk/include/um" \
         "$winsdk/crt/lib/x86_64" "$winsdk/sdk/lib/um/x86_64" "$winsdk/sdk/lib/ucrt/x86_64"; do
  [ -d "$d" ] || give_up
done

clang=${CLANG:-}
if [ -z "$clang" ]; then
  for c in clang cc; do
    if command -v "$c" >/dev/null 2>&1; then clang=$c; break; fi
  done
fi
[ -n "$clang" ] || { echo "build-windows: a C compiler (clang or cc) is needed" >&2; exit 3; }

stage=dist/windows-x64
work=dist/.windows
rm -rf "$stage" "$work"
mkdir -p "$work/winsdk/crt" "$work/winsdk/sdk/include" "$work/lib" "$stage"
cp -R "$winsdk/crt/include" "$work/winsdk/crt/include"
cp -R "$winsdk/sdk/include/ucrt" "$work/winsdk/sdk/include/ucrt"
cp -R "$winsdk/sdk/include/shared" "$work/winsdk/sdk/include/shared"
cp -R "$winsdk/sdk/include/um" "$work/winsdk/sdk/include/um"
export PATH="$lldbin:$PATH"
export BLOOD_LLVM_BIN="$lldbin"
# Blood compiles each package with its own include folders; give every C file the Windows SDK headers.
clang_abs=$(command -v "$clang")
printf '#!/bin/sh\nexec "%s" -I"%s" -I"%s" -I"%s" -I"%s" "$@"\n' \
  "$clang_abs" "$winsdk/crt/include" "$winsdk/sdk/include/ucrt" "$winsdk/sdk/include/shared" "$winsdk/sdk/include/um" > "$work/cc"
chmod +x "$work/cc"
export BLOOD_CC="$work/cc"
export LIB="$winsdk/crt/lib/x86_64;$winsdk/sdk/lib/um/x86_64;$winsdk/sdk/lib/ucrt/x86_64;$work/lib"

wininc=(-I"$winsdk/crt/include" -I"$winsdk/sdk/include/ucrt" -I"$winsdk/sdk/include/shared" -I"$winsdk/sdk/include/um")

"$clang" --target=x86_64-pc-windows-msvc -O3 -w "${wininc[@]}" -c libs/bloody-sqlite/src/c/db_sqlite.c -o "$work/db_sqlite.obj"
if [ -x "$lldbin/llvm-lib" ]; then
  "$lldbin/llvm-lib" /machine:x64 "/out:$work/lib/bloodysqlite.lib" "$work/db_sqlite.obj"
else
  "$lldbin/llvm-ar" rcs "$work/lib/bloodysqlite.lib" "$work/db_sqlite.obj"
fi
cp "$work/lib/bloodysqlite.lib" "$work/lib/libbloodysqlite.lib"

for dir in grammars/*/; do
  dir=${dir%/}; lang=${dir##*/}
  case $lang in built|built-*) continue ;; esac
  version=$(sed -n 's/.*"version" *: *"\([^"]*\)".*/\1/p' "$dir/grammar.json")
  [ -n "$version" ] || { echo "build-windows: no version in $dir/grammar.json" >&2; exit 1; }
  pack=$stage/grammars/built/$lang/$version
  mkdir -p "$pack"
  extra=()
  [ "$lang" = typescript ] && extra=(-Ivendor/typescript/typescript/src)
  [ "$lang" = tsx ] && extra=(-Ivendor/typescript/tsx/src)
  "$clang" --target=x86_64-pc-windows-msvc -O3 -w -shared -nostdlib \
    "${wininc[@]}" -Ivendor/core/include -Ivendor/core/src ${extra[@]+"${extra[@]}"} \
    -fuse-ld=lld -Wl,/NOENTRY -Wl,/EXPORT:tree_sitter_$lang \
    -Wl,/DEFAULTLIB:ucrt.lib -Wl,/DEFAULTLIB:libvcruntime.lib -Wl,/DEFAULTLIB:libcmt.lib -Wl,/DEFAULTLIB:kernel32.lib \
    "$dir"/*.c -o "$pack/grammar.dll"
  cp "$dir/query.scm" "$pack/query.scm"
  cp "$dir/grammar.json" "$pack/grammar.json"
done

if ! $BLOOD build grafel.main --target windows-x64 -o "$stage/grafel.exe" > "$work/blood.log" 2>&1; then
  grep -v '^warning: ignoring "' "$work/blood.log" >&2 || true
  rm -f "$stage/grafel.exe"
  echo "build-windows: the build failed" >&2
  exit 1
fi
grep -vE '^warning: ignoring "|^ok:' "$work/blood.log" || true

[ -e rules/.written ] || { echo "rules/ is not made: run tools/build.sh first"; exit 1; }
mkdir -p "$stage/rules"
cp -R rules/. "$stage/rules/"
rm -f "$stage/rules/.written"
cp LICENSE "$stage/LICENSE"
rm -rf "$work"
