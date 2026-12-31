#!/usr/bin/env python3
"""Measure `resolve java` fresh, after a Java comment edit and after a Java class edit.

The run builds a fixed synthetic 2,268-file Java corpus with classes and a
`extends` hierarchy, indexes it from nothing, records `resolve java` time, CPU
and peak RSS, then edits one file with a comment and indexes again, then appends
a class to that file and indexes again. For each phase it prints wall time, CPU
time, peak RSS and the sha256 of syntax.facts and of the canonical graph rows.
Exit nonzero when an output hash differs from EXPECTED, when measured resolve
java CPU is slower than the baseline CPU (with a small noise margin), when
--max-ratio RATIO is given and measured CPU is above baseline * RATIO, or when
peak RSS is above the baseline peak (with a small noise margin)."""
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
CPU_MARGIN = 1.20
MB_MARGIN = 1.10

# per phase: sha256 of syntax.facts, sha256 of canonical graph rows,
# baseline resolve java CPU seconds and baseline peak RSS MB on this corpus.
EXPECTED = {
    "fresh": (
        "dfe79dab814b3b9f0a055331b9f97047faf4ef60612c8f7fb8300b83c3f4a4b2",
        "dac700ed1f51a4d98701b10afd04a002ce928dd6d5a303f1a3d511c7da713310",
        3.53,
        117,
    ),
    "comment": (
        "018357123221cb891de40a52d3b96afef721ab97a85702aedc6ebfae1fd11320",
        "c71922048386e9e465049c42a35473b41ca25656a4ce0e7ec9ce0b9ef69f97b4",
        1.04,
        248,
    ),
    "class": (
        "cd946cd44cbbf67984e3e89ef5284de034a776723ac08af3bba1af110476777a",
        "c4c27d63d242d8d180f15820f36dec47862f0d9a8910cf6b5c6ae39c13eca591",
        3.55,
        118,
    ),
}


def java_file(root, i):
    folder = root / "src" / f"p{i % 40}"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"File{i}.java"
    with path.open("w") as f:
        f.write(f"package app.p{i % 40};\n")
        f.write(f"public class File{i} {{\n")
        f.write("    static int helper(int x) { return x + 1; }\n")
        for c in range(25):
            sup = f" extends C{c - 1}" if c > 0 else ""
            f.write(f"    public static class C{c}{sup} {{\n")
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


def edit_comment(path):
    text = path.read_text()
    marker = "public class File0 {"
    if marker not in text:
        sys.exit(f"comment edit: {marker!r} not found in {path}")
    path.write_text(text.replace(marker, marker + " // comment edit", 1))


def edit_class(path):
    with path.open("a") as f:
        f.write("\nclass Edited {\n    int run(int x) { return File1.helper(x) + x; }\n}\n")


def run_index(repo, out, home, phase):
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
        sys.exit(f"{phase}: grafel index failed with exit {p.returncode}:\n{output[-1000:]}")
    pattern = re.compile(
        r"^time resolve java: ([\d.]+) s, cpu ([\d.]+) s, peak rss (\d+) MB$",
        re.M,
    )
    lines = pattern.findall(output)
    if not lines:
        sys.exit(f"{phase}: no `time resolve java` line in --times output:\n{output[-1000:]}")
    secs, cpu, peak = lines[-1]
    m = re.search(rf"(?m)^{re.escape(repo.name)}: (\d+) files?,", output)
    if not m:
        sys.exit(f"{phase}: no file count in index output:\n{output[-1000:]}")
    indexed = int(m.group(1))
    if indexed != FILES:
        sys.exit(f"{phase}: indexed {indexed} files, expected {FILES}")
    log_file = out / "index.log"
    if not log_file.exists():
        sys.exit(f"{phase}: no index.log")
    log = log_file.read_text()
    if "left out" in output.lower() or "left out" in log.lower():
        sys.exit(f"{phase}: a file was left out:\n{log[-1000:]}")
    lm = re.search(r"(?m)^java: files (\d+), with errors (\d+),", log)
    if not lm or int(lm.group(1)) != FILES:
        sys.exit(f"{phase}: index.log does not report {FILES} java files:\n{log[-1000:]}")
    if int(lm.group(2)) != 0:
        sys.exit(f"{phase}: index.log reports {lm.group(2)} java files with errors:\n{log[-1000:]}")
    facts_file = out / "java" / "syntax.facts"
    graph_db = out / "graph.db"
    if not facts_file.exists() or not graph_db.exists():
        sys.exit(f"{phase}: missing syntax.facts or graph.db")
    hashes = (
        hashlib.sha256(facts_file.read_bytes()).hexdigest(),
        graph_hash(graph_db),
    )
    return (float(secs), float(cpu), int(peak)), hashes


