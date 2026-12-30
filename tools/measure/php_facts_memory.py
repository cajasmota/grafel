#!/usr/bin/env python3
"""Measure `facts php` peak RSS on a 2,268-file corpus and a single ~3.6 MB file.

The corpora must stay at or below 150 MB, produce the same syntax facts and
graph as the pre-change program, and leave no file out. Exit 0 only when both
cases pass."""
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

# sha256 of syntax.facts and of the canonical graph rows, from the program
# before this change on the fixtures below.
EXPECTED = {
    "corpus": (
        "d723819acf35fde03d08b98a347318fd760b728d863e4bc23d5ee30613c567d3",
        "5a92dfdf79b4d2a0ce2ef43ec0b36fba33b6a41fe7f8b987d6b13078274d5034",
    ),
    "single": (
        "164393a2f882c0f93e7a4836fa4c8d4109e30a908de3cc14973469553159fe37",
        "903ecaa264aafb89b19e214448f589027926b26c3b6161513e449639037c6095",
    ),
}


def small_file(root, i):
    folder = root / "src" / f"pkg{i % 40}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"File{i}.php").write_text(
        f"""<?php
namespace App\\Pkg{i % 40};
use App\\Base\\Thing;
/** @role service */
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


def big_file(root, j):
    folder = root / "src" / "big"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"Big{j}.php"
    with path.open("w") as f:
        f.write(f"<?php\nnamespace App\\Big;\nclass Big{j} {{\n")
        f.write("    public $data = [\n")
        n = 0
        while f.tell() < 760 * 1024:
            f.write(f'        "key{n}" => "value_{n}_abcdefghijklmnopqrstuvwxyz0123456789",\n')
            n += 1
        f.write("    ];\n")
        k = 0
        while f.tell() < 1100 * 1024:
            f.write(f"    public function m{k}(): array {{\n")
            f.write(f'        $s{k} = "some long string value number {k} abcdefghijklmnopqrstuvwxyz";\n')
            f.write(f'        return ["a{k}" => $s{k}, "b{k}" => new Helper{k % 7}()];\n')
            f.write("    }\n")
            k += 1
        f.write("}\n")


def single_file(root):
    folder = root / "src" / "big"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "Big0.php"
    with path.open("w") as f:
        f.write("<?php\nnamespace App\\Big;\nclass Big0 {\n")
        f.write("    public $data = [\n")
        n = 0
        while f.tell() < 2487 * 1024:
            f.write(f'        "key{n}" => "value_{n}_abcdefghijklmnopqrstuvwxyz0123456789",\n')
            n += 1
        f.write("    ];\n")
        k = 0
        while f.tell() < 3600 * 1024:
            f.write(f"    public function m{k}(): array {{\n")
            f.write(f'        $s{k} = "some long string value number {k} abcdefghijklmnopqrstuvwxyz";\n')
            f.write(f'        return ["a{k}" => $s{k}, "b{k}" => new Helper{k % 7}()];\n')
            f.write("    }\n")
            k += 1
        f.write("}\n")


def make_repo(repo, kind):
    if kind == "corpus":
        for i in range(2264):
            small_file(repo, i)
        for j in range(4):
            big_file(repo, j)
    else:
        single_file(repo)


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


def check_case(base, kind, expected_count):
    repo = base / "repo"
    out = base / "out"
    home = base / "home"
    repo.mkdir(parents=True)
    make_repo(repo, kind)
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    env = os.environ.copy()
    env["GRAFEL_HOME"] = str(home)
    grammars = ROOT / "grammars" / "built"
    if grammars.is_dir():
        env["GRAFEL_GRAMMARS"] = str(grammars)
    p = subprocess.run(
        [str(ROOT / "grafel"), "index", str(repo), str(out), "--times"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    output = p.stdout + p.stderr
    if p.returncode != 0:
        sys.exit(f"{kind}: grafel index failed with exit {p.returncode}:\n{output[-1000:]}")
    lines = [l for l in output.splitlines() if l.startswith("time facts php:")]
    if not lines:
        sys.exit(f"{kind}: no `time facts php` line in --times output:\n{output[-1000:]}")
    peak = max(int(x) for l in lines for x in re.findall(r"peak rss (\d+) MB", l))
    m = re.search(rf"(?m)^{re.escape(repo.name)}: (\d+) files?,", output)
    if not m:
        sys.exit(f"{kind}: no file count in index output:\n{output[-1000:]}")
    indexed = int(m.group(1))
    if indexed != expected_count:
        sys.exit(f"{kind}: indexed {indexed} files, expected {expected_count}")
    log_file = out / "index.log"
    if not log_file.exists():
        sys.exit(f"{kind}: no index.log")
    log = log_file.read_text()
    if "left out" in output.lower() or "left out" in log.lower():
        sys.exit(f"{kind}: a file was left out:\n{log[-1000:]}")
    lm = re.search(r"(?m)^php: files (\d+),", log)
    if not lm or int(lm.group(1)) != expected_count:
        sys.exit(f"{kind}: index.log does not report {expected_count} php files:\n{log[-1000:]}")
    facts = hashlib.sha256((out / "php" / "syntax.facts").read_bytes()).hexdigest()
    graph = graph_hash(out / "graph.db")
    want_facts, want_graph = EXPECTED[kind]
    if (facts, graph) != (want_facts, want_graph):
        sys.exit(
            f"{kind}: output changed from the pre-change program\n"
            f"  facts {facts} (expected {want_facts})\n"
            f"  graph {graph} (expected {want_graph})"
        )
    print(f"{kind}: facts php peak rss {peak} MB (limit {LIMIT_MB} MB), "
          f"{indexed} files indexed, facts {facts[:16]}, graph {graph[:16]}")
    return peak


def main():
    peaks = {}
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        peaks["corpus"] = check_case(base / "corpus", "corpus", 2268)
        peaks["single"] = check_case(base / "single", "single", 1)
    if any(v > LIMIT_MB for v in peaks.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
