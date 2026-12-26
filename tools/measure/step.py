"""step.py STEP [COPIES [PATTERN]]   One step of `grafel index`, before and after your change.

STEP is a part of a line of `grafel index --times`, for instance `resolve csharp`, `docs` or `stage-db-search`.
The input is all examples, or those whose name has PATTERN, COPIES times (default 60), in one repository. Take so many copies
that the step needs about a second. The program of the last commit is built beside
yours, both index the same files from nothing five times in turn, and the best time and the smallest peak count.
Exit 0 when the time or the memory is at least 10% lower and neither is more than 5% higher (other work on the machine moves it by some percent); 1 when not."""
import os, re, shutil, subprocess, sys, tempfile
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main(a):
    step, copies = a[0], int(a[1]) if len(a) > 1 else 60
    with tempfile.TemporaryDirectory() as d:
        repo, base = d + "/repo", d + "/base"; os.makedirs(repo); os.makedirs(base)
        for i in range(copies):
            for n in sorted(os.listdir(T + "/examples")):
                if len(a) < 3 or a[2] in n:
                    shutil.copytree(f"{T}/examples/{n}", f"{repo}/c{i}/{n}", ignore=shutil.ignore_patterns("expected", ".git"), symlinks=True)
        git = ["git", "-c", "user.name=x", "-c", "user.email=x@x", "-C", repo]
        subprocess.run(git + ["init", "-q"], check=True); subprocess.run(git + ["add", "-A"], check=True, stderr=subprocess.DEVNULL)
        tar = subprocess.Popen(["git", "-C", T, "archive", "HEAD"], stdout=subprocess.PIPE)
        subprocess.run(["tar", "-x", "-C", base], stdin=tar.stdout, check=True)
        shutil.copytree(T + "/grammars/built", base + "/grammars/built", dirs_exist_ok=True)
        subprocess.run([base + "/tools/build.sh"], check=True, stdout=subprocess.DEVNULL)
        best = {}
        for _ in range(5):
            for who, tree in (("before", base), ("after", T)):
                shutil.rmtree(d + "/i", ignore_errors=True); shutil.rmtree(d + "/h", ignore_errors=True)
                p = subprocess.run([tree + "/grafel", "index", repo, d + "/i", "--times"], cwd=tree, capture_output=True, text=True,
                                   env={**os.environ, "GRAFEL_HOME": d + "/h", "GRAFEL_GRAMMARS": tree + "/grammars/built"})
                L = [l for l in (p.stdout + p.stderr).splitlines() if l.startswith("time ") and step in l]
                if not L: sys.exit(f"no line of --times has `{step}` (exit {p.returncode}): {p.stderr[-300:]}")
                s = sum(float(re.search(r": ([\d.]+) s", l)[1]) for l in L); m = max([int(x) for l in L for x in re.findall(r"peak rss (\d+) MB", l)] or [0])
                o = best.get(who, (1e9, 10**9)); best[who] = (min(o[0], s), min(o[1], m))
        (s0, m0), (s1, m1) = best["before"], best["after"]
        print(f"{step}: before {s0:.2f} s {m0} MB, after {s1:.2f} s {m1} MB")
        better = s1 <= s0 * .9 or m1 <= m0 * .9 and m0 > 0
        sys.exit(0 if better and s1 <= s0 * 1.05 and m1 <= m0 * 1.05 else 1)


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1:])
