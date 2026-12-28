#!/usr/bin/env python3
"""What an edit costs with 20 more steps that are not concerned (docs/plan/one-second.md).

  tools/idle.py REPOSITORY_COPY

Indexes the copy with 0 and with 20 idle steps (GRAFEL_IDLE_STEPS), makes 5 edits (a comment at the end of a source
file, one file each) and indexes after each. Prints the middle time (the median) of the 5 and the difference. Idle steps
must change no node and no link: the counts are compared and the difference is said. Every edit is taken back and the
index folders are removed at the end. The copy must be a git repository; it is changed while this runs."""
import os, shutil, sqlite3, statistics, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAM = os.path.abspath(os.environ.get("GRAFEL_PROGRAM") or f"{ROOT}/grafel")
GRAMMARS = os.path.abspath(os.environ.get("GRAFEL_GRAMMARS") or f"{ROOT}/grammars/built")
CODE = (".java", ".cs", ".go", ".py", ".ts", ".tsx", ".js", ".jsx", ".vb", ".rb", ".php", ".kt")
EDITS = 5
COUNTS = (0, 20)


def comment_for(rel):
    return "#" if rel.endswith((".py", ".rb", ".sh")) else "//"


def sources(root):
    """The code files of the copy, sorted, so that every run edits the same ones."""
    out = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if out.returncode:
        sys.exit(f"idle.py: {root} is not a git repository; commit the copy first")
    files = [f for f in sorted(out.stdout.splitlines()) if f.endswith(CODE)]
    if len(files) < EDITS:
        sys.exit(f"idle.py: {root} has {len(files)} code files; {EDITS} are needed for the edits")
    return files[:EDITS]


def env_for(idle, home):
    """The environment of indexing: the grammars of the program, and a home of its own."""
    return {**os.environ, "GRAFEL_GRAMMARS": GRAMMARS, "GRAFEL_HOME": home, "HOME": home, "GIT_CONFIG_GLOBAL": os.devnull,
            "GRAFEL_IDLE_STEPS": str(idle)}


def index(root, folder, idle, home):
    """Indexes `root` into `folder`; returns the seconds it took. A failure stops the run and says what was printed."""
    start = time.perf_counter()
    r = subprocess.run([PROGRAM, "index", root, folder], env=env_for(idle, home), capture_output=True, text=True, encoding="utf-8", errors="replace")
    took = time.perf_counter() - start
    if r.returncode:
        sys.exit(f"idle.py: grafel index failed with {r.returncode} ({idle} idle steps):\n{r.stderr[-2000:]}")
    return took


def graph_counts(folder):
    """Nodes and links of the graph of an index folder."""
    c = sqlite3.connect(f"file:{os.path.join(folder, 'graph.db')}?mode=ro", uri=True)
    try:
        return c.execute("select count(*) from node").fetchone()[0], c.execute("select count(*) from link").fetchone()[0]
    finally:
        c.close()


def measure(root, files, idle, base):
    """Indexes the copy with `idle` idle steps, then after each of the edits. Every edit is taken back before it returns."""
    folder, home = os.path.join(base, f"idle{idle}"), os.path.join(base, f"home{idle}")
    os.makedirs(home)
    originals = {}
    try:
        index(root, folder, idle, home)
        counts = [graph_counts(folder)]
        times = []
        for k, rel in enumerate(files):
            path = os.path.join(root, rel)
            with open(path, "rb") as f: originals[path] = f.read()
            with open(path, "ab") as f: f.write(f"\n{comment_for(rel)} idle edit {k}\n".encode("utf-8"))
            times.append(index(root, folder, idle, home))
            counts.append(graph_counts(folder))
        return times, counts
    finally:
        for path, data in originals.items():
            with open(path, "wb") as f: f.write(data)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.split("\n\n")[0] + "\n  usage: tools/idle.py REPOSITORY_COPY")
    root = os.path.abspath(sys.argv[1])
    files = sources(root)
    base = tempfile.mkdtemp(prefix="grafel-idle-")
    try:
        result = {idle: measure(root, files, idle, base) for idle in COUNTS}
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print(f"{EDITS} edits in {', '.join(files)}")
    for idle in COUNTS:
        times, _ = result[idle]
        print(f"  {idle:>2} idle steps: middle {statistics.median(times):.3f} s   ({', '.join(f'{t:.3f}' for t in times)})")
    diff = statistics.median(result[COUNTS[1]][0]) - statistics.median(result[COUNTS[0]][0])
    print(f"  difference: {diff:+.3f} s")
    same = result[COUNTS[0]][1] == result[COUNTS[1]][1]
    nodes, links = result[COUNTS[0]][1][-1]
    if same:
        print(f"graph: {nodes} nodes and {links} links after each edit, the same with 0 and with {COUNTS[1]} idle steps")
    else:
        print(f"graph DIFFERS with idle steps: 0 idle {result[COUNTS[0]][1]}, {COUNTS[1]} idle {result[COUNTS[1]][1]} (nodes, links)")
        sys.exit(1)


if __name__ == "__main__":
    main()
