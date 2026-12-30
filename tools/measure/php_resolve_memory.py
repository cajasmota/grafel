#!/usr/bin/env python3
"""Measure `resolve php` and the largest index step on a 2,268-file PHP corpus.

The corpus has 120 large files with 1,500 methods each calling helpers and 2,148
small files. `resolve php` and every step must stay at or below 150 MB, with the
same syntax facts and graph as the pre-change program and no files left out;
the existing PHP examples must stay identical. Exit 0 only when all pass."""
import hashlib
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIMIT_MB = 150
FILES = 2268

# sha256 of syntax.facts and of the canonical graph rows, from HEAD before this change.
EXPECTED = (
    "9029a961048da4da0cef99327e828f6d003810b907c318979fc644ef011e469d",
    "348594a7cbd0682c76bf8ff9f856ec2fe613390eda3384e3486ca338852ad418",
)


def large_file(root, j):
    folder = root / "src" / "big"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"Big{j}.php"
    with path.open("w") as f:
        f.write(f"<?php\nnamespace App\\Big;\nclass Big{j} extends Base{j % 10} {{\n")
        for k in range(1500):
            f.write(
                f"    public function m{k}(): int {{\n"
                f"        return $this->m{(k + 1) % 1500}() + $this->m{(k + 7) % 1500}();\n"
                f"    }}\n"
            )
        f.write("}\n")


def small_file(root, i):
    folder = root / "src" / f"pkg{i % 40}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"File{i}.php").write_text(
        f"""<?php
namespace App\\Pkg{i % 40};
use App\\Base\\Thing;
class File{i} extends Thing implements Runnable {{
    private string $name = "file{i}";
    public function run(): string {{
        $x = new Helper{i % 7}();
        $y = $x->go("arg{i}");
        return $y ?? "none";
    }}
}}
"""
    )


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


def php_examples():
    names = []
    for folder in sorted((ROOT / "examples").iterdir()):
        if (folder / "expected").is_dir() and "php" in folder.name.lower():
            names.append(folder.name)
    for folder in sorted((ROOT / "support").glob("*/example")):
        if (folder / "expected").is_dir() and "php" in folder.parent.name.lower():
            names.append(folder.parent.name)
    if not names:
        return
    p = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "examples.py"), *names],
        cwd=ROOT, capture_output=True, text=True,
    )
    output = p.stdout + p.stderr
    if p.returncode != 0:
        sys.exit(f"existing PHP examples changed:\n{output[-1500:]}")
    print(output.strip().splitlines()[-1])


def main():
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        repo, out, home = base / "repo", base / "out", base / "home"
        for j in range(120):
            large_file(repo, j)
        for i in range(2148):
            small_file(repo, i)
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
        resolve_lines = [l for l in output.splitlines() if l.startswith("time resolve php:")]
        if not resolve_lines:
            sys.exit(f"no `time resolve php` line in --times output:\n{output[-1000:]}")
        resolve_peak = max(int(x) for x in re.findall(r"peak rss (\d+) MB", resolve_lines[0]))
        peaks = [int(x) for l in output.splitlines() if l.startswith("time ")
                 for x in re.findall(r"peak rss (\d+) MB", l)]
        largest_step = max(peaks) if peaks else 0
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
        lm = re.search(r"(?m)^php: files (\d+),", log)
        if not lm or int(lm.group(1)) != FILES:
            sys.exit(f"index.log does not report {FILES} php files:\n{log[-1000:]}")
        facts = hashlib.sha256((out / "php" / "syntax.facts").read_bytes()).hexdigest()
        graph = graph_hash(out / "graph.db")
        want_facts, want_graph = EXPECTED
        if (facts, graph) != (want_facts, want_graph):
            sys.exit(
                "output changed from the pre-change program\n"
                f"  facts {facts} (expected {want_facts})\n"
                f"  graph {graph} (expected {want_graph})"
            )
        print(
            f"resolve php peak rss {resolve_peak} MB, largest step {largest_step} MB "
            f"(limit {LIMIT_MB} MB), {indexed} files indexed, "
            f"facts {facts[:16]}, graph {graph[:16]}"
        )
        php_examples()
        if resolve_peak > LIMIT_MB or largest_step > LIMIT_MB:
            sys.exit(1)


if __name__ == "__main__":
    main()
