#!/usr/bin/env python3
"""Runs the examples: small projects in examples/<name>/, indexed by grafel, against what must come out.

  tools/examples.py [NAME...]          all, or those named by one of the words: whole folders of the name, so data/sql is support/data/sql/example and not python/data/sqlalchemy (an example of a technology is support/<path>/example, named by <path>)
  tools/examples.py --write NAME...    writes what comes out as the expected result; read the change before you keep it
  tools/examples.py --edit [NAME...]   edits each project several times (sources, and the documents that a step reads) and checks that the edited index is the index of the edited files
  tools/examples.py --cost [NAME...]   time of each example and how many of its link and node forms no other example has

examples/<name>/expected/graph.txt     nodes and links of the graph, sorted
examples/<name>/expected/answers.txt   questions, each line `$ callers Orders.place` followed by the exact answer; optional
examples/<name>/expected/open.txt      what is wrong or missing and not built yet; such an example is counted and not run
Everything beside expected/ is the project. Each is copied into a folder of its own and is a git repository there."""
import collections, concurrent.futures, difflib, json, os, pathlib, re, shutil, sqlite3, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAM = os.path.abspath(os.environ.get("GRAFEL_PROGRAM") or (f"{ROOT}/grafel.exe" if os.path.exists(f"{ROOT}/grafel.exe") else f"{ROOT}/grafel"))
GRAMMARS = os.path.abspath(os.environ.get("GRAFEL_GRAMMARS") or f"{ROOT}/grammars/built")
KIND = {1: "folder", 2: "file", 3: "type", 4: "function", 6: "route", 7: "endpoint", 8: "topic", 9: "table", 10: "job", 11: "machine", 12: "schedule", 13: "gateway"}
LINK = {1: "CALLS", 2: "IMPORTS", 3: "EXTENDS", 4: "IMPLEMENTS", 5: "CREATES", 6: "ROUTES_TO", 7: "SUBSCRIBES_TO", 8: "PUBLISHES_TO", 9: "MAPS_TO", 10: "MAY_CALL", 11: "RUNS", 12: "SENDS_TO", 13: "RECEIVES_FROM", 14: "READS", 15: "WRITES", 16: "MAY_READ", 17: "MAY_WRITE", 18: "TRIGGERS", 19: "PASSES_NAME", 22: "REQUESTS"}
OUTSIDE = 2147483648


def dump(db):
    """The graph as sorted lines that a person can read. Outside names are written, not their numbers, which depend on the order of first use."""
    c = sqlite3.connect(pathlib.Path(os.path.abspath(db)).as_uri() + "?mode=ro", uri=True); q = lambda s: c.execute(s).fetchall()
    files = dict(q("select node,path from file")); N = {r[0]: r[1:] for r in q("select id,name,owner,kind,file,line,extra from node")}
    out = {i: n for i, n in q("select id,name from outside")}
    def name(i):
        if i < 0: return "outside " + out[-i]
        if i not in N: return "outside " + str(out.get(i - OUTSIDE, i))
        n, o, k, *_ = N[i]; up = N.get(o); return f"{up[0]}.{n}" if up and up[2] in (3, 4) and not n.startswith(up[0] + ".") else n
    L = []
    for i, (n, o, k, f, line, extra) in N.items():
        if k > 1: L.append(f"{KIND.get(k, k)} {name(i)}  {files.get(f, '-')}:{line}" + (f"  [{extra}]" if extra else ""))
    for o, n, t, line in q("select owner,name,type,line from field"): L.append(f"field {name(o)}.{n}: {t or '-'}  :{line}")
    for a, k, b, line in q("select l.src,l.kind,l.dst,l.line+coalesce((select n.line from node n where n.id=l.src),0) from link l"): L.append(f"{name(a)} -{LINK.get(k, k)}-> {name(b)}  :{line}")
    for s, k, v in q("select subject,key,value from fact"): L.append(f"fact {name(s)} {k} = {v}")
    c.close(); return "".join(x + "\n" for x in sorted(L))


