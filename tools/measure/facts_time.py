#!/usr/bin/env python3
"""Measure fresh and edited facts extraction for TypeScript and Java on fixed synthetic corpora.

A run builds a deterministic repository, indexes it from nothing and measures
`time facts <language>`, then appends one declaration to a source file, indexes
again, and measures the edited facts step. It reports wall time, CPU time, peak
RSS and the sha256 of syntax.facts and of the canonical graph rows for both
runs. Exit nonzero when an output hash differs from EXPECTED, or when
--max-ratio RATIO is given and the median CPU of five runs is above the same
machine's HEAD program times RATIO with a margin for noise."""
import argparse
import hashlib
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = 600
BIG_ITEMS = 16000
RUNS = 5
MARGIN = 1.04
SOURCE_PATHS = (
    "src", "package.blood", "package.lock", "libs", "vendor", "rules",
    "support", "grammars", "tools/build.sh", "tools/build-grammars.sh", "tools/env.sh",
)
BUILT_DIRS = (
    "grammars/built",
    "vendor/built",
    "libs/bloody-sqlite/vendor/built",
    "libs/bloody-treesitter/tests/built",
)

# per language: (fresh facts sha, fresh graph sha), (edited facts sha, edited graph sha).
EXPECTED = {
    "typescript": (
        ("00ea726e96feb753342d22a9f388375cefdeca26489364c9f7ef4cc5596a402d",
         "dc3611c4e3fc43431a7c035ef960db14754b21128ac0332f1067cb7a20398884"),
        ("f3671a86805d12c8e0b079e3a7f78ca05f98315e2b46d45f452a4ebc1cece553",
         "c226d6c27495d9eedaf8dca6bf33f223a83f14744f774163393c2954789ef99f"),
    ),
    "java": (
        ("c25fe9470c3d8f86d74e46e8974c666afbf5a27a9cc45c7ada710284768c6431",
         "a5234f5a3dc99eeefde3825b9e63b823048d1efe36b70d53c1dedef5fc114cdc"),
        ("578fff7e1ad055c32c6c5d2b8383672fd5b3c913056b5ff4a68f5d10d85e6ea1",
         "46e836a8bd60ebbb3f2d62c329d7f0586e5a4637804c62b3e80b8c9f99e48e89"),
    ),
}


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


def typescript_file(root, i):
    folder = root / "src" / f"p{i % 30}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"File{i}.ts").write_text(
        f"""import {{ Base{i % 10} }} from "../base/Base{i % 10}";
export interface Shape{i} {{
  id: number;
  name: string;
  tags: string[];
}}
export type Handler{i} = (value: Shape{i}) => Promise<string>;
export enum Kind{i} {{ A, B, C }}
export class Service{i} extends Base{i % 10} implements Shape{i} {{
  id = {i};
  name = "service{i}";
  tags = ["a", "b", "c"];
  private readonly cache = new Map<string, number>();
  constructor(private readonly helper: Helper{i % 7}) {{
    super();
  }}
  async run(input: Shape{i}): Promise<string> {{
    const total = input.tags.map((t) => t.length).reduce((a, b) => a + b, 0);
    this.cache.set(input.name, total);
    return this.helper.format(`${{input.name}}:${{total}}`);
  }}
  compute(x: number, y: number): number {{
    const value = this.helper.scale(x) + y;
    return value > 10 ? value - 1 : value + 1;
  }}
}}
export class Helper{i % 7} {{
  format(value: string): string {{ return value.trim(); }}
  scale(x: number): number {{ return x * 2; }}
}}
export function make{i}(value: number): Service{i} {{
  return new Service{i}(new Helper{i % 7}());
}}
export const arrow{i} = (s: string): string => s.trim().toLowerCase();
"""
    )


def typescript_base(root, i):
    folder = root / "src" / "base"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"Base{i}.ts").write_text(
        f"""export class Base{i} {{
  readonly version = {i};
  describe(): string {{ return "base{i}"; }}
}}
"""
    )


