#!/bin/bash
# tools/build-libs.sh   Compiles SQLite once into vendor/built/libgrafelsqlite.a, which package.blood links. Blood compiles
# every C file at every link, and SQLite takes 11 s. Does nothing when the library is newer than its sources.
cd "$(dirname "$0")/.." || exit 1
set -eu
out=vendor/built/libgrafelsqlite.a
[ -e "$out" ] && [ -z "$(find src/c/db_sqlite.c vendor/sqlite tools/build-libs.sh -type f -newer "$out" | head -1)" ] && exit 0
mkdir -p vendor/built
min=; [ "$(uname -s)" = Darwin ] && min=-mmacosx-version-min=15.0
${CC:-cc} -O3 -w -fPIC $min -c src/c/db_sqlite.c -o vendor/built/db_sqlite.o
ar rcs "$out.tmp" vendor/built/db_sqlite.o 2>/dev/null
mv "$out.tmp" "$out"; rm vendor/built/db_sqlite.o
echo "built $out"
