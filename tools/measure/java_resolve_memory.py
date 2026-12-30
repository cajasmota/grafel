#!/usr/bin/env python3
"""Measure `resolve java` on a deterministic 2,268-file Java corpus.

Each file has 25 classes and 10 helper-calling methods. The run reports peak
RSS and time of `resolve java`, and checks syntax facts, graph and file count
against the pre-change program. By default it records the baseline and
exits 0; with --max-mb MB it exits nonzero when peak RSS is above MB."""
import argparse
import hashlib
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = 2268

# sha256 of syntax.facts and of the canonical graph rows, from HEAD before this change.
EXPECTED = (
    "8f25a4542a904033390cb881710b253db7819d244cf86f745c67855ea14bf050",
    "6d0e26036c59f69273d8ae2ae46c2b3b6c0083134d054e50046979f4244cd74f",
)


def java_file(root, i):
    folder = root / "src" / f"p{i % 40}"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"File{i}.java"
    with path.open("w") as f:
        f.write(f"package app.p{i % 40};\n")
        f.write(f"public class File{i} {{\n")
        f.write("    static int helper(int x) { return x + 1; }\n")
        for c in range(25):
            f.write(f"    public static class C{c} {{\n")
            for m in range(10):
                calls = [
                    "helper(x)",
                    f"C{(c + 1) % 25}.m{(m + 1) % 10}(x + 1)",
                    f"C{(c + 2) % 25}.m{(m + 2) % 10}(x + 2)",
                ]
                if c % 2 == 0:
                    calls.append(f"C{(c + 3) % 25}.m{(m + 3) % 10}(x + 3)")
                f.write(f"        int m{m}(int x) {{ return {' + '.join(calls)}; }}\n")
            f.write("    }\n")
        f.write("}\n")


def graph_hash(db):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    h = hashlib.sha256()
    for name, in c.execute(
        "select name from sqlite_master where type='table' order by name"
    ):
        h.update(name.encode() + b"\0")
        rows = c.execute(f'select * from "{name}"').fetchall()
        rows.sort(key=lambda r: tuple(x.hex() if isinstance(x, bytes) else str(x) for x in r))
        for row in rows:
            h.update(repr(tuple(x.hex() if isinstance(x, bytes) else x for x in row)).encode() + b"\n")
    c.close()
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--max-mb", type=int, default=None, metavar="MB",
        help="exit nonzero when resolve java peak RSS exceeds MB",
    )
    args = parser.parse_args()
    if args.max_mb is not None and args.max_mb < 0:
        sys.exit("--max-mb must be non-negative")

    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        repo, out, home = base / "repo", base / "out", base / "home"
        for i in range(FILES):
            java_file(repo, i)
        subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
        env = os.environ.copy()
        env["GRAFEL_HOME"] = str(home)
        grammars = ROOT / "grammars" / "built"
        if grammars.is_dir():
            env["GRAFEL_GRAMMARS"] = str(grammars)
        p = subprocess.run(
            [str(ROOT / "grafel"), "index", str(repo), str(out), "--times"],
            cwd=ROOT, env=env, capture_output=True, text=True,
        )
        output = p.stdout + p.stderr
        if p.returncode != 0:
            sys.exit(f"grafel index failed with exit {p.returncode}:\n{output[-1000:]}")
        resolve_lines = [l for l in output.splitlines() if l.startswith("time resolve java:")]
        if not resolve_lines:
            sys.exit(f"no `time resolve java` line in --times output:\n{output[-1000:]}")
        rm = re.search(r"time resolve java: ([\d.]+) s,.*peak rss (\d+) MB", resolve_lines[0])
        if not rm:
            sys.exit(f"cannot parse `time resolve java` line: {resolve_lines[0]}")
        resolve_secs = float(rm.group(1))
        resolve_peak = int(rm.group(2))
        m = re.search(rf"(?m)^{re.escape(repo.name)}: (\d+) files?,", output)
        if not m:
            sys.exit(f"no file count in index output:\n{output[-1000:]}")
        indexed = int(m.group(1))
        if indexed != FILES:
            sys.exit(f"indexed {indexed} files, expected {FILES}")
        log_file = out / "index.log"
        if not log_file.exists():
            sys.exit("no index.log")
        log = log_file.read_text()
        if "left out" in output.lower() or "left out" in log.lower():
            sys.exit(f"a file was left out:\n{log[-1000:]}")
        lm = re.search(r"(?m)^java: files (\d+), with errors (\d+),", log)
        if not lm or int(lm.group(1)) != FILES:
            sys.exit(f"index.log does not report {FILES} java files:\n{log[-1000:]}")
        if int(lm.group(2)) != 0:
            sys.exit(f"index.log reports {lm.group(2)} java files with errors:\n{log[-1000:]}")
        facts_file = out / "java" / "syntax.facts"
        graph_db = out / "graph.db"
        if not facts_file.exists() or not graph_db.exists():
            sys.exit("missing syntax.facts or graph.db")
        facts = hashlib.sha256(facts_file.read_bytes()).hexdigest()
        graph = graph_hash(graph_db)
        want_facts, want_graph = EXPECTED
        if (facts, graph) != (want_facts, want_graph):
            sys.exit(
                "output changed from the pre-change program\n"
                f"  facts {facts} (expected {want_facts})\n"
                f"  graph {graph} (expected {want_graph})"
            )
        limit = f", limit {args.max_mb} MB" if args.max_mb is not None else ""
        print(
            f"resolve java peak rss {resolve_peak} MB, time {resolve_secs:.2f} s{limit}, "
            f"{indexed} files indexed, facts {facts[:16]}, graph {graph[:16]}"
        )
        if args.max_mb is not None and resolve_peak > args.max_mb:
            sys.exit(1)


if __name__ == "__main__":
    main()
