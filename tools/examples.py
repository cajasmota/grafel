#!/usr/bin/env python3
"""Runs the examples: small projects in examples/<name>/, indexed by ./grafel, against what must come out.

  tools/examples.py [NAME...]          all, or those whose name contains one of the words
  tools/examples.py --write NAME...    writes what comes out as the expected result; read the change before you keep it

examples/<name>/expected/graph.txt     nodes and links of the graph, sorted
examples/<name>/expected/answers.txt   questions, each line `$ callers Orders.place` followed by the exact answer; optional
examples/<name>/expected/open.txt      what is wrong or missing and not built yet; such an example is counted and not run
Everything beside expected/ is the project. Each is copied into a folder of its own and is a git repository there."""
import concurrent.futures, difflib, os, shutil, sqlite3, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIND = {1: "folder", 2: "file", 3: "type", 4: "function", 6: "route", 7: "endpoint", 8: "topic", 9: "table", 10: "job", 11: "machine", 12: "schedule", 13: "gateway"}
LINK = {1: "CALLS", 2: "IMPORTS", 3: "EXTENDS", 4: "IMPLEMENTS", 5: "CREATES", 6: "ROUTES_TO", 7: "SUBSCRIBES_TO", 8: "PUBLISHES_TO", 9: "MAPS_TO", 10: "MAY_CALL", 11: "RUNS", 12: "SENDS_TO", 13: "RECEIVES_FROM", 14: "READS", 15: "WRITES", 16: "MAY_READ", 17: "MAY_WRITE", 18: "TRIGGERS", 19: "PASSES_NAME"}
OUTSIDE = 2147483648


def dump(db):
    """The graph as sorted lines that a person can read."""
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True); q = lambda s: c.execute(s).fetchall()
    files = dict(q("select node,path from file")); N = {r[0]: r[1:] for r in q("select id,name,owner,kind,file,line,extra from node")}
    out = {i: n for i, n in q("select id,name from outside")}
    def name(i):
        if i not in N: return "outside " + str(out.get(i - OUTSIDE, out.get(i, i)))
        n, o, k, *_ = N[i]; up = N.get(o); return f"{up[0]}.{n}" if up and up[2] in (3, 4) and not n.startswith(up[0] + ".") else n
    L = []
    for i, (n, o, k, f, line, extra) in N.items():
        if k > 1: L.append(f"{KIND.get(k, k)} {name(i)}  {files.get(f, '-')}:{line}" + (f"  [{extra}]" if extra else ""))
    for o, n, t, line in q("select owner,name,type,line from field"): L.append(f"field {name(o)}.{n}: {t or '-'}  :{line}")
    for a, k, b, line in q("select src,kind,dst,line from link"): L.append(f"{name(a)} -{LINK.get(k, k)}-> {name(b)}  :{line}")
    for s, k, v in q("select subject,key,value from fact"): L.append(f"fact {name(s)} {k} = {v}")
    c.close(); return "".join(x + "\n" for x in sorted(L))


def one(name, write):
    src = f"{ROOT}/examples/{name}"; want = f"{src}/expected"
    if not write and os.path.exists(f"{want}/open.txt"): return name, "open", ""
    tmp = tempfile.mkdtemp(prefix="grafel-example-"); env = {**os.environ, "GRAFEL_GRAMMARS": f"{ROOT}/grammars/built", "HOME": tmp, "GIT_CONFIG_GLOBAL": "/dev/null"}
    run = lambda *a, cwd=ROOT: subprocess.run(a, cwd=cwd, env=env, capture_output=True, text=True)
    try:
        shutil.copytree(src, f"{tmp}/p", ignore=lambda d, fs: ["expected"] if d == src else []); git = ("git", "-c", "user.name=t", "-c", "user.email=t")
        run("git", "init", "-q", cwd=f"{tmp}/p"); run("git", "add", "-Af", cwd=f"{tmp}/p"); run(*git, "commit", "-qm", "x", cwd=f"{tmp}/p")
        p = run("./grafel", "index", f"{tmp}/p", f"{tmp}/i")
        if p.returncode: return name, "failed", (p.stderr or p.stdout)[-600:]
        got = {"graph.txt": dump(f"{tmp}/i/graph.db")}
        if os.path.exists(f"{want}/answers.txt"):
            a = ""
            for l in open(f"{want}/answers.txt", encoding="utf-8"):
                if l.startswith("$ "): w = l[2:].split(); r = run("./grafel", w[0], f"{tmp}/i", *w[1:]); a += l + r.stdout + r.stderr
            got["answers.txt"] = a
        diff = ""
        for f, g in got.items():
            p = f"{want}/{f}"; old = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
            if write: os.makedirs(want, exist_ok=True); open(p, "w", encoding="utf-8").write(g)
            if old != g: diff += "".join(list(difflib.unified_diff(old.splitlines(True), g.splitlines(True), f"{name}/{f} expected", "came", n=0))[:40])
        return name, ("written" if diff else "same") if write else ("differs" if diff else "same"), diff
    finally: shutil.rmtree(tmp, ignore_errors=True)


def main(a):
    write = "--write" in a; words = [x for x in a if x != "--write"]; t0 = time.time()
    if write and not words: print("--write needs a name"); return 2
    names = sorted(os.path.relpath(d, f"{ROOT}/examples") for d, ds, _ in os.walk(f"{ROOT}/examples") if "expected" in ds); names = [n for n in names if not words or any(w in n for w in words)]
    if not names: print("no such example"); return 1
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("EXAMPLES_JOBS", "6"))) as e: R = list(e.map(lambda n: one(n, write), names))
    for n, r, d in R:
        if r in ("failed", "differs", "written"): print(f"{r}: {n}\n{d}")
    count = lambda r: sum(x[1] == r for x in R)
    print(f"{len(R)} examples: {count('same')} as expected, {count('differs')} differ, {count('failed')} failed, {count('open')} open, {count('written')} written; {time.time() - t0:.1f} s"); return bool(count("differs") + count("failed"))


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
