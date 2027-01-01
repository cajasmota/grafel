#!/usr/bin/env python3
"""tools/measure/values_scale.py DIR N

Write a project of N copies of the files of examples/values-go, -java, -ts and examples/python/small/c.
Each copy is in a folder of its own, with its own package names. In each 20th copy a call
reaches into the copy before it. Used to measure the time and memory of `grafel values`."""
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ["values-go", "values-java", "python/small/c", "values-ts"]
LANG = {"values-go": "go", "values-java": "java", "python/small/c": "python", "values-ts": "ts"}


def copy_example(example, dest):
    src = ROOT / "examples" / example
    dest.mkdir(parents=True, exist_ok=True)
    for path in sorted(src.rglob("*")):
        if not path.is_file() or "expected" in path.parts:
            continue
        rel = path.relative_to(src)
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, out)


def copy_java(i, base):
    src = ROOT / "examples" / "values-java"
    pkg = f"app{i}"
    dest = base / "java" / "src" / pkg
    dest.mkdir(parents=True, exist_ok=True)
    for path in sorted(src.rglob("*")):
        if not path.is_file() or "expected" in path.parts:
            continue
        out = dest / path.name
        text = path.read_text()
        text = text.replace("package app;", f"package {pkg};")
        text = text.replace("import app.Constants;", f"import {pkg}.Constants;")
        out.write_text(text)
    if i > 0 and i % 20 == 0:
        prev = f"app{i - 1}"
        (dest / "PrevCall.java").write_text(
            f"package {pkg};\n"
            f"import {prev}.Service;\n"
            f"public class PrevCall {{\n"
            f"  public String run() {{\n"
            f"    return new Service(\"/prev\").fetchPath(\"/prev\");\n"
            f"  }}\n"
            f"}}\n"
        )


def add_cross(i, base):
    if i <= 0 or i % 20 != 0:
        return
    prev = f"copy{i - 1:05d}"
    py = base / "python" / "src" / "service.py"
    with py.open("a") as f:
        f.write(
            f"\nfrom {prev}.python.src.service import fetch_path as prev_fetch\n"
            f"\n\ndef call_prev():\n"
            f"    return prev_fetch(\"/prev\")\n"
        )
    ts = base / "ts" / "src" / "service.ts"
    with ts.open("a") as f:
        f.write(
            f"\nimport {{ fetchPath as prevFetch }} from '../../{prev}/ts/src/service';\n"
            f"\nexport function callPrev() {{\n"
            f"  return prevFetch('/prev');\n"
            f"}}\n"
        )


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: values_scale.py DIR N")
    dest_root = Path(sys.argv[1])
    n = int(sys.argv[2])
    for i in range(n):
        base = dest_root / f"copy{i:05d}"
        for example in EXAMPLES:
            name = LANG[example]
            if name == "java":
                copy_java(i, base)
            else:
                target = base / name
                copy_example(example, target)
                if name == "go":
                    for go in target.rglob("*.go"):
                        go.write_text(go.read_text().replace("package app", f"package app{i}"))
                    mod = target / "go.mod"
                    if mod.exists():
                        mod.write_text(mod.read_text().replace("module example.com/values", f"module example.com/values{i}"))
        add_cross(i, base)


if __name__ == "__main__":
    main()