def java_base(root, i):
    folder = root / "src" / "app" / "base"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"Base{i}.java").write_text(
        f"""package app.base;
public class Base{i} {{
    protected int version() {{ return {i}; }}
}}
"""
    )


def java_file(root, i):
    folder = root / "src" / "app" / f"p{i % 30}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"File{i}.java").write_text(
        f"""package app.p{i % 30};
import app.base.Base{i % 10};
import java.util.List;
public class File{i} extends Base{i % 10} implements Runnable {{
    private final String name = "file{i}";
    private final List<String> items = List.of("a", "b", "c");
    static int helper(int x) {{ return x + 1; }}
    @Override
    public void run() {{
        int total = 0;
        for (String item : items) {{ total += item.length(); }}
        System.out.println(name + total);
    }}
    public int compute(int x) {{
        int value = helper(x) + File{(i + 1) % FILES}.helper(x + 1);
        return value > 10 ? value - 1 : value + 1;
    }}
    public static class Inner{i % 5} {{
        int call(int x) {{ return helper(x) + File{i}.helper(x); }}
    }}
    interface Handler{i} {{
        int handle(int value);
    }}
    enum Kind{i} {{ A, B, C }}
}}
"""
    )


def typescript_big(root):
    folder = root / "src" / "big"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "Big.ts").open("w") as f:
        f.write("export function helper(x: number): number { return x + 1; }\n")
        for i in range(BIG_ITEMS):
            f.write(
                f"export function big{i}(x: number): number "
                f"{{ return helper(x + {i % 97}) + x; }}\n"
            )


def java_big(root):
    folder = root / "src" / "app" / "big"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "Big.java").open("w") as f:
        f.write("public class Big {\n    static int helper(int x) { return x + 1; }\n")
        for i in range(BIG_ITEMS):
            f.write(
                f"    int big{i}(int x) {{ return helper(x + {i % 97}) + x; }}\n"
            )
        f.write("}\n")


def make_repo(repo, lang):
    repo.mkdir(parents=True)
    if lang == "typescript":
        for i in range(10):
            typescript_base(repo, i)
        for i in range(FILES):
            typescript_file(repo, i)
        typescript_big(repo)
    else:
        for i in range(10):
            java_base(repo, i)
        for i in range(FILES):
            java_file(repo, i)
        java_big(repo)
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)


def big_file(repo, lang):
    if lang == "typescript":
        return repo / "src" / "big" / "Big.ts"
    return repo / "src" / "app" / "big" / "Big.java"


def edit_repo(repo, lang):
    if lang == "typescript":
        with big_file(repo, lang).open("a") as f:
            f.write("export function edited(x: number): number { return helper(x) + big0(x); }\n")
    else:
        with big_file(repo, lang).open("a") as f:
            f.write("class Edited {\n    int run(int x) { return Big.helper(x) + x; }\n}\n")


def build_baseline(work):
    base = work / ROOT.name
    base.mkdir(parents=True)
    tar = subprocess.Popen(["git", "-C", str(ROOT), "archive", "HEAD"], stdout=subprocess.PIPE)
    unpack = subprocess.run(["tar", "-x", "-C", str(base)], stdin=tar.stdout)
    tar.stdout.close()
    git_rc = tar.wait()
    if unpack.returncode != 0 or git_rc != 0:
        sys.exit(f"baseline: git archive HEAD failed (git {git_rc}, tar {unpack.returncode})")
    for lang in ("csharp", "php"):
        src = ROOT / "vendor" / lang / "src" / "parser.c"
        if src.exists():
            dst = base / "vendor" / lang / "src" / "parser.c"
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    touched = []
    for rel in BUILT_DIRS:
        src = ROOT / rel
        if src.is_dir():
            dst = base / rel
            shutil.copytree(src, dst, dirs_exist_ok=True)
            touched.append(dst)
    for folder in touched:
        for path in folder.rglob("*"):
            if path.is_file():
                os.utime(path, None)
    p = subprocess.run([str(base / "tools" / "build.sh")], cwd=base, capture_output=True, text=True)
    output = p.stdout + p.stderr
    if p.returncode != 0:
        sys.exit(f"baseline: tools/build.sh failed with exit {p.returncode}:\n{output[-1000:]}")
    if not (base / "grafel").is_file():
        sys.exit("baseline: tools/build.sh made no grafel")
    return base


