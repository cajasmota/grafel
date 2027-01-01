# source tools/env.sh     The compiler of the project, one version for all; and a build cache for each copy.
root="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)"
export BLOOD_TOOLCHAIN=local BLOOD_JOBS="${BLOOD_JOBS:-2}" LC_ALL=C
export BLOOD_CACHE_DIR="$HOME/.cache/grafel-dev/build/$(basename "$root")"
export BLOOD="$HOME/.cache/grafel-dev/toolchain/0.0.30/blood"
# The compiler in Xcode 26.1 is older than macOS 27 and its checkers crash. Use the newer one if it is installed.
[ -x /Library/Developer/CommandLineTools/usr/bin/cc ] && export DEVELOPER_DIR=/Library/Developer/CommandLineTools
true
