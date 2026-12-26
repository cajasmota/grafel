#!/bin/bash
# tools/make-pack-index.sh <folder>   Makes a pack source in <folder> from grammars/built: one pack
# file per installed version, and index.json. The layouts: docs/06-grammars.md.
[ $# = 1 ] || { echo "usage: tools/make-pack-index.sh <folder>" >&2; exit 3; }
set -eu
export LC_ALL=C
mkdir -p "$1"
out=$(cd "$1" && pwd)
cd "$(dirname "$0")/.."

case $(uname -s) in Darwin) os=macos so=.dylib;; *) os=linux so=.so;; esac
case $(uname -m) in arm64|aarch64) arch=arm64;; *) arch=x86_64;; esac
platform=$os-$arch

# uvarint <n>: 7 bits per byte, low bits first.
uvarint() {
  local n=$1
  while [ "$n" -ge 128 ]; do printf "\\$(printf '%03o' $((n % 128 + 128)))"; n=$((n / 128)); done
  printf "\\$(printf '%03o' "$n")"
}

# part <name> <file>
part() {
  uvarint ${#1}; printf '%s' "$1"
  uvarint $(($(wc -c < "$2"))); cat "$2"
}

# text <key> <grammar.json>, number <key> <grammar.json>
text() { sed -n 's/.*"'"$1"'" *: *"\([^"]*\)".*/\1/p' "$2"; }
number() { sed -n 's/.*"'"$1"'" *: *\([0-9][0-9]*\).*/\1/p' "$2"; }

entries=
# Two levels deep only, so the broken packs of the tests are not taken.
for json in grammars/built/*/*/grammar.json; do
  [ -e "$json" ] || { echo "nothing in grammars/built: run tools/build-grammars.sh" >&2; exit 3; }
  dir=${json%/grammar.json}
  language=$(text language "$json"); version=$(text version "$json")
  abi=$(number abi "$json"); extractor=$(number extractor "$json")
  [ -n "$language" ] && [ -n "$version" ] && [ -n "$abi" ] && [ -n "$extractor" ] || { echo "cannot read $json" >&2; exit 3; }
  file=$language-$version-e$extractor-$platform.pack
  { printf 'GPPK'; part grammar.json "$json"; part query.scm "$dir/query.scm"; part library "$dir/grammar$so"; } > "$out/$file.tmp"
  mv "$out/$file.tmp" "$out/$file"
  size=$(($(wc -c < "$out/$file")))
  sum=$(shasum -a 256 "$out/$file" | cut -d' ' -f1)
  entries="$entries${entries:+,}
  {\"language\":\"$language\",\"version\":\"$version\",\"platform\":\"$platform\",\"abi\":$abi,\"extractor\":$extractor,\"file\":\"$file\",\"size\":$size,\"sha256\":\"$sum\"}"
  echo "packed $file ($size bytes)"
done
printf '{"format":1,"packs":[%s\n]}\n' "$entries" > "$out/index.json.tmp"
mv "$out/index.json.tmp" "$out/index.json"