def program_changed():
    p = subprocess.run(
        ["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=all", "--", *SOURCE_PATHS],
        capture_output=True, text=True,
    )
    if p.returncode != 0:
        sys.exit(f"git status failed with exit {p.returncode}:\n{(p.stdout + p.stderr)[-1000:]}")
    return bool(p.stdout.strip())


def run_index(tree, repo, out, home, lang, phase):
    binary = tree / "grafel"
    if not binary.is_file():
        sys.exit(f"{lang} {phase}: no program at {binary}; run tools/build.sh first")
    env = os.environ.copy()
    env["GRAFEL_HOME"] = str(home)
    grammars = tree / "grammars" / "built"
    if grammars.is_dir():
        env["GRAFEL_GRAMMARS"] = str(grammars)
    p = subprocess.run(
        [str(binary), "index", str(repo), str(out), "--times"],
        cwd=tree, env=env, capture_output=True, text=True,
    )
    output = p.stdout + p.stderr
    if p.returncode != 0:
        sys.exit(f"{lang} {phase}: grafel index failed with exit {p.returncode}:\n{output[-1000:]}")
    pattern = re.compile(
        rf"^time facts {re.escape(lang)}: ([\d.]+) s, cpu ([\d.]+) s, peak rss (\d+) MB$",
        re.M,
    )
    lines = pattern.findall(output)
    if not lines:
        sys.exit(f"{lang} {phase}: no `time facts {lang}` line in --times output:\n{output[-1000:]}")
    secs, cpu, peak = lines[-1]
    log = out / "index.log"
    if not log.exists():
        sys.exit(f"{lang} {phase}: no index.log")
    text = log.read_text()
    if "left out" in output.lower() or "left out" in text.lower():
        sys.exit(f"{lang} {phase}: a file was left out:\n{text[-1000:]}")
    return float(secs), float(cpu), int(peak)


def output_hashes(out, lang):
    facts_file = out / lang / "syntax.facts"
    graph_db = out / "graph.db"
    if not facts_file.exists() or not graph_db.exists():
        sys.exit(f"{lang}: missing syntax.facts or graph.db")
    return (
        hashlib.sha256(facts_file.read_bytes()).hexdigest(),
        graph_hash(graph_db),
    )


def report(lang, phase, measured, hashes):
    secs, cpu, peak = measured
    fh, gh = hashes
    print(
        f"{lang} {phase}: facts time {secs:.2f} s, cpu {cpu:.2f} s, "
        f"peak rss {peak} MB, facts {fh}, graph {gh}",
        flush=True,
    )


def hash_failures(lang, hashes):
    failed = []
    for phase, want in zip(("fresh", "edited"), EXPECTED[lang]):
        want_facts, want_graph = want
        fh, gh = hashes[phase]
        if fh != want_facts:
            failed.append(
                f"{lang} {phase}: facts hash differs: got {fh}, expected {want_facts}"
            )
        if gh != want_graph:
            failed.append(
                f"{lang} {phase}: graph hash differs: got {gh}, expected {want_graph}"
            )
    return failed