def measure(base):
    repo, out, home = base / "repo", base / "out", base / "home"
    for i in range(FILES):
        java_file(repo, i)
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    path = repo / "src" / "p0" / "File0.java"
    measured = {}
    hashes = {}
    for phase in EXPECTED:
        if phase == "comment":
            edit_comment(path)
        elif phase == "class":
            edit_class(path)
        measured[phase], hashes[phase] = run_index(repo, out, home, phase)
    return measured, hashes


def failures_for(measured, hashes, max_mb=None, max_ratio=None):
    failed = []
    for phase, (want_facts, want_graph, base_cpu, base_mb) in EXPECTED.items():
        fh, gh = hashes[phase]
        if fh != want_facts:
            failed.append(f"{phase}: facts hash differs: got {fh}, expected {want_facts}")
        if gh != want_graph:
            failed.append(f"{phase}: graph hash differs: got {gh}, expected {want_graph}")
        secs, cpu, peak = measured[phase]
        if cpu > base_cpu * CPU_MARGIN:
            failed.append(
                f"{phase}: measured resolve java cpu {cpu:.2f} s is slower than "
                f"baseline cpu {base_cpu:.2f} s (limit {base_cpu * CPU_MARGIN:.3f} s)"
            )
        if max_ratio is not None and cpu > base_cpu * max_ratio:
            failed.append(
                f"{phase}: measured resolve java cpu {cpu:.2f} s is above "
                f"{max_ratio} of baseline cpu {base_cpu:.2f} s "
                f"(limit {base_cpu * max_ratio:.3f} s)"
            )
        if peak > base_mb * MB_MARGIN:
            failed.append(
                f"{phase}: measured resolve java peak rss {peak} MB is above "
                f"baseline peak {base_mb} MB (limit {base_mb * MB_MARGIN:.1f} MB)"
            )
        if max_mb is not None and peak > max_mb:
            failed.append(
                f"{phase}: measured resolve java peak rss {peak} MB is above "
                f"absolute limit {max_mb} MB"
            )
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-mb", type=int, default=None, metavar="MB",
                        help="exit nonzero when any phase peak RSS exceeds MB")
    parser.add_argument("--max-ratio", type=float, default=None, metavar="RATIO",
                        help="exit nonzero when any phase resolve java CPU is above baseline CPU * RATIO")
    args = parser.parse_args()
    if args.max_ratio is not None and args.max_ratio <= 0:
        sys.exit("--max-ratio must be positive")
    with tempfile.TemporaryDirectory() as d:
        measured, hashes = measure(Path(d))
    for phase in EXPECTED:
        secs, cpu, peak = measured[phase]
        fh, gh = hashes[phase]
        print(
            f"{phase}: resolve java time {secs:.2f} s, cpu {cpu:.2f} s, "
            f"peak rss {peak} MB, facts {fh}, graph {gh}",
            flush=True,
        )
    failed = failures_for(measured, hashes, args.max_mb, args.max_ratio)
    if failed:
        sys.exit("\n".join(failed))


if __name__ == "__main__":
    main()
