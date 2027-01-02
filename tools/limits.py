"""limits.py [--accept]   Keeps the program small and in order. What is over a limit today stands in tools/limits.json and may not grow; new things keep the limits.
lines of a source file 800, of a rules file 200, each at most 200 characters; comment lines in a row 2 (3 at the top of a file); no names of tasks in comments; no language named in shared code; no function twice; at most 25 source files directly in one folder; no names of one project in src/."""
import contextlib, io, json, os, re, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); KEPT = "tools/limits.json"
LANG = re.compile(r'"(java|python|typescript|csharp|go|javascript|tsx)"|(?<!Flow)\.(Java|Python|TypeScript|CSharp|Go)\b')
NAME = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*\.?$')


def measure():
    out = {}
    folders = {}
    for f in subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "src", "libs", "rules", "support"], capture_output=True, text=True).stdout.split("\n"):
        if not f.endswith((".blood", ".json", ".yaml")) or "/vendor/" in f or "/fixtures/" in f or "/example" in f or not os.path.exists(f): continue
        L = open(f, encoding="utf-8").read().split("\n"); found = {}; code = f.endswith(".blood")
        if len(L) > (800 if code else 200): found["lines"] = len(L)
        wide = 0 if code else sum(len(l) > 200 for l in L)
        if wide: found["wide lines"] = wide
        if code:
            d = os.path.dirname(f)
            folders[d] = folders.get(d, 0) + 1
            run = most = tasks = names = 0; top = True
            for l in L:
                s = l.strip()
                if s.startswith("//"):
                    run += 1; tasks += bool(re.search(r"\b[TMSEP]\d{2,}[a-z]?\b", s))
                    if run > (3 if top else 2): most += 1
                else:
                    run = 0
                    if s: top = False
                    if not f.startswith(("src/languages/", "libs/", "src/core/languages.blood")) and "_tests" not in f and LANG.search(l.split("//")[0]): names += 1
            for k, v in (("long comments", most), ("tasks named", tasks), ("languages named", names)):
                if v: found[k] = v
        if found: out[f] = found
    for d, n in folders.items():
        if n > 25: out.setdefault(d, {})["files in folder"] = n
    return out


def repeated():
    """The same body, blanks aside, in more than one file of src/: it belongs into one shared place."""
    seen = {}
    for f in subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "src"], capture_output=True, text=True).stdout.split("\n"):
        if not f.endswith(".blood") or "_tests" in f or not os.path.exists(f): continue
        for m in re.finditer(r"^(?:pub |priv )?fn (\w+)[^\n]*\{\n((?:.*\n)*?)\}\n", open(f, encoding="utf-8").read(), re.M):
            body = re.sub(r"\s+", " ", re.sub(r"//[^\n]*", "", m[2])).strip()
            if len(body) > 80: seen.setdefault(body, set()).add((f, m[1]))
    return [sorted(v) for v in seen.values() if len({f for f, _ in v}) > 1]


def grammar_kinds():
    kinds = set()
    for base, _, files in os.walk("vendor"):
        for fn in files:
            if fn != "node-types.json": continue
            try: nodes = json.load(open(os.path.join(base, fn), encoding="utf-8"))
            except (OSError, ValueError): continue
            for x in nodes:
                if isinstance(x, dict) and isinstance(x.get("type"), str): kinds.add(x["type"])
    return kinds


