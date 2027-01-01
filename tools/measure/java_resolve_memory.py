#!/usr/bin/env python3
"""Measure `resolve java` on deterministic 2,268-file Java corpora.

Each case has 25 classes and 10 helper-calling methods per file: leaves, a
class hierarchy through `extends`, an interface hierarchy through `implements`,
and classes and methods annotated with `@Ann`. For every case the run reports
peak RSS, wall and CPU time of `resolve java`, and checks syntax facts, graph
and file count against the pre-change program. By default it reports all cases
and exits 0; with --max-mb MB it exits nonzero when any peak RSS is above MB
or when resolve CPU time is slower than before the change."""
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

# per case: sha256 of syntax.facts, sha256 of canonical graph rows, and CPU
# seconds of resolve java from origin/rewrite before this change.
EXPECTED = {
    "leaf": (
        "8f25a4542a904033390cb881710b253db7819d244cf86f745c67855ea14bf050",
        "6d0e26036c59f69273d8ae2ae46c2b3b6c0083134d054e50046979f4244cd74f",
        4.08,
    ),
    "extends": (
        "dfe79dab814b3b9f0a055331b9f97047faf4ef60612c8f7fb8300b83c3f4a4b2",
        "dac700ed1f51a4d98701b10afd04a002ce928dd6d5a303f1a3d511c7da713310",
        7.69,
    ),
    "implements": (
        "0a35c6255653283c523e02d48b89d9762d1cdcd5599a785da419e682cb007186",
        "756531062965a183cbdc2c60061a557736625758dbf33ec988ad369483a4d5d3",
        4.35,
    ),
    "annotations": (
        "fed72c9e06cd87753437ebcdec4ce8fc1d90e78ab533fe3025d8d6fc7feb88fb",
        "ea036b00b1340725648252dbcb29845192ab972388adb4518663578ce2cd90e0",
        5.08,
    ),
}


def java_file(root, i, case):
    folder = root / "src" / f"p{i % 40}"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"File{i}.java"
    with path.open("w") as f:
        f.write(f"package app.p{i % 40};\n")
        if case == "annotations":
            f.write("@interface Ann {}\n")
        pre_cls = "@Ann " if case == "annotations" else ""
        f.write(f"{pre_cls}public class File{i} {{\n")
        helper = "    @Ann static int helper(int x) { return x + 1; }\n" if case == "annotations" else "    static int helper(int x) { return x + 1; }\n"
        f.write(helper)
        for c in range(25):
            sup = ""
            if case == "extends" and c > 0:
                sup = f" extends C{c - 1}"
            elif case == "implements":
                sup = " implements I"
            pre = "@Ann " if case == "annotations" else ""
            f.write(f"    {pre}public static class C{c}{sup} {{\n")
            for m in range(10):
                calls = [
                    "helper(x)",
                    f"C{(c + 1) % 25}.m{(m + 1) % 10}(x + 1)",
                    f"C{(c + 2) % 25}.m{(m + 2) % 10}(x + 2)",
                ]
                if c % 2 == 0:
                    calls.append(f"C{(c + 3) % 25}.m{(m + 3) % 10}(x + 3)")
                pre_m = "        @Ann " if case == "annotations" else "        "
                f.write(f"{pre_m}int m{m}(int x) {{ return {' + '.join(calls)}; }}\n")
            f.write("    }\n")
        if case == "implements":
            f.write("    interface I {}\n")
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