def searched(db):
    """The search rows by path, without their ids: an edited index must hold the rows a fresh one holds, and no more."""
    try:
        c = sqlite3.connect(pathlib.Path(os.path.abspath(db)).as_uri() + "?mode=ro", uri=True)
        rows = c.execute("select path, hex(content), sig, rows, tokens from searched order by path, sig, rows, tokens").fetchall(); c.close()
    except sqlite3.Error as e:
        return f"searched: not read ({e})\n"
    return "".join(f"searched {p} {h} {sig} {n} {t}\n" for p, h, sig, n, t in rows)


EDIT_EXT = (".java", ".ts", ".tsx", ".js", ".py", ".go", ".cs")


def sources(root):
    """The source files of a project, sorted by path, so that every run takes the same first and last one."""
    out = []
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x != ".git"]
        out += [os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/") for f in fs if f.endswith(EDIT_EXT)]
    return sorted(out)


def add_comment(text, rel):
    return text + "\n" + ("# grafel edit" if rel.endswith(".py") else "// grafel edit") + "\n"


def add_function(text, rel):
    if rel.endswith(".java"):
        fn, i = "    public static int grafelEdit() { return 1; }\n", text.rfind("}")  # the last brace closes the class
        return text + fn if i < 0 else text[:i] + fn + text[i:]
    if rel.endswith(".py"): return text + "\n\ndef grafel_edit():\n    return 1\n"
    if rel.endswith(".cs"): return text + "\nclass GrafelEdit { int One() { return 1; } }\n"
    if rel.endswith(".go"): return text + "\nfunc grafelEdit() int {\n\treturn 1\n}\n"
    return text + "\nexport function grafelEdit() {\n  return 1;\n}\n"


DOC_EXT = (".html", ".sql", ".jrxml", ".ktr", ".kjb", ".tf", ".tfvars")  # read by a step, not by a language; .yaml documents have no edit yet
XML_HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n'
EMPTY_DOC = {".html": "", ".sql": "", ".jrxml": XML_HEAD + "<jasperReport/>\n", ".ktr": XML_HEAD + "<transformation/>\n", ".kjb": XML_HEAD + "<job/>\n", ".tf": "", ".tfvars": ""}
DOC_COPY = {".jrxml": ("</jasperReport>", "  <queryString><![CDATA[select 1 from zz_x]]></queryString>\n"),
            ".ktr": ("</transformation>", "  <step><name>zz_x</name><type>TableOutput</type><table>zz_x</table></step>\n"),
            ".kjb": ("</entries>", "    <entry><name>zz_x</name><type>SQL</type><sql>delete from zz_x</sql></entry>\n")}


def doc_add(text, rel):
    """An element or a statement added to the document, so that it gives a link: a table or a query of another name, or a component."""
    if rel.endswith(".sql"): return text + "\ncreate table zz_x (id int);\n"
    if rel.endswith(".tf"): return text + '\nresource "aws_sqs_queue" "zz_x" {\n  name = "zz_x"\n}\n'
    if rel.endswith(".tfvars"): return text + '\nzz_x = "zz"\n'
    # A copy of an element gives no new link: the link is to the same target. A component the template does not use yet does.
    if rel.endswith(".html"): return text + "\n<visits-page></visits-page>\n"
    close, copy = DOC_COPY[os.path.splitext(rel)[1]]
    i = text.rfind(close)  # the last closing tag ends the document
    return text + copy if i < 0 else text[:i] + copy + text[i:]


def doc_empty(text, rel):
    """The document of its kind with nothing in it."""
    return EMPTY_DOC[os.path.splitext(rel)[1]]


def document_files(folder, source_paths):
    """The documents that a step read and made a node or a link of, by path, sorted: a document that no step reads is not chosen."""
    c = sqlite3.connect(pathlib.Path(os.path.abspath(f"{folder}/graph.db")).as_uri() + "?mode=ro", uri=True)
    try: rows = c.execute("select f.path from file f where exists (select 1 from node n where n.file = f.node) or exists (select 1 from link l where l.src = f.node) order by f.path").fetchall()
    finally: c.close()
    return [p for (p,) in rows if p not in source_paths and p.endswith(DOC_EXT)]


def differ_text(change, want, got):
    """The first 20 lines of the difference; `want` is the index made fresh, `got` the index that was edited."""
    return change + "\n" + "".join(list(difflib.unified_diff(want.splitlines(True), got.splitlines(True), "fresh", "edited", n=0))[:20])


def failed_text(cmd, r, index_dir):
    """What is needed to understand a failed command: the command, its exit code, its output and the end of index.log."""
    parts = [f"command: {subprocess.list2cmdline(cmd)}", f"exit: {r.returncode}"]
    out = (r.stderr or "") + (r.stdout or "")
    if out.strip(): parts.append("output:\n" + out[-1500:])
    log = f"{index_dir}/index.log"
    if os.path.exists(log):
        with open(log, encoding="utf-8", errors="replace") as f: tail = f.readlines()[-25:]
        parts.append("index.log (end):\n" + "".join(tail))
    else:
        parts.append("index.log: missing")
    return "\n".join(parts)


FILL = "grafel_fill"


def fillers(sources_n):
    """How many small files go beside a project: 12, or 5 for each of its source files when that is more (at most 60)."""
    return max(12, min(60, 5 * sources_n))


def filler(i, ext):
    """One small file with one function or class of its own, in the language of ext."""
    if ext == ".py": return f"def fill{i}():\n    return {i}\n"
    if ext == ".go": return f"package fill\n\nfunc Fill{i}() int {{\n\treturn {i}\n}}\n"
    if ext == ".java": return f"class Fill{i} {{\n    static int one() {{ return {i}; }}\n}}\n"
    if ext == ".cs": return f"class Fill{i} {{\n    int One() {{ return {i}; }}\n}}\n"
    return f"export function fill{i}() {{\n  return {i};\n}}\n"


CALL_LINE = "  fill1();\n"


def with_call(text):
    """fill0 calls fill1: a call in a file that no following of values reads (calls-values, TypeScript fillers)."""
    if "  return 0;\n" not in text: raise SystemExit(f"fill0 has no body to call from: {text!r}")
    return text.replace("  return 0;\n", CALL_LINE + "  return 0;\n", 1)


def whole_line(folder):
    """The line of index.log that says graph.db was made whole again, or '' when the run kept it."""
    log = f"{folder}/index.log"
    if not os.path.exists(log): return ""
    with open(log, encoding="utf-8", errors="replace") as f: return next((l.strip() for l in f if "graph.db: whole, not edited" in l), "")


LINKED = []  # what the edits said about linking: "in a world" or "whole: <reason>", from index.log


def linked_lines(folder):
    """The lines of index.log that say what linking did to a language. Each run writes index.log anew, so this is read after each run."""
    log = f"{folder}/index.log"
    if not os.path.exists(log): return []
    with open(log, encoding="utf-8", errors="replace") as f: return [l for l in f.read().splitlines() if " linked " in l]


SHORT = set()  # the examples after --short get three of the edits: a comment, a function, a comment at the top

def edit_one(name):
    """Edits a copy of the project several times. After each edit the index that was edited must equal an index made fresh: the graph and the search rows by path."""
    src = project(name); tmp = tempfile.mkdtemp(prefix="grafel-edit-")
    env = {**os.environ, "GRAFEL_GRAMMARS": GRAMMARS, "GRAFEL_WORLD_FROM": "0", "GRAFEL_HOME": tmp, "HOME": tmp, "GIT_CONFIG_GLOBAL": os.devnull}
    run = lambda *a, cwd=ROOT: subprocess.run(a, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    p = f"{tmp}/p"
    def index(folder, edit=False):
        cmd = [PROGRAM, "index", p, folder]
        r = run(*cmd)
        if edit: LINKED.extend(linked_lines(folder))  # only the edits count: the fresh indexes are not linked as an edit
        if r.returncode: return False, failed_text(cmd, r, folder)
        return True, dump(f"{folder}/graph.db") + searched(f"{folder}/graph.db")
    try:
        shutil.copytree(src, p, ignore=lambda d, fs: ["expected"] if d == src else []); git = ("git", "-c", "user.name=t", "-c", "user.email=t")
        run("git", "init", "-q", cwd=p); srcs = sources(p)
        first, last = (srcs[0], srcs[-1]) if srcs else (None, None); ext = os.path.splitext(last)[1] if srcs else ""
        if srcs:
            orig = open(f"{p}/{first}", "rb").read()
            # Fillers are written before the first index and after the list of sources, so the edits never pick them.
            os.makedirs(f"{p}/{FILL}", exist_ok=True)
            for i in range(fillers(len(srcs))):
                stem = f"Fill{i}" if ext in (".java", ".cs") else f"fill{i}"
                with open(f"{p}/{FILL}/{stem}{ext}", "w", encoding="utf-8", newline="") as f: f.write(filler(i, ext))
            fill0 = f"{p}/{FILL}/fill0{ext}"
            if name == "calls-values":
                with open(fill0, "w", encoding="utf-8", newline="") as f: f.write(with_call(filler(0, ext)))
        run("git", "add", "-Af", cwd=p); run(*git, "commit", "-qm", "x", cwd=p)
        ok, got = index(f"{tmp}/i")
        if not ok: return name, "failed", got + "\n"
        docs = document_files(f"{tmp}/i", set(srcs))
        if not srcs and not docs: return name, "failed", "no source file to edit\n"
        def comment():
            # As before, the write opens and empties the file before the comment is written.
            with open(f"{p}/{first}", "w", encoding="utf-8", newline="") as f: f.write(add_comment("", first))
        def delete(): os.remove(f"{p}/{first}")
        def back_and_function():
            open(f"{p}/{first}", "wb").write(orig)
            # Read before it is opened for writing: that empties the file.
            with open(f"{p}/{last}", encoding="utf-8", newline="") as f: text = f.read()
            with open(f"{p}/{last}", "w", encoding="utf-8", newline="") as f: f.write(add_function(text, last))
        def top_comment():
            # A comment above the first line moves every line of the file: the steps must still give the fresh graph.
            text = open(f"{p}/{last}", encoding="utf-8", newline="").read()
            with open(f"{p}/{last}", "w", encoding="utf-8", newline="") as f: f.write(add_comment("", last).lstrip("\n") + text)
        def middle_comment():
            # A comment above the first class or function: all below moves with it, also a call that stands outside of both.
            with open(f"{p}/{last}", encoding="utf-8", newline="") as f: lines = f.read().splitlines(True)
            at = next((i for i, l in enumerate(lines) if i and re.match(r"(?:(?:export|default|public|internal|final|abstract|sealed|static|async) )*(?:class|def|function|func|interface|enum|record)\b", l)), None)
            if at is None: return False
            lines.insert(at, ("# grafel edit" if last.endswith(".py") else "// grafel edit") + "\n")
            with open(f"{p}/{last}", "w", encoding="utf-8", newline="") as f: f.write("".join(lines))
        def without_call():
            # A call that goes from a file no following of values reads: the graph must not change, and no step may run.
            with open(fill0, "w", encoding="utf-8", newline="") as f: f.write(filler(0, ext))
        def comment_fill0():
            # The same file again: the step must judge this edit from the state the last quiet edit left, not the old one.
            with open(fill0, encoding="utf-8", newline="") as f: text = f.read()
            with open(fill0, "w", encoding="utf-8", newline="") as f: f.write(text + add_comment("", fill0))
        steps = [(f"comment added to {first}", comment, True, False), (f"{first} deleted", delete, False, False), (f"{first} back as it was, {last} got a function", back_and_function, True, False),
                 (f"comment added at the top of {last}", top_comment, True, False), (f"comment added above the first class or function of {last}", middle_comment, True, True),
                 (f"{FILL}/fill0 no longer calls fill1", without_call, True, True),
                 (f"a comment at the end of {FILL}/fill0 after that", comment_fill0, True, True)]
        for k, (label, step, edit_step, quiet) in enumerate(steps if srcs else [], 1):
            if name in SHORT and k not in (1, 3, 4): continue
            if step() is False: continue
            run("git", "add", "-A", cwd=p)
            ok_fresh, want = index(f"{tmp}/j{k}")
            ok, got = index(f"{tmp}/i", edit=True)
            if not ok_fresh and not ok: continue  # both fail, e.g. no source left: the same
            if want != got: return name, "differs", differ_text(f"change {k}: {label}", want, got)
            if edit_step and ok and whole_line(f"{tmp}/i"): return name, "differs", f"{label}: {whole_line(f'{tmp}/i')}\n"
            if quiet and name == "calls-values" and ok:
                # Lines that move with a comment above a function, or a call that goes from an unread file, must not make following values run again.
                log = open(f"{tmp}/i/index.log", encoding="utf-8", errors="replace").read()
                if "needs: run" in log: return name, "differs", f"{label}: the log says needs: run\n"
        if name == "typescript/angular":
            page = "src/routing/login.component.html"
            def page_append_comment():
                with open(f"{p}/{page}", encoding="utf-8", newline="") as f: text = f.read()
                with open(f"{p}/{page}", "w", encoding="utf-8", newline="") as f: f.write(text + "<!-- edit -->\n")
            def page_change_link():
                with open(f"{p}/{page}", encoding="utf-8", newline="") as f: text = f.read()
                if 'routerLink="/login"' not in text: return False
                with open(f"{p}/{page}", "w", encoding="utf-8", newline="") as f: f.write(text.replace('routerLink="/login"', 'routerLink="/orders/listing"', 1))
            page_steps = [("a comment at the end of " + page, page_append_comment, True), ("routerLink changed in " + page, page_change_link, False)]
            for k, (label, step, quiet) in enumerate(page_steps, 100):
                if step() is False: continue
                run("git", "add", "-A", cwd=p)
                ok_fresh, want = index(f"{tmp}/j{k}")
                ok, got = index(f"{tmp}/i", edit=True)
                if not ok_fresh or not ok: return name, "failed", (got if not ok else want) + "\n"
                if want != got: return name, "differs", differ_text(label, want, got)
                if whole_line(f"{tmp}/i"): return name, "differs", f"{label}: {whole_line(f'{tmp}/i')}\n"
                log = open(f"{tmp}/i/index.log", encoding="utf-8", errors="replace").read()
                if quiet:
                    if "grafel: typescript: linked whole:" in log or "grafel: needs: run:" in log:
                        return name, "differs", f"{label}: the log says linked whole or needs ran\n{log[-2000:]}"
                    if "grafel: typescript: linked " in log:
                        return name, "differs", f"{label}: typescript was linked\n{log[-2000:]}"
                elif not re.search(r"^grafel: typescript: linked ", log, re.M):
                    return name, "differs", f"{label}: typescript was not linked\n{log[-2000:]}"
        # The first two documents: the first gets a copy that gives a link, the second is emptied. Each is checked like a source edit.
        doc_edits = [] if name in SHORT else list(zip(docs[:2], (doc_add, doc_empty)))
        before, changed = dump(f"{tmp}/i/graph.db"), []
        for k, (rel, change) in enumerate(doc_edits, len(steps) + 1):
            with open(f"{p}/{rel}", encoding="utf-8", newline="") as f: text = f.read()
            with open(f"{p}/{rel}", "w", encoding="utf-8", newline="") as f: f.write(change(text, rel))
            run("git", "add", "-A", cwd=p)
            ok_fresh, want = index(f"{tmp}/j{k}")
            ok, got = index(f"{tmp}/i", edit=True)
            if not ok_fresh or not ok: return name, "failed", (got if not ok else want) + "\n"
            if want != got: return name, "differs", differ_text(f"change {k}: {rel} edited", want, got)
            if whole_line(f"{tmp}/i"): return name, "differs", f"{rel} edited: {whole_line(f'{tmp}/i')}\n"
            now = dump(f"{tmp}/i/graph.db"); changed.append(now != before); before = now
        if doc_edits and not any(changed): return name, "failed", f"an edit of {doc_edits[0][0]} changes nothing\n"
        # A comment at the end moves nothing: no step of src/steps/ may run for it.
        if srcs:
            with open(f"{p}/{last}", "a", encoding="utf-8", newline="") as f: f.write("\n" + add_comment("", last))
            run("git", "add", "-A", cwd=p); ok, got = index(f"{tmp}/i")
            if ok and whole_line(f"{tmp}/i"): return name, "differs", f"a comment at the end of {last}: {whole_line(f'{tmp}/i')}\n"
            if ok:
                log = open(f"{tmp}/i/index.log", encoding="utf-8", errors="replace").read(); ran = sorted(set(re.findall(r"^grafel: (\w+): run: (.*)$", log, re.M)))
                if ran: return name, "differs", f"a comment at the end of {last} made these steps run: {ran}\n"
        return name, "same", ""
    finally: shutil.rmtree(tmp, ignore_errors=True)


def form(line):
    """What a line of graph.txt says, without its names: the kind of a node, the arrow of a link, and the [..] at the end."""
    m = re.search(r" -(\w+)-> ", line); word = m.group(1) if m else line.split(None, 1)[0]
    b = re.search(r"\s\[([^\]]*)\]$", line)
    return word + (f" [{b.group(1)}]" if b else "")


def cost_one(name):
    """Indexes the project once, timed, and returns what the example has: its seconds, its language, its lines and its forms."""
    src = project(name); tmp = tempfile.mkdtemp(prefix="grafel-cost-")
    env = {**os.environ, "GRAFEL_GRAMMARS": GRAMMARS, "GRAFEL_WORLD_FROM": "0", "GRAFEL_HOME": tmp, "HOME": tmp, "GIT_CONFIG_GLOBAL": os.devnull}
    run = lambda *a, cwd=ROOT: subprocess.run(a, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        shutil.copytree(src, f"{tmp}/p", ignore=lambda d, fs: ["expected"] if d == src else []); git = ("git", "-c", "user.name=t", "-c", "user.email=t")
        run("git", "init", "-q", cwd=f"{tmp}/p"); run("git", "add", "-Af", cwd=f"{tmp}/p"); run(*git, "commit", "-qm", "x", cwd=f"{tmp}/p")
        t = time.time(); cmd = [PROGRAM, "index", f"{tmp}/p", f"{tmp}/i"]; p = run(*cmd); secs = time.time() - t
        if p.returncode: return name, "failed", failed_text(cmd, p, f"{tmp}/i")
        graph = dump(f"{tmp}/i/graph.db")
    finally: shutil.rmtree(tmp, ignore_errors=True)
    files = sources(src); ends = collections.Counter(os.path.splitext(f)[1][1:] for f in files)
    lang = min(ends, key=lambda e: (-ends[e], e)) if ends else "-"
    lines = sum(len(open(f"{src}/{f}", encoding="utf-8", errors="replace").read().splitlines()) for f in files)
    return name, secs, lang, lines, {(lang, form(l)) for l in graph.splitlines()}


def cost(names):
    """A table of the examples with expected/graph.txt: the slowest, the ones with the most forms of their own, and the ones with none."""
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("EXAMPLES_JOBS", "6"))) as e: R = list(e.map(cost_one, names))
    for n, secs, *rest in R:
        if secs == "failed": print(f"failed: {n}\n{rest[0]}")
    R = [r for r in R if r[1] != "failed"]
    holders = collections.Counter(f for r in R for f in r[4])
    rows = [(sum(holders[f] == 1 for f in forms), secs, name, lines) for name, secs, lang, lines, forms in R]
    for alone, secs, name, lines in sorted(rows, key=lambda r: (r[0], -r[1], r[2])): print(f"{name}  {secs:.1f} s  {lines} lines  alone {alone}")
    print(f"{len(R)} examples, {sum(r[0] == 0 for r in rows)} with nothing of their own")


def named(name, word):
    """A word names an example when it is whole folders of the name: data/sql is not python/data/sqlalchemy."""
    return re.search(r"(^|/)" + re.escape(word) + r"(/|$)", name) is not None


def project(name):
    """An example's folder: examples/<name>, or support/<name>/example for an example of a technology."""
    return f"{ROOT}/support/{name}/example" if os.path.isdir(f"{ROOT}/support/{name}/example") else f"{ROOT}/examples/{name}"


def all_names():
    """Every example by its name: the folders of examples/, and the example folders of support/ named by their path without support/ and /example."""
    names = [os.path.relpath(d, f"{ROOT}/examples") for d, ds, _ in os.walk(f"{ROOT}/examples") if "expected" in ds]
    names += [os.path.relpath(os.path.dirname(d), f"{ROOT}/support") for d, ds, _ in os.walk(f"{ROOT}/support") if "expected" in ds and os.path.basename(d) == "example"]
    return sorted(names)


def log_counters(path):
    """The counters of index.log by name: `unresolved 1` from a calls line, `nodes 42` from the graph line."""
    out = collections.Counter()
    if not os.path.exists(path): return out
    pats = (
        (r"^calls (\d+): project (\d+), library (\d+), unresolved (\d+)$", ("calls", "project", "library", "unresolved")),
        (r"^may_call (\d+): from (\d+) interface calls, most from one (\d+)$", ("may_call", "from", "most")),
        (r"^graph: (\d+) nodes, (\d+) fields, (\d+) links, (\d+) between nodes, (\d+) facts beside$", ("nodes", "fields", "links", "between", "facts")),
    )
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        for pat, names in pats:
            m = re.match(pat, line)
            if m:
                for name, v in zip(names, m.groups()): out[name] += int(v)
                break
    return out


def one(name, write):
    src = project(name); want = f"{src}/expected"
    if not write and os.path.exists(f"{want}/open.txt"): return name, "open", ""
    tmp = tempfile.mkdtemp(prefix="grafel-example-"); env = {**os.environ, "GRAFEL_GRAMMARS": GRAMMARS, "GRAFEL_WORLD_FROM": "0", "GRAFEL_HOME": tmp, "HOME": tmp, "GIT_CONFIG_GLOBAL": os.devnull}
    run = lambda *a, cwd=ROOT: subprocess.run(a, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        shutil.copytree(src, f"{tmp}/p", ignore=lambda d, fs: ["expected"] if d == src else []); git = ("git", "-c", "user.name=t", "-c", "user.email=t")
        run("git", "init", "-q", cwd=f"{tmp}/p"); run("git", "add", "-Af", cwd=f"{tmp}/p"); run(*git, "commit", "-qm", "x", cwd=f"{tmp}/p")
        cmd = [PROGRAM, "index", f"{tmp}/p", f"{tmp}/i"]
        p = run(*cmd)
        if p.returncode: return name, "failed", failed_text(cmd, p, f"{tmp}/i")
        got = {"graph.txt": dump(f"{tmp}/i/graph.db")}
        if os.path.exists(f"{want}/answers.txt"):
            a = ""
            for l in open(f"{want}/answers.txt", encoding="utf-8"):
                if l.startswith("$ "): w = l[2:].split(); r = run(PROGRAM, w[0], f"{tmp}/i", *w[1:]); a += l + r.stdout + r.stderr
            got["answers.txt"] = a
        if os.path.exists(f"{want}/counts.txt"):
            names = [l.split()[0] for l in open(f"{want}/counts.txt", encoding="utf-8") if l.split()]
            c = log_counters(f"{tmp}/i/index.log")
            got["counts.txt"] = "".join(f"{n} {c.get(n, 0)}\n" for n in names)
        diff = ""
        for f, g in got.items():
            p = f"{want}/{f}"
            old = ""
            if os.path.exists(p):
                with open(p, encoding="utf-8", newline="") as fh: old = fh.read()
            if write:
                os.makedirs(want, exist_ok=True)
                with open(p, "w", encoding="utf-8", newline="") as fh: fh.write(g)
            if old != g: diff += "".join(list(difflib.unified_diff(old.splitlines(True), g.splitlines(True), f"{name}/{f} expected", "came", n=0))[:20])
        return name, ("written" if diff else "same") if write else ("differs" if diff else "same"), diff
    finally: shutil.rmtree(tmp, ignore_errors=True)


def rule_tables():
    """Every rule id of the list tables in rules/*/*.json, with the table's path."""
    out = {}
    root = f"{ROOT}/rules"
    for lang in sorted(os.listdir(root)):
        d = f"{root}/{lang}"
        if not os.path.isdir(d): continue
        for f in sorted(os.listdir(d)):
            if not f.endswith(".json"): continue
            try: doc = json.load(open(f"{d}/{f}", encoding="utf-8"))
            except (OSError, ValueError): continue
            if not isinstance(doc, list): continue
            rel = f"rules/{lang}/{f}"
            for r in doc:
                if isinstance(r, dict) and isinstance(r.get("id"), str) and r["id"] not in out:
                    out[r["id"]] = rel
    return out


def rules_one(name):
    """Indexes one example and returns the rule counts written to index.log."""
    src = project(name)
    if os.path.exists(f"{src}/expected/open.txt"): return name, "open", {}
    tmp = tempfile.mkdtemp(prefix="grafel-rules-")
    env = {**os.environ, "GRAFEL_GRAMMARS": GRAMMARS, "GRAFEL_WORLD_FROM": "0", "GRAFEL_HOME": tmp, "HOME": tmp, "GIT_CONFIG_GLOBAL": "/dev/null"}
    run = lambda *a, cwd=ROOT: subprocess.run(a, cwd=cwd, env=env, capture_output=True, text=True)
    try:
        shutil.copytree(src, f"{tmp}/p", ignore=lambda d, fs: ["expected"] if d == src else [])
        git = ("git", "-c", "user.name=t", "-c", "user.email=t")
        run("git", "init", "-q", cwd=f"{tmp}/p"); run("git", "add", "-Af", cwd=f"{tmp}/p"); run(*git, "commit", "-qm", "x", cwd=f"{tmp}/p")
        p = run(PROGRAM, "index", f"{tmp}/p", f"{tmp}/i")
        if p.returncode: return name, "failed", {}
        counts = collections.Counter()
        log = f"{tmp}/i/index.log"
        if os.path.exists(log):
            for line in open(log, encoding="utf-8", errors="replace"):
                if not line.startswith("rule "): continue
                parts = line.split()
                if len(parts) >= 3:
                    try: counts[parts[1]] += int(parts[2])
                    except ValueError: pass
        return name, "same", counts
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(a):
    short = a[a.index("--short") + 1:] if "--short" in a else []; full = a[:a.index("--short")] if short else a
    a = [x for x in a if x != "--short"]
    write, edit, cst, rules = "--write" in a, "--edit" in a, "--cost" in a, "--rules" in a
    words = [x for x in a if x not in ("--write", "--edit", "--cost", "--rules")]; t0 = time.time()
    if write and not words: print("--write needs a name"); return 2
    if write and edit: print("--write and --edit do not go together"); return 2
    names = all_names(); names = [n for n in names if not words or any(named(n, w) for w in words)]
    if not names: print("no such example"); return 1
    if short:
        wide = [x for x in full if not x.startswith("--") and x not in short]
        SHORT.update(n for n in names if any(named(n, w) for w in short) and not any(named(n, w) for w in wide))
    if rules:
        tables = rule_tables()
        with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("EXAMPLES_JOBS", "6"))) as e: R = list(e.map(rules_one, names))
        used = collections.Counter()
        for _, _, c in R: used.update(c)
        missing = sorted((f, i) for i, f in tables.items() if used[i] == 0)
        for f, i in missing: print(f"never used: {i}  {f}")
        print(f"{len(tables)} rules, {len(missing)} never used")
        return 0
    if cst:
        cost([n for n in names if os.path.exists(f"{project(n)}/expected/graph.txt")]); return 0
    if edit:
        with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("EXAMPLES_JOBS", "6"))) as e: R = list(e.map(edit_one, names))
        for n, r, d in R:
            if r != "same": print(f"{r}: {n}\n{d}")
        world = [l for l in LINKED if " in a world of " in l]
        whole = collections.Counter(l.split("linked whole: ", 1)[1] for l in LINKED if "linked whole: " in l)
        print(f"{len(world)} edits linked in a world, {sum(whole.values())} whole")
        for reason, c in whole.most_common(): print(f"  {c} whole: {reason}")
        count = lambda r: sum(x[1] == r for x in R); failed = count("failed")
        print(f"{len(R)} examples edited: {count('same')} the same, {count('differs')} differ" + f", {failed} failed; {time.time() - t0:.1f} s")
        return bool(count("differs") + failed)
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("EXAMPLES_JOBS", "6"))) as e: R = list(e.map(lambda n: one(n, write), names))
    for n, r, d in R:
        if r in ("failed", "differs", "written"): print(f"{r}: {n}\n{d}")
    count = lambda r: sum(x[1] == r for x in R)
    print(f"{len(R)} examples: {count('same')} as expected, {count('differs')} differ, {count('failed')} failed, {count('open')} open, {count('written')} written; {time.time() - t0:.1f} s"); return bool(count("differs") + count("failed"))


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
