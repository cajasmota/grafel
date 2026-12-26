#!/usr/bin/env python3
"""tools/reference/values/eval_dump.py INDEX [LANG...]   The value of every argument of every call, as
`grafel values-eval` prints it. For each file, each function, each call: PATH:LINE NAME and one line per argument."""
import os, sys
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W)
import index, engine


def quote(s):
    out = '"'
    for ch in s:
        if ch == '"': out += '\\"'
        elif ch == '\\': out += '\\\\'
        elif ch == '\n': out += '\\n'
        elif ch == '\r': out += '\\r'
        elif ch == '\t': out += '\\t'
        else: out += ch
    return out + '"'


def show(v, E):
    t = v[0]
    if t == 's': return quote(v[1])
    if t == 'u': return '?' + v[1]
    if t == 'undef': return 'undef'
    if t == 'fn':
        fid, idx = v[1]
        return f"{E.ix.files[fid][0]}#{idx}"
    if t == 'p':
        fid, idx = v[1]
        s = f"param({E.ix.files[fid][0]}#{idx}@{v[2]}"
        for q in v[3]: s += "." + q
        return s + ")"
    if t == 'this':
        fid, name = v[1]
        s = f"this({E.ix.files[fid][0]}#{name}"
        for q in v[2]: s += "." + q
        return s + ")"
    if t == 'bound':
        fid, idx = v[1]
        return f"bound({E.ix.files[fid][0]}#{idx},{show(v[2], E)})"
    if t == 'meth':
        return f"meth({show(v[1], E)},{v[2]})"
    if t == 'cls':
        fid, name = v[1]
        return f"cls({E.ix.files[fid][0]}#{name})"
    if t == 'mod': return f"mod({E.ix.files[v[1]][0]})"
    if t == 'ext': return f"ext({v[1]})"
    if t == 'lib':
        s = f"lib({v[1]}"
        for q in v[2]: s += "/" + q
        return s + ")"
    if t == 'set': return f"set({v[1]})"
    if t == 'self':
        fid, name = v[1]
        return f"self({E.ix.files[fid][0]}#{name})"
    if t == 'o':
        parts = []
        for e in v[1]:
            if e[0] == 'k': parts.append(f"{quote(e[1])}:{show(e[2], E)}")
            else: parts.append("..." + show(e[1], E))
        return "{" + ",".join(parts) + "}"
    if t == 'inst':
        tag = v[1]
        st = show(tag, E) if tag[0] == 'cls' else f"ext({tag[0]})"
        return f"inst({st},{show(v[2], E)})"
    if t == 'alt': return "alt(" + " | ".join(show(x, E) for x in v[1]) + ")"
    if t == 'cat': return "cat(" + " + ".join(show(x, E) for x in v[1]) + ")"
    if t == 'co': return f"co({show(v[1], E)},{show(v[2], E)})"
    if t == 'ch':
        fid, cond = v[1]
        return f"ch({E.ix.files[fid][0]}:{cond},{show(v[2], E)},{show(v[3], E)})"
    if t == 'pre': return f"pre({show(v[1], E)})"
    if t == 'gorecv':
        return f"gorecv({v[1][0]},{v[1][1]})"
    if t == 'obj_of':
        fid, name = v[1]
        return f"obj_of({E.ix.files[fid][0]}#{name})"
    return "?" + str(t)


def arg_lines(label, v, E):
    line = f"  {label} {show(v, E)}"
    exps = engine.expand(v)
    has = False
    addrs = []
    for toks in exps:
        if any(t[0] == 't' and t[1] != '' for t in toks): has = True
        p, tail = engine.path_of(toks)
        addrs.append(p + ("..." if tail else ""))
    if has and addrs:
        line += "  addresses: " + " ".join(addrs)
    return line


def main(argv):
    if len(argv) < 2:
        sys.stderr.write("usage: eval_dump.py INDEX [LANG...]\n")
        return 2
    ix = index.Index(argv[1])
    E = engine.Engine(ix)
    langs = argv[2:] or ["typescript", "javascript"]
    files = [(path, lang, fid) for fid, (path, lang, _) in ix.files.items() if lang in langs]
    files.sort(key=lambda x: (x[0], x[2]))
    out = []
    for path, lang, fid in files:
        m = E.fm(fid)
        for f in m.fns:
            for n in f.calls:
                out.append(f"{m.path}:{n.line} {n.name or '-'}")
                pos, kw = E.args(n, f)
                for i, v in enumerate(pos):
                    out.append(arg_lines(str(i), v, E))
                for e in kw:
                    name = e[1] if e[0] == 'k' else e[0]
                    val = e[2] if e[0] == 'k' else e[1]
                    out.append(arg_lines(name, val, E))
    if out:
        sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
