#!/bin/bash
# libs/bloody-sqlite/tools/build-libs.sh [arm64|x86_64]   Compiles SQLite once into the folder of that processor,
# which package.blood links. Blood compiles every C file at every link, and SQLite takes 11 s. Does nothing when the
# library is newer than its sources. Without a processor, that of the machine. Linux has one folder, as before.
cd "$(dirname "$0")/.." || exit 1
set -eu
flags=
case $(uname -s) in
Darwin)
  arch=$(uname -m)
  if [ $# -gt 0 ]; then arch=$1; fi
  case $arch in
    arm64|aarch64) arch=arm64; out=vendor/built/libbloodysqlite.a ;;
    x86_64|amd64) arch=x86_64; out=vendor/built-x86_64/libbloodysqlite.a ;;
    *) echo "tools/build-libs.sh: unknown processor: $arch" >&2; exit 2 ;;
  esac
  flags="-arch $arch -mmacosx-version-min=15.0"
  ;;
*)
  out=vendor/built/libbloodysqlite.a
  ;;
esac
[ -e "$out" ] && [ -z "$(find src/c/db_sqlite.c vendor/sqlite tools/build-libs.sh -type f -newer "$out" | head -1)" ] && exit 0
dir=$(dirname "$out")
mkdir -p "$dir"
${CC:-cc} -O3 -w -fPIC $flags -c src/c/db_sqlite.c -o "$dir/db_sqlite.o"
ar rcs "$out.tmp" "$dir/db_sqlite.o" 2>/dev/null
mv "$out.tmp" "$out"; rm "$dir/db_sqlite.o"
echo "built $out"