def support_words():
    words = set()
    for base, _, files in os.walk("support"):
        for fn in files:
            p = os.path.join(base, fn)
            try:
                if os.path.getsize(p) > 5000000: continue
                t = open(p, encoding="utf-8", errors="ignore").read()
            except OSError: continue
            words.update(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", t))
    return words


def literal_places(text):
    out = []; i = 0; n = len(text); line = 1
    while i < n:
        c = text[i]
        if c == "\n":
            line += 1; i += 1
        elif c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n": i += 1
        elif c == "'":
            j = i + 1
            while j < n and text[j] != "'" and text[j] != "\n":
                if text[j] == "\\" and j + 1 < n: j += 2; continue
                j += 1
            if j < n and text[j] == "'": i = j + 1
            else: i = j
        elif c == '"':
            j = i + 1; buf = []
            while j < n and text[j] != '"' and text[j] != "\n":
                if text[j] == "\\" and j + 1 < n:
                    buf.append(text[j:j + 2]); j += 2; continue
                buf.append(text[j]); j += 1
            if j < n and text[j] == '"':
                out.append(("".join(buf), line)); i = j + 1
            else: i = j
        else: i += 1
    return out


def literals(text):
    return [v for v, _ in literal_places(text)]


def scan_names(root="src", grammar=None, words=None):
    grammar = grammar_kinds() if grammar is None else grammar
    words = support_words() if words is None else words
    found = {}; held = set()
    for base, dirs, files in os.walk(root):
        dirs.sort()
        for fn in sorted(files):
            if not fn.endswith(".blood"): continue
            p = os.path.join(base, fn).replace(os.sep, "/")
            if "_tests" in p or "/tests/" in "/" + p + "/": continue
            try: text = open(p, encoding="utf-8").read()
            except OSError: continue
            for v, line in literal_places(text):
                if not NAME.match(v) or not (any(c.isupper() for c in v) or "_" in v): continue
                held.add(v)
                if v in grammar or v in words: continue
                found.setdefault(v, []).append((p, line))
    return found, held


def name_bad(actual, held, kept_names):
    bad = []
    for n in sorted(actual):
        if n not in kept_names:
            for f, line in actual[n]:
                bad.append(f"{f}:{line}: names of one project {n}: new name; expected a node kind of a grammar, a name in support/, or an entry with a reason in tools/limits.json")
    for n in sorted(kept_names):
        if not str(kept_names[n]).strip():
            bad.append(f"{n}: names of one project: no reason; add a reason to its entry in tools/limits.json")
        if n not in held:
            bad.append(f"{n}: names of one project: entry is gone from src/; remove it from tools/limits.json")
    return bad


def selftest():
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "src"); os.makedirs(src)
        kept = os.path.join(d, "limits.json")
        open(kept, "w").write("{}")
        open(os.path.join(src, "a.blood"), "w").write('fn f() { let b = "class_declaration" let c = "plain" }\n')
        open(os.path.join(src, "a_tests.blood"), "w").write('fn t() { let a = "Project_Name" }\n')
        assert literals('if c == \'"\' { return "Project_Name" }') == ["Project_Name"]
        def run():
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    main([], root=src, kept_path=kept, now={}, grammar={"class_declaration"}, words=set())
                code = 0
            except SystemExit as e:
                code = e.code
            return code, buf.getvalue()
        code, out = run()
        assert code == 0 and "class_declaration" not in out, (code, out)
        open(os.path.join(src, "b.blood"), "w").write('if c == \'"\' { return "Project_Name" }\n')
        code, out = run()
        assert code == 1 and "b.blood:1:" in out and "Project_Name" in out and "new name" in out, (code, out)
        json.dump({"names of one project": {"Gone_Name": "to remove"}}, open(kept, "w"))
        code, out = run()
        assert code == 1 and "Gone_Name" in out and "gone" in out, (code, out)
    print("ok: limits self-test")


def main(args=None, root="src", kept_path=KEPT, now=None, grammar=None, words=None):
    args = sys.argv[1:] if args is None else args
    if args == ["--self-test"]:
        selftest(); return
    if now is None:
        now = measure()
        for same in repeated():
            for f, n in same[1:]: now.setdefault(f, {}); now[f]["repeated functions"] = now[f].get("repeated functions", 0) + 1
    kept = json.load(open(kept_path)) if os.path.exists(kept_path) else {}
    if args == ["--accept"]:
        out = dict(now)
        if "names of one project" in kept: out["names of one project"] = kept["names of one project"]
        json.dump(out, open(kept_path, "w"), indent=1, sort_keys=True); print(f"{len(now)} files over a limit are kept"); return
    actual, held = scan_names(root, grammar, words)
    kept_names = kept.get("names of one project", {})
    bad = name_bad(actual, held, kept_names)
    bad += [f"{f}: {k} {v}, allowed {kept.get(f, {}).get(k, 'none over the limit')}" for f, d in now.items() for k, v in d.items() if v > kept.get(f, {}).get(k, 0)]
    total = lambda d, k: sum(x.get(k, 0) for x in d.values())
    print("limits: " + ", ".join(f"{k} {total(now, k)}" for k in ("long comments", "tasks named", "languages named", "repeated functions", "files in folder", "wide lines")) + f", files too long {sum('lines' in x for x in now.values())}, names of one project {len(actual)}")
    if bad:
        print("\n".join(bad[:20]))
        if any("repeated" in b for b in bad): print("repeated: " + "; ".join(" = ".join(f"{f}:{n}" for f, n in x) for x in repeated()))
        sys.exit(1)


if __name__ == "__main__":
    main()
