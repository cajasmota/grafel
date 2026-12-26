#!/usr/bin/env python3
"""tools/reference/values/run.py INDEX [--lost]   What each function sends or asks for, found through any wrapper: the reference for src/systems/values.

Prints one line for each fact: kind, verb, address, file:line, function, how. The port in Blood has to print the same. It reads INDEX/graph.db and
the Z rows of INDEX/<lang>/syntax.facts, no source file. Removed when the port is complete."""
import os, sys
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W)
import engine, index, tables


def seed_files(ix, E):
    out = []
    for fid, (path, lang, _) in ix.files.items():
        if engine.is_test(path): continue
        mods = [(a if lang == "java" else b) for a, b, c in ix.imports.get(fid, [])]
        if (any(m in tables.HTTP_MODULES for m in mods) or any(x in m for m in mods for x in ("RestTemplate", "WebClient", "@angular/common/http"))
                or (lang == "typescript" and "fetch" in ix.callnames.get(fid, ())) or any(g in m for m in mods for g in E.aws["gates"])): out.append(fid)
    return out


ix = index.Index(sys.argv[1]); E = engine.Engine(ix, W + "/../../../rules/calls/aws.json"); E.run(seed_files(ix, E))
for k, v in sorted(E.facts.items()): print("  ".join([k[3], k[4] or "-", k[5], f"{k[0]}:{k[2]}", k[1] or "-", v["how"]]))
if "--lost" in sys.argv:
    for w, n in E.lost.most_common(): print(f"lost {n}  {w}")
