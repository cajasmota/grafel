#!/usr/bin/env python3
"""Code that the command line does not reach.   tools/unused.py [--cut]

Follows names from `main` through src/. A name counts for every item of that name in its namespace, so what is listed is
certainly unused, and something unused may be missed. --cut removes it; then `$BLOOD check` and the examples decide."""
import collections, glob, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/src")
HEAD = re.compile(r"^(?:pub |priv )?(?:shareable |extern )*(fn|struct|enum|const|service|impl|trait|test)\b\s*([A-Za-z_]\w*)?")


def items(text):
    """[(kind, name, text)]: each item with the comments above it; kind "" for what stands between."""
    L = text.split("\n"); out = []; pend = []; i = 0
    while i < len(L):
        l = L[i]
        if l.startswith(("//", "@")): pend.append(l); i += 1; continue
        m = HEAD.match(l)
        if not m: out.append(("", "", "\n".join(pend + [l]))); pend = []; i += 1; continue
        after = L[i + 1] if i + 1 < len(L) else ""; closed = all(l.count(a) == l.count(b) for a, b in ("{}", "[]", "()")); j = i
        more = after.startswith("{") or re.match(r"\s+(fails|needs|where)\b", after)
        if not (closed and not more and (m[1] == "const" or l.rstrip().endswith("}"))):
            j += 1
            while j < len(L) and L[j] not in ("}", "]", ")"): j += 1
        out.append((m[1], m[2] or "", "\n".join(pend + L[i:j + 1]))); pend = []; i = j + 1
    if pend: out.append(("", "", "\n".join(pend)))
    return out


files = [f for f in glob.glob("**/*.blood", recursive=True) if not f.endswith("_tests.blood") and not f.startswith("src/testkit/")]
F = {f: items(open(f, encoding="utf-8").read()) for f in files}
NS = {f: re.search(r"(?m)^namespace\s+([\w.]+)", open(f, encoding="utf-8").read())[1] for f in files}
by = collections.defaultdict(list); spaces = sorted(set(NS.values()), key=len, reverse=True)
for f in files:
    for n, (k, name, _) in enumerate(F[f]):
        if name: by[NS[f], name].append((f, n))


def used(f, text):
    text = re.sub(r"(?m)^\s*//.*$", "", text); out = {(NS[f], w) for w in re.findall(r"[A-Za-z_]\w*", text)}
    for q in re.findall(r"\bgrafel(?:\.\w+)+", text):
        for s in spaces:
            if q.startswith(s + "."): out.add((s, q[len(s) + 1:].split(".")[0]))
    return out


seen = set(); todo = by["grafel", "main"][:]
while todo:
    x = todo.pop()
    if x in seen: continue
    seen.add(x); todo += [y for r in used(x[0], F[x[0]][x[1]][2]) for y in by.get(r, ()) if y not in seen]
lost = 0
for f in sorted(files):
    dead = [n for n, (k, _, _) in enumerate(F[f]) if k and (f, n) not in seen]
    if not dead: continue
    lines = sum(F[f][n][2].count("\n") + 1 for n in dead); lost += lines; print(f"{lines:5} {f}: " + ", ".join(F[f][n][1] for n in dead[:8]) + (" ..." if len(dead) > 8 else ""))
    if "--cut" in sys.argv:
        keep = [t for n, (_, _, t) in enumerate(F[f]) if n not in dead]
        if any(k for n, (k, _, _) in enumerate(F[f]) if n not in dead): open(f, "w", encoding="utf-8").write(re.sub(r"\n{3,}", "\n\n", "\n".join(keep)).strip("\n") + "\n")
        else: os.remove(f)
print(f"{lost} lines not reached"); sys.exit(bool(lost) and "--cut" not in sys.argv)
