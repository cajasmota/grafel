#!/usr/bin/env python3
"""tools/reference/values/model_dump.py INDEX   The reference for `grafel values-model INDEX`: each file's tree as
scopes (functions, classes and names), from graph.db and the file's Z row in syntax.facts."""
import os, sys
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W)
import index, model


def text(x):
    return x if x is not None and x != "" else "-"


def dump(ix, fid):
    m = model.FileModel(ix, fid)
    out = []
    out.append(f"file {m.path}\n")
    for i, f in enumerate(m.fns):
        cls = f.cls.name if f.cls else "-"
        parent = f.parent.key[1] if f.parent else "-"
        node = f.gid if f.gid is not None else "-"
        out.append(f"fn {i} {f.name} line {f.line} class {cls} parent {parent} node {node}\n")
        for j, (name, dflt, ty, _annots) in enumerate(f.params):
            out.append(f"  param {j} {name} type {text(ty)} default {'yes' if dflt is not None else 'no'}\n")
        for name in sorted(f.locals):
            out.append(f"  local {name} count {len(f.locals[name])}\n")
        out.append(f"  calls {len(f.calls)} returns {len(f.returns)}\n")
    for name in sorted(m.classes):
        c = m.classes[name]
        out.append(f"class {name}\n")
        for fn in sorted(c.fields):
            out.append(f"  field {fn} count {len(c.fields[fn])} type {text(c.types.get(fn))}\n")
        for mn in sorted(c.methods):
            out.append(f"  method {mn} fn {c.methods[mn].key[1]}\n")
        out.append(f"  ctor {c.ctor.key[1] if c.ctor else '-'}\n")
    return "".join(out)


def main(a):
    if len(a) != 2:
        sys.stderr.write("usage: model_dump.py INDEX\n")
        return 2
    ix = index.Index(a[1])
    files = sorted(ix.files.items(), key=lambda kv: (kv[1][0], kv[0]))
    out = []
    for fid, _ in files:
        out.append(dump(ix, fid))
    sys.stdout.write("".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
