#!/usr/bin/env python3
"""tools/reference/values/files_dump.py INDEX   Files, imports and callers, as `grafel values-files` prints them.

Reads INDEX/graph.db and the I/E rows of INDEX/<lang>/syntax.facts; never decodes a tree."""
import os, sys
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W)
import index


def main():
    ix = index.Index(sys.argv[1])
    out = []
    for fid, (path, lang, _) in sorted(ix.files.items(), key=lambda kv: (kv[1][1], kv[1][0])):
        out.append(f"file {lang} {path}")
        for a, b, c in ix.imports.get(fid, []):
            t = ix.resolve(fid, b)
            dest = ix.files[t][0] if t is not None else "-"
            out.append(f"  import {a} {b} {c} -> {dest}")
        out.append(f"  importers {len(ix.importers(fid))}")
        for gid, name, line, _length in ix.funcs(fid):
            out.append(f"  fn {name} line {line} callers {len(ix.callers(gid))}")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
