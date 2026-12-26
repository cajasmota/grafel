#!/bin/bash
# tools/grammar-diff.sh <java|typescript|python> <folder of the other grammar> <repo>
# Compares the facts gp extracts from <repo> with the current grammars/<lang> (before) and with the
# other grammar (after). The other folder has grammar.json, grammar.c, scanner.c and query.scm.
# The repo is read only; it must be a git repository (its tracked files are the input).
# Exit: 0 no difference, 1 differences, 2 gp refused one grammar (its message is printed), 3 usage or environment error.
usage() { echo "usage: tools/grammar-diff.sh <java|typescript|python> <folder of the other grammar> <repo>" >&2; exit 3; }
[ $# -eq 3 ] || usage
lang=$1
case $lang in
  java) ext='*.java';;
  typescript) ext='*.ts';;
  python) ext='*.py';;
  *) echo "unknown language: $lang" >&2; exit 3;;
esac
other=$(cd "$2" 2>/dev/null && pwd) || { echo "no such folder: $2" >&2; exit 3; }
repo=$(cd "$3" 2>/dev/null && pwd) || { echo "no such folder: $3" >&2; exit 3; }
for f in grammar.json grammar.c; do [ -f "$other/$f" ] || { echo "$other has no $f" >&2; exit 3; }; done
git -C "$repo" rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "not a git repository: $repo" >&2; exit 3; }

cd "$(dirname "$0")/.." || exit 3
here=$(pwd)
. tools/env.sh
current=$here/grammars/$lang
[ -f "$current/grammar.json" ] || { echo "no $current/grammar.json" >&2; exit 3; }
case $(uname -s) in Darwin) so=dylib;; *) so=so;; esac
W=$(mktemp -d) || exit 3
trap 'rm -rf "$W"' EXIT

# gp: the one in this folder, rebuilt when a Blood source is newer than it (as tools/accept.sh does).
GP=${GP:-$here/gp}
if [ ! -x "$GP" ] || [ -n "$(find src -name '*.blood' -newer "$GP" 2>/dev/null | head -1)" ]; then
  $BLOOD build gp.main -o "$GP" > "$W/build.log" 2>&1 || { cat "$W/build.log" >&2; echo "gp does not build" >&2; exit 3; }
fi

ver() { sed -n 's/.*"version" *: *"\([^"]*\)".*/\1/p' "$1/grammar.json"; }
abi() { sed -n 's/.*"abi" *: *\([0-9][0-9]*\).*/\1/p' "$1/grammar.json"; }

# build_pack <source folder> <pack root>: one compiler process, then grammar.json and query.scm copied in.
# Prints the pack folder <pack root>/<lang>/<version>, which gp opens through GP_GRAMMARS=<pack root>.
build_pack() {
  local src=$1 out=$2 version pack extra=
  version=$(ver "$src")
  [ -n "$version" ] || { echo "no version in $src/grammar.json" >&2; return 1; }
  pack=$out/$lang/$version
  mkdir -p "$pack" || return 1
  [ $lang = typescript ] && extra="-I$here/vendor/typescript/typescript/src"
  echo "compiling $src" >&2
  ${CC:-cc} -O2 -w -shared -fPIC -I"$src" $extra "$src"/*.c -o "$pack/grammar.$so" >&2 || { echo "does not compile: $src" >&2; return 1; }
  cp "$src/query.scm" "$pack/query.scm" && cp "$src/grammar.json" "$pack/grammar.json" || { echo "missing query.scm or grammar.json in $src" >&2; return 1; }
  echo "$pack"
}
before_pack=$(build_pack "$current" "$W/before") || exit 3
after_pack=$(build_pack "$other" "$W/after") || exit 3

# The tracked files of the repo, in one list for both runs.
git -C "$repo" ls-files -- "$ext" > "$W/list" || { echo "git ls-files failed in $repo" >&2; exit 3; }
files=()
while IFS= read -r f; do files+=("$f"); done < "$W/list"

# refused <side> <pack folder>: gp would not open this grammar or read the repo with it.
refused() {
  local side=$1 pack=$2 at line
  echo "gp refused the $side grammar ($pack):" >&2
  cat "$W/$side.err" >&2
  at=$(sed -n 's/.*query error [0-9]* at byte \([0-9]*\).*/\1/p' "$W/$side.err")
  if [ -n "$at" ]; then
    line=$(( $(head -c "$at" "$pack/query.scm" | wc -l) + 1 ))
    echo "  query.scm line $line: $(sed -n "${line}p" "$pack/query.scm")" >&2
  fi
  exit 2
}

# extract <side> <pack root> <pack folder>: gp rows over every tracked file.
extract() {
  GP_GRAMMARS=$2 "$GP" rows "$lang" "$repo" ${files[@]+"${files[@]}"} > "$W/$1.rows" 2> "$W/$1.err" || refused "$1" "$3"
}
extract before "$W/before" "$before_pack"
extract after "$W/after" "$after_pack"

LC_ALL=C sort "$W/before.rows" > "$W/b.s"
LC_ALL=C sort "$W/after.rows" > "$W/a.s"
LC_ALL=C comm -23 "$W/b.s" "$W/a.s" > "$W/only_before"
LC_ALL=C comm -13 "$W/b.s" "$W/a.s" > "$W/only_after"

echo "before: grammars/$lang  version $(ver "$current")  ABI $(abi "$current")"
echo "after:  $other  version $(ver "$other")  ABI $(abi "$other")"
echo "files: ${#files[@]}, facts before: $(wc -l < "$W/before.rows" | tr -d ' '), after: $(wc -l < "$W/after.rows" | tr -d ' ')"
echo

# One row per kind of fact (column 2 of the output of gp rows).
{
  sed 's/^/B\t/' "$W/before.rows"
  sed 's/^/A\t/' "$W/after.rows"
  sed 's/^/OB\t/' "$W/only_before"
  sed 's/^/OA\t/' "$W/only_after"
} | awk -F'\t' '
  { c[$1 SUBSEP $3]++; seen[$3] = 1 }
  END {
    printf "%-6s %10s %10s %12s %12s\n", "kind", "before", "after", "only before", "only after"
    for (k in seen) printf "%-6s %10d %10d %12d %12d\n", k, c["B" SUBSEP k], c["A" SUBSEP k], c["OB" SUBSEP k], c["OA" SUBSEP k] | "LC_ALL=C sort"
  }'

nb=$(wc -l < "$W/only_before" | tr -d ' ')
na=$(wc -l < "$W/only_after" | tr -d ' ')
if [ "$nb" = 0 ] && [ "$na" = 0 ]; then
  echo
  echo "no difference: the facts are identical"
  exit 0
fi

# First ten differing facts, by file and line. Hex fields are decoded to text.
dec() { [ -n "$1" ] || return 0; printf '%s' "$1" | xxd -r -p | LC_ALL=C tr -c '[:print:]' '?'; }
echo
echo "$nb facts only before, $na only after; first ten:"
{ sed 's/^/before\t/' "$W/only_before"; sed 's/^/after\t/' "$W/only_after"; } \
  | LC_ALL=C sort -t"$(printf '\t')" -k2,2 -k6,6n | head -10 \
  | awk -F'\t' 'BEGIN { OFS = "|" } { print $1, $2, $3, $6, $8, $9, $10 }' > "$W/first"
while IFS='|' read -r side path kind line a b c; do
  echo "  $side  $path:$line  kind $kind  a=\"$(dec "$a")\" b=\"$(dec "$b")\" c=\"$(dec "$c")\""
done < "$W/first"
exit 1
