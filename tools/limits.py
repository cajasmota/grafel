"""limits.py [--accept]   Keeps the program small and in order. What is over a limit today stands in tools/limits.json and may not grow; new things keep the limits.
lines of a source file 800, of a rules file 200; comment lines in a row 2 (3 at the top of a file); no names of tasks in comments; no language named in shared code; no function twice; at most 40 source files directly in one folder."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); KEPT = "tools/limits.json"
LANG = re.compile(r'"(java|python|typescript|csharp|go|javascript|tsx)"|(?<!Flow)\.(Java|Python|TypeScript|CSharp|Go)\b')


def measure():
    out = {}
    folders = {}
    for f in subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "src", "libs", "rules", "support"], capture_output=True, text=True).stdout.split("\n"):
        if not f.endswith((".blood", ".json", ".yaml")) or "/vendor/" in f or "/fixtures/" in f or "/example" in f or not os.path.exists(f): continue
        L = open(f, encoding="utf-8").read().split("\n"); found = {}; code = f.endswith(".blood")
        if len(L) > (800 if code else 200): found["lines"] = len(L)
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
        if n > 40: out.setdefault(d, {})["files in folder"] = n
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


now = measure()
for same in repeated():
    for f, n in same[1:]: now.setdefault(f, {}); now[f]["repeated functions"] = now[f].get("repeated functions", 0) + 1
if sys.argv[1:] == ["--accept"]:
    json.dump(now, open(KEPT, "w"), indent=1, sort_keys=True); print(f"{len(now)} files over a limit are kept"); sys.exit()
kept = json.load(open(KEPT)) if os.path.exists(KEPT) else {}
bad = [f"{f}: {k} {v}, allowed {kept.get(f, {}).get(k, 'none over the limit')}" for f, d in now.items() for k, v in d.items() if v > kept.get(f, {}).get(k, 0)]
total = lambda d, k: sum(x.get(k, 0) for x in d.values())
print("limits: " + ", ".join(f"{k} {total(now, k)}" for k in ("long comments", "tasks named", "languages named", "repeated functions", "files in folder")) + f", files too long {sum('lines' in x for x in now.values())}")
if bad:
    print("\n".join(bad[:20]))
    if any("repeated" in b for b in bad): print("repeated: " + "; ".join(" = ".join(f"{f}:{n}" for f, n in x) for x in repeated()))
    sys.exit(1)