def median_run(runs):
    ordered = sorted(runs, key=lambda r: (r[1], r[0]))
    return ordered[len(ordered) // 2]


def ratio_failure(lang, phase, before_cpu, after_cpu, max_ratio):
    if before_cpu <= 0:
        return f"{lang} {phase}: before facts cpu is {before_cpu:.2f} s, cannot compare with ratio {max_ratio}"
    limit = before_cpu * max_ratio * MARGIN
    if after_cpu <= limit:
        return None
    ratio = after_cpu / before_cpu
    return (
        f"{lang} {phase}: after facts cpu {after_cpu:.2f} s is above limit {limit:.3f} s "
        f"(before {before_cpu:.2f} s, ratio {ratio:.3f}, target {max_ratio} with {MARGIN} margin)"
    )


def measure_current(lang, base):
    repo = base / "repo"
    out = base / "out"
    home = base / "home"
    make_repo(repo, lang)
    hashes = {}
    measured = {}
    for phase in ("fresh", "edited"):
        if phase == "edited":
            edit_repo(repo, lang)
        measured[phase] = run_index(ROOT, repo, out, home, lang, phase)
        hashes[phase] = output_hashes(out, lang)
        report(lang, phase, measured[phase], hashes[phase])
    return hashes, measured


def run_compared(lang, base, max_ratio):
    repo = base / "repo"
    make_repo(repo, lang)
    baseline = build_baseline(base / "baseline")
    path = big_file(repo, lang)
    original = path.read_bytes()
    trees = {
        "before": (baseline, base / "before" / "out", base / "before" / "home"),
        "after": (ROOT, base / "after" / "out", base / "after" / "home"),
    }
    runs = {who: {"fresh": [], "edited": []} for who in trees}
    hashes = {}
    for turn in range(RUNS):
        path.write_bytes(original)
        order = ("before", "after") if turn % 2 == 0 else ("after", "before")
        for who in order:
            tree, out, home = trees[who]
            if out.exists():
                shutil.rmtree(out)
            runs[who]["fresh"].append(run_index(tree, repo, out, home, lang, "fresh"))
            if who == "after" and turn == 0:
                hashes["fresh"] = output_hashes(out, lang)
        edit_repo(repo, lang)
        for who in order:
            tree, out, home = trees[who]
            runs[who]["edited"].append(run_index(tree, repo, out, home, lang, "edited"))
            if who == "after" and turn == 0:
                hashes["edited"] = output_hashes(out, lang)
    path.write_bytes(original)
    failed = hash_failures(lang, hashes)
    for phase in ("fresh", "edited"):
        after = median_run(runs["after"][phase])
        before = median_run(runs["before"][phase])
        report(lang, phase, after, hashes[phase])
        failure = ratio_failure(lang, phase, before[1], after[1], max_ratio)
        if failure:
            failed.append(failure)
        else:
            print(
                f"{lang} {phase}: before cpu {before[1]:.2f} s, after cpu {after[1]:.2f} s, "
                f"ratio {after[1] / before[1]:.3f}, target {max_ratio}",
                flush=True,
            )
    if failed:
        sys.exit("\n".join(failed))


def run_language(lang, base, max_ratio):
    if max_ratio is not None and program_changed():
        run_compared(lang, base, max_ratio)
        return
    hashes, measured = measure_current(lang, base)
    failed = hash_failures(lang, hashes)
    if failed:
        sys.exit("\n".join(failed))
    if max_ratio is not None:
        for phase in ("fresh", "edited"):
            cpu = measured[phase][1]
            failure = ratio_failure(lang, phase, cpu, cpu, max_ratio)
            if failure:
                failed.append(failure)
            else:
                print(
                    f"{lang} {phase}: before and after are HEAD (ratio 1.000), target {max_ratio}",
                    flush=True,
                )
        if failed:
            sys.exit("\n".join(failed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--language", required=True, choices=sorted(EXPECTED),
        help="language of the synthetic corpus",
    )
    parser.add_argument(
        "--max-ratio", type=float, default=None, metavar="RATIO",
        help="exit nonzero when fresh or edited facts CPU is above HEAD on this machine * RATIO",
    )
    args = parser.parse_args()
    if args.max_ratio is not None and args.max_ratio <= 0:
        sys.exit("--max-ratio must be positive")
    with tempfile.TemporaryDirectory() as d:
        run_language(args.language, Path(d), args.max_ratio)


if __name__ == "__main__":
    main()
