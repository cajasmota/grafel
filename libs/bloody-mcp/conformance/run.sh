#!/bin/bash
# Runs the official MCP server conformance tests of the conformance server through the test bridge.
# Needs node and npm; the package is installed once into a cache folder.
set -u

here="$(cd "$(dirname "$0")" && pwd)"
lib="$(cd "$here/.." && pwd)"
BLOOD="${BLOOD:-blood}"

if ! command -v node >/dev/null 2>&1; then
    echo "bloody-mcp conformance: node is missing" >&2
    exit 3
fi
if ! command -v npm >/dev/null 2>&1; then
    echo "bloody-mcp conformance: npm is missing" >&2
    exit 3
fi

version=0.2.0
cache="${XDG_CACHE_HOME:-$HOME/.cache}/bloody-mcp-conformance/$version"
cli="$cache/node_modules/@modelcontextprotocol/conformance/dist/index.js"
if [ ! -f "$cli" ]; then
    mkdir -p "$cache"
    echo "bloody-mcp conformance: installing @modelcontextprotocol/conformance@$version (network, first run only)"
    if ! npm install --prefix "$cache" --no-save --no-package-lock --ignore-scripts --no-audit --no-fund \
        "@modelcontextprotocol/conformance@$version" >"$cache/install.log" 2>&1; then
        cat "$cache/install.log" >&2
        echo "bloody-mcp conformance: could not install @modelcontextprotocol/conformance@$version" >&2
        exit 2
    fi
fi

tmp="$(mktemp -d)"
bridge_pid=""
cleanup() {
    if [ -n "$bridge_pid" ]; then
        kill "$bridge_pid" 2>/dev/null
        wait "$bridge_pid" 2>/dev/null
    fi
    rm -rf "$tmp"
}
trap cleanup EXIT

if ! (cd "$lib" && "$BLOOD" build bloody.mcp.conformance.main -o "$tmp/server" >"$tmp/build.log" 2>&1); then
    cat "$tmp/build.log" >&2
    exit 2
fi

node "$here/bridge.mjs" "$tmp/url" "$tmp/server" >"$tmp/bridge.log" 2>&1 &
bridge_pid=$!
for _ in $(seq 1 200); do
    [ -s "$tmp/url" ] && break
    sleep 0.05
done
if [ ! -s "$tmp/url" ]; then
    cat "$tmp/bridge.log" >&2
    echo "bloody-mcp conformance: the bridge did not start" >&2
    exit 2
fi
url="$(cat "$tmp/url")"

: >"$tmp/summaries"
run_spec() {
    local tag="$1"
    shift
    local out="$tmp/out-$tag.txt"
    node "$cli" server --url "$url" "$@" -o "$tmp/results-$tag" >"$out" 2>&1
    local rc=$?
    sed -n 's/^[^ ]* \([^:]*\): \([0-9][0-9]*\) passed, \([0-9][0-9]*\) failed$/'"$tag"'\t\1\t\2\t\3/p' "$out" >>"$tmp/summaries"
    if ! grep -q '^=== SUMMARY ===$' "$out"; then
        cat "$out" >&2
        echo "bloody-mcp conformance: $tag run did not finish (exit $rc)" >&2
        return 1
    fi
    return 0
}

failed_run=0
run_spec latest || failed_run=1
run_spec 2025-11-25 --spec-version 2025-11-25 || failed_run=1

