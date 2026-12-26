#!/bin/bash
# tools/check-intel.sh   Runs all examples with the Intel half of dist/macos-universal/grafel under Rosetta,
# and compares the graph of all examples in one repository with that of the normal program.
cd "$(dirname "$0")/.." || exit 1
root=$(pwd)
if [ "$(uname -s)" != Darwin ] || ! arch -x86_64 /usr/bin/true >/dev/null 2>&1; then
  echo "check-intel: Rosetta is not available; the Intel program cannot run here" >&2
  exit 3
fi
prog=$root/dist/macos-universal/grafel
grammars=$root/dist/macos-universal/grammars/built
[ -x "$prog" ] || { echo "check-intel: no $prog; run tools/build.sh --universal" >&2; exit 3; }
[ -d "$grammars" ] || { echo "check-intel: no $grammars; run tools/build.sh --universal" >&2; exit 3; }
[ -x "$root/grafel" ] || { echo "check-intel: no $root/grafel; run tools/build.sh" >&2; exit 3; }

tmp=$(mktemp -d "${TMPDIR:-/tmp}/grafel-intel.XXXXXX") || exit 1
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin"
# Under Rosetta Apple's git cannot start: its libxcrun is arm64 only.
cat > "$tmp/bin/git" <<'GIT'
#!/bin/sh
exec arch -arm64 /Library/Developer/CommandLineTools/usr/bin/git "$@"
GIT
cat > "$tmp/grafel-intel" <<WRAP
#!/bin/sh
exec arch -x86_64 "$prog" "\$@"
WRAP
chmod +x "$tmp/bin/git" "$tmp/grafel-intel"

export PATH="$tmp/bin:$PATH"
export GRAFEL_GRAMMARS="$grammars"
export GRAFEL_PROGRAM="$tmp/grafel-intel"
code=0

python3 tools/examples.py || code=1

python3 - "$root" "$tmp" <<'PY' || code=1
import difflib, os, shutil, subprocess, sys
root, tmp = sys.argv[1], sys.argv[2]
repo = os.path.join(tmp, "repo")
os.makedirs(repo)
examples = os.path.join(root, "examples")
for n in sorted(os.listdir(examples)):
    src = os.path.join(examples, n)
    if os.path.isdir(src):
        shutil.copytree(src, os.path.join(repo, n), ignore=shutil.ignore_patterns("expected", ".git"), symlinks=True)
git = ["git", "-c", "user.name=t", "-c", "user.email=t", "-C", repo]
for a in (["init", "-q"], ["add", "-Af"], ["commit", "-qm", "x"]):
    r = subprocess.run(git + a, capture_output=True, text=True)
    if r.returncode:
        print("check-intel: git " + a[0] + " failed: " + (r.stderr or r.stdout).strip(), file=sys.stderr)
        sys.exit(1)

def index(prog, grammars, out, home):
    env = {**os.environ, "GRAFEL_HOME": home, "GRAFEL_GRAMMARS": grammars, "HOME": tmp, "GIT_CONFIG_GLOBAL": "/dev/null"}
    r = subprocess.run(prog + ["index", repo, out], cwd=root, env=env, capture_output=True, text=True)
    if r.returncode:
        print("check-intel: index failed (" + " ".join(prog) + "): " + (r.stderr or r.stdout)[-1000:], file=sys.stderr)
        return False
    return True

arm = [os.path.join(root, "grafel")]
intel = ["arch", "-x86_64", os.path.join(root, "dist/macos-universal/grafel")]
if not index(arm, os.path.join(root, "grammars/built"), os.path.join(tmp, "index-arm"), os.path.join(tmp, "home-arm")):
    sys.exit(1)
if not index(intel, os.path.join(root, "dist/macos-universal/grammars/built"), os.path.join(tmp, "index-x64"), os.path.join(tmp, "home-x64")):
    sys.exit(1)
sys.path.insert(0, os.path.join(root, "tools"))
import examples as ex
want = ex.dump(os.path.join(tmp, "index-arm", "graph.db"))
got = ex.dump(os.path.join(tmp, "index-x64", "graph.db"))
if want == got:
    print("all examples in one repository: the same graph")
else:
    print("all examples in one repository: differ")
    print("".join(list(difflib.unified_diff(want.splitlines(True), got.splitlines(True), "arm64", "x86_64", n=0))[:40]))
    sys.exit(1)
PY
exit $code