def run_case(case, base, max_mb):
    repo, out, home = base / case / "repo", base / case / "out", base / case / "home"
    for i in range(FILES):
        java_file(repo, i, case)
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
        sys.exit(f"{case}: grafel index failed with exit {p.returncode}:\n{output[-1000:]}")
    resolve_lines = [l for l in output.splitlines() if l.startswith("time resolve java:")]
    if not resolve_lines:
        sys.exit(f"{case}: no `time resolve java` line in --times output:\n{output[-1000:]}")
    rm = re.search(r"time resolve java: ([\d.]+) s, cpu ([\d.]+) s,.*peak rss (\d+) MB", resolve_lines[0])
    if not rm:
        sys.exit(f"{case}: cannot parse `time resolve java` line: {resolve_lines[0]}")
    resolve_secs = float(rm.group(1))
    resolve_cpu = float(rm.group(2))
    resolve_peak = int(rm.group(3))
    m = re.search(rf"(?m)^{re.escape(repo.name)}: (\d+) files?,", output)
    if not m:
        sys.exit(f"{case}: no file count in index output:\n{output[-1000:]}")
    indexed = int(m.group(1))
    if indexed != FILES:
        sys.exit(f"{case}: indexed {indexed} files, expected {FILES}")
    log_file = out / "index.log"
    if not log_file.exists():
        sys.exit(f"{case}: no index.log")
    log = log_file.read_text()
    if "left out" in output.lower() or "left out" in log.lower():
        sys.exit(f"{case}: a file was left out:\n{log[-1000:]}")
    lm = re.search(r"(?m)^java: files (\d+), with errors (\d+),", log)
    if not lm or int(lm.group(1)) != FILES:
        sys.exit(f"{case}: index.log does not report {FILES} java files:\n{log[-1000:]}")
    if int(lm.group(2)) != 0:
        sys.exit(f"{case}: index.log reports {lm.group(2)} java files with errors:\n{log[-1000:]}")
    facts_file = out / "java" / "syntax.facts"
    graph_db = out / "graph.db"
    if not facts_file.exists() or not graph_db.exists():
        sys.exit(f"{case}: missing syntax.facts or graph.db")
    facts = hashlib.sha256(facts_file.read_bytes()).hexdigest()
    graph = graph_hash(graph_db)
    want_facts, want_graph, base_cpu = EXPECTED[case]
    if (facts, graph) != (want_facts, want_graph):
        sys.exit(
            f"{case}: output changed from the pre-change program\n"
            f"  facts {facts} (expected {want_facts})\n"
            f"  graph {graph} (expected {want_graph})"
        )
    if resolve_cpu > base_cpu:
        sys.exit(
            f"{case}: resolve java is slower than before: cpu {resolve_cpu:.2f} s "
            f"(before {base_cpu:.2f} s)"
        )
    limit = f", limit {max_mb} MB" if max_mb is not None else ""
    print(
        f"{case}: resolve java peak rss {resolve_peak} MB, time {resolve_secs:.2f} s, "
        f"cpu {resolve_cpu:.2f} s{limit}, {indexed} files indexed, "
        f"facts {facts[:16]}, graph {graph[:16]}"
    )
    if max_mb is not None and resolve_peak > max_mb:
        return False
    return True


def run_repo(repo_arg, max_mb):
    repo = Path(repo_arg).resolve()
    if not repo.is_dir():
        sys.exit(f"{repo}: not a folder")
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        out, home = base / "out", base / "home"
        out.mkdir()
        home.mkdir()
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
            sys.exit(f"{repo}: grafel index failed with exit {p.returncode}:\n{output[-1000:]}")
        resolve_lines = [l for l in output.splitlines() if l.startswith("time resolve java:")]
        if not resolve_lines:
            sys.exit(f"{repo}: no `time resolve java` line in --times output:\n{output[-1000:]}")
        rm = re.search(r"time resolve java: ([\d.]+) s, cpu ([\d.]+) s,.*peak rss (\d+) MB", resolve_lines[0])
        if not rm:
            sys.exit(f"{repo}: cannot parse `time resolve java` line: {resolve_lines[0]}")
        resolve_secs = float(rm.group(1))
        resolve_cpu = float(rm.group(2))
        resolve_peak = int(rm.group(3))
        limit = f", limit {max_mb} MB" if max_mb is not None else ""
        print(
            f"{repo.name}: resolve java peak rss {resolve_peak} MB, time {resolve_secs:.2f} s, "
            f"cpu {resolve_cpu:.2f} s{limit}"
        )
        return max_mb is None or resolve_peak <= max_mb


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", default=None, metavar="PATH",
        help="index this repository and report the peak of resolve java",
    )
    parser.add_argument(
        "--max-mb", type=int, default=None, metavar="MB",
        help="exit nonzero when resolve java peak RSS exceeds MB",
    )
    args = parser.parse_args()
    if args.max_mb is not None and args.max_mb < 0:
        sys.exit("--max-mb must be non-negative")

    if args.repo is not None:
        sys.exit(0 if run_repo(args.repo, args.max_mb) else 1)

    ok = True
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        for case in EXPECTED:
            if not run_case(case, base, args.max_mb):
                ok = False
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