awk -F'\t' \
    -v passfile="$tmp/passed" \
    -v failfile="$tmp/failed" \
    -v offfile="$tmp/offered" \
    -v countfile="$tmp/counts" '
    BEGIN { pc = 0; fc = 0; oc = 0; bad = 0 }
    FNR == NR {
        line = $0
        sub(/^[ \t]+/, "", line)
        if (line == "" || line ~ /^#/) next
        i = index(line, ":")
        if (i == 0) {
            print "bloody-mcp conformance: not-offered line has no reason: " line > "/dev/stderr"
            bad = 1
            next
        }
        name = substr(line, 1, i - 1)
        reason = substr(line, i + 1)
        gsub(/^[ \t]+|[ \t]+$/, "", name)
        gsub(/^[ \t]+|[ \t]+$/, "", reason)
        off[name] = reason
        next
    }
    {
        n = $2
        seen[n] = 1
        if (!(n in minpass) || $3 + 0 < minpass[n]) minpass[n] = $3 + 0
        if ($4 + 0 > 0) failedrun[n] = 1
    }
    END {
        for (n in seen) {
            if (n in off) {
                if (!(n in failedrun) && minpass[n] > 0) {
                    print "bloody-mcp conformance: not-offered scenario passed completely: " n > "/dev/stderr"
                    bad = 1
                } else {
                    print n "\t" off[n] > offfile
                    oc++
                }
            } else if (n in failedrun) {
                print n > failfile
                fc++
            } else {
                print n > passfile
                pc++
            }
        }
        if (bad) exit 2
        print (pc + 0) " " (fc + 0) " " (oc + 0) > countfile
    }
' "$here/not-offered.txt" "$tmp/summaries"
awk_rc=$?
if [ -s "$tmp/counts" ]; then
    read -r passed failed not_offered <"$tmp/counts"
else
    passed=0; failed=0; not_offered=0
fi

node - "$here/not-offered.txt" "$tmp" "$tmp/failed" >"$tmp/checkcounts" <<'NODE'
import fs from 'node:fs';
import path from 'node:path';

const [offPath, tmp, failedPath] = process.argv.slice(2);
const off = new Set();
for (const raw of fs.readFileSync(offPath, 'utf8').split('\n')) {
  const line = raw.trim();
  if (line === '' || line.startsWith('#')) continue;
  const at = line.indexOf(':');
  if (at > 0) off.add(line.slice(0, at).trim());
}
const failedScenarios = new Set(
  fs.existsSync(failedPath)
    ? fs.readFileSync(failedPath, 'utf8').split('\n').map((s) => s.trim()).filter(Boolean)
    : [],
);
function bridgeDecided(check) {
  const text = `${check.id ?? ''} ${check.name ?? ''} ${check.description ?? ''}`;
  return /\b(400|404)\b|header.?mismatch|-32020/i.test(text);
}
let passedChecks = 0;
let failedChecks = 0;
let bridgeChecks = 0;
for (const tag of ['latest', '2025-11-25']) {
  const root = path.join(tmp, `results-${tag}`);
  if (!fs.existsSync(root)) continue;
  for (const entry of fs.readdirSync(root)) {
    const dir = path.join(root, entry);
    const checksPath = path.join(dir, 'checks.json');
    if (!fs.existsSync(checksPath)) continue;
    const match = entry.match(/^server-(.+?)-\d{4}-\d{2}-\d{2}T/);
    const scenario = match ? match[1] : entry;
    if (off.has(scenario)) continue;
    const checks = JSON.parse(fs.readFileSync(checksPath, 'utf8'));
    for (const check of checks) {
      if (check.status === 'FAILURE') {
        failedChecks += 1;
      } else if (check.status === 'SUCCESS') {
        if (failedScenarios.has(scenario)) continue;
        if (bridgeDecided(check)) bridgeChecks += 1;
        else passedChecks += 1;
      }
    }
  }
}
console.log(`${passedChecks} ${failedChecks} ${bridgeChecks}`);
NODE
read -r passed_checks failed_checks bridge_checks <"$tmp/checkcounts"

echo "passed: $passed"
if [ -s "$tmp/passed" ]; then sort "$tmp/passed" | sed 's/^/  /'; fi
echo "failed: $failed"
if [ -s "$tmp/failed" ]; then sort "$tmp/failed" | sed 's/^/  /'; fi
echo "not offered: $not_offered"
if [ -s "$tmp/offered" ]; then sort "$tmp/offered" | awk -F'\t' '{ print "  " $1 " (" $2 ")" }'; fi
echo "decided by the bridge: $bridge_checks checks"
echo "$passed_checks passed, $failed_checks failed, $not_offered not offered"

if [ "$awk_rc" != 0 ] || [ "$failed_run" != 0 ] || [ "$failed" != 0 ]; then
    exit 1
fi
exit 0
