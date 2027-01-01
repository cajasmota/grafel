#!/usr/bin/env python3
"""Measure each step on Java projects with large XML and SQL data files.

Each case makes 50 Java classes and one large data file:
- xml-id-type: a 12 MB XML data file whose rows have id and type attributes,
  with no beans and no jobs.
- sql-insert-lines: an 8 MB SQL script of 65 INSERT statements, one line of
  about 1 MB, with CREATE TABLE before and after the rows.

Runs `grafel index ROOT OUT --times` for each case and prints the step lines.
Exits nonzero when `resolve java` or `files` is above --max-mb (default 60)
for either case."""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROW_XML = '  <row id="1" type="data"><name>some data value</name><payload>1234567890</payload></row>\n'
ROW_SQL = "(2, 'plain row text'),"


def repeat_to(prefix, row, size, suffix):
    out = [prefix]
    have = len(prefix)
    while have < size:
        out.append(row)
        have += len(row)
    out.append(suffix)
    return "".join(out)


def sql_insert_line(table, size):
    head = f"INSERT INTO {table} (id, note) VALUES "
    tail = "(2, 'plain row text');\n"
    out = [head]
    have = len(head) + len(tail)
    while have + len(ROW_SQL) <= size:
        out.append(ROW_SQL)
        have += len(ROW_SQL)
    out.append(tail)
    return "".join(out)


def make_java(repo):
    for i in range(50):
        folder = repo / "src" / "com" / "example" / f"p{i % 5}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"C{i}.java").write_text(
            f"package com.example.p{i % 5};\n"
            f"public class C{i} {{\n"
            f"    public static class H{i} {{}}\n"
            f"    int m(int x) {{ return x + {i}; }}\n"
            f"}}\n"
        )


def make_xml_case(repo):
    make_java(repo)
    (repo / "data.xml").write_text(
        repeat_to('<?xml version="1.0"?>\n<dataset>\n', ROW_XML, 12 * 1024 * 1024, "</dataset>\n")
    )


def make_sql_case(repo):
    make_java(repo)
    parts = ["CREATE TABLE early_t (id INT);\n"]
    parts.append(sql_insert_line("rows_t", 1024 * 1024))
    other = (8 * 1024 * 1024 - 1024 * 1024 - 80) // 64
    if other < 1024:
        other = 1024
    for _ in range(64):
        parts.append(sql_insert_line("rows_t", other))
    parts.append("CREATE TABLE late_t (id INT);\n")
    (repo / "data.sql").write_text("".join(parts))


CASES = [
    ("xml-id-type", make_xml_case),
    ("sql-insert-lines", make_sql_case),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-mb", type=int, default=60, metavar="MB")
    args = parser.parse_args()
    failed = False
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        for name, make in CASES:
            repo, out, home = base / name / "repo", base / name / "out", base / name / "home"
            repo.mkdir(parents=True)
            make(repo)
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
            text = p.stdout + p.stderr
            if p.returncode != 0:
                sys.exit(text)
            print(f"case {name}")
            peaks = {}
            for line in text.splitlines():
                if not line.startswith("time "):
                    continue
                print(line)
                m = re.match(r"time (.+?): .*peak rss (\d+) MB", line)
                if m:
                    peaks[m.group(1)] = int(m.group(2))
            for step in ("resolve java", "files"):
                if step not in peaks:
                    sys.exit(f"{name}: no time line for {step}")
                if peaks[step] > args.max_mb:
                    print(f"{name}: {step} peak {peaks[step]} MB is above {args.max_mb} MB")
                    failed = True
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
