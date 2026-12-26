#!/usr/bin/env python3
"""The part of dist/windows-check.zip that runs on Windows.

check.cmd starts it with the Python in the folder python. It runs all examples, the edit test for all, a concurrent
index/callers test, line endings, a long path and a path with spaces and an umlaut. Every failure prints what is needed
to understand it: the command, its exit code, the end of index.log and the first 20 differing lines.
"""
import difflib, os, re, shutil, subprocess, sys, tempfile, threading, time, traceback
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
EXAMPLES = os.path.join(ROOT, "examples")
PROGRAM = os.path.join(ROOT, "grafel.exe")
sys.path.insert(0, TOOLS)
import examples as ex


def ext(path):
    """On Windows a path of 240 or more characters needs the verbatim prefix for Python itself."""
    if os.name == "nt":
        p = os.path.abspath(path).replace("/", "\\")
        if not p.startswith("\\\\?\\") and len(p) >= 240:
            return "\\\\?\\UNC\\" + p[2:] if p.startswith("\\\\") else "\\\\?\\" + p
    return path


def base_env(home, tmp=None):
    env = os.environ.copy()
    env.update({
        "GRAFEL_GRAMMARS": os.path.join(ROOT, "grammars", "built"),
        "GRAFEL_HOME": home,
        "HOME": home,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GRAFEL_METRICS": "0",
    })
    if tmp:
        os.makedirs(ext(tmp), exist_ok=True)
        env["TMP"] = tmp
        env["TEMP"] = tmp
    if os.name == "nt":
        env["PYTHONUTF8"] = "1"
    return env


def command_line(args):
    return subprocess.list2cmdline(args) if os.name == "nt" else " ".join(args)


def run_cmd(args, env, cwd=ROOT, timeout=None):
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)


def tail_lines(path, n=25, limit=4000):
    if not os.path.exists(ext(path)):
        return "(no index.log at %s)" % path
    with open(ext(path), encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    text = "\n".join(lines[-n:])
    return text[-limit:] if len(text) > limit else text


def first_diff(want, got, n=20):
    return "\n".join(list(difflib.unified_diff(want.splitlines(), got.splitlines(),
                                               "expected", "got", n=0, lineterm=""))[:n])


def fs_copy(src, dst, skip_expected=False):
    for d, ds, fs in os.walk(src):
        ds[:] = sorted(x for x in ds if not (skip_expected and d == src and x == "expected"))
        rel = os.path.relpath(d, src)
        target = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(ext(target), exist_ok=True)
        for name in sorted(fs):
            with open(os.path.join(d, name), "rb") as f:
                data = f.read()
            with open(ext(os.path.join(target, name)), "wb") as f:
                f.write(data)


def git_init(project, env):
    git = ["git", "-c", "core.longpaths=true", "-c", "user.name=t", "-c", "user.email=t", "-C", project]
    for args in (["init", "-q"], ["add", "-Af"], ["commit", "-qm", "x"]):
        r = run_cmd(git + args, env, cwd=ROOT)
        if r.returncode:
            raise RuntimeError("git failed\ncommand: %s\nexit: %d\n%s" %
                               (command_line(git + args), r.returncode, (r.stderr or r.stdout)[-2000:]))


def remove_tree(path):
    try:
        p = ext(path)
        if os.path.isdir(p) and not os.path.islink(p):
            for name in os.listdir(p):
                remove_tree(os.path.join(p, name))
            os.rmdir(p)
        elif os.path.exists(p):
            os.remove(p)
    except OSError:
        pass


def expected_graph(name):
    with open(os.path.join(EXAMPLES, name, "expected", "graph.txt"), encoding="utf-8", newline="") as f:
        return f.read()


def expected_answer(name, question):
    with open(os.path.join(EXAMPLES, name, "expected", "answers.txt"), encoding="utf-8", newline="") as f:
        lines = f.read().splitlines()
    marker = "$ " + question
    i = lines.index(marker) + 1
    j = i
    while j < len(lines) and not lines[j].startswith("$ "):
        j += 1
    return "\n".join(lines[i:j]) + "\n"


def index_result(label, args, env, index_dir):
    r = run_cmd(args, env, cwd=ROOT)
    detail = ""
    if r.returncode:
        detail = ("command: %s\nexit: %d\n" % (command_line(args), r.returncode) +
                  "output:\n" + ((r.stderr or "") + (r.stdout or ""))[-1500:] + "\n" +
                  "index.log (end):\n" + tail_lines(os.path.join(index_dir, "index.log")))
    return r, detail


def check_examples(work):
    env = base_env(os.path.join(work, "home-examples"), os.path.join(work, "tmp"))
    cmd = [sys.executable, os.path.join(TOOLS, "examples.py")]
    r = run_cmd(cmd, env, timeout=1200)
    out = (r.stdout or "") + (r.stderr or "")
    m = re.search(r"(\d+) examples: (\d+) as expected, (\d+) differ, (\d+) failed", out)
    if not m:
        return "failed", "python examples.py", "command: %s\nexit: %d\n%s" % (command_line(cmd), r.returncode, out[-3000:])
    summary = m.group(0)
    if r.returncode or int(m.group(3)) or int(m.group(4)):
        status = "differ" if int(m.group(3)) and not int(m.group(4)) else "failed"
        detail = ("command: %s\nexit: %d\nsummary: %s\noutput:\n%s\n" %
                  (command_line(cmd), r.returncode, summary, out[-6000:]) +
                  "index.log: the temporary folders of examples.py are removed; its message above holds the end of it")
        return status, summary, detail
    return "as expected", summary, ""


def check_edit(work):
    env = base_env(os.path.join(work, "home-edit"), os.path.join(work, "tmp"))
    cmd = [sys.executable, os.path.join(TOOLS, "examples.py"), "--edit"]
    r = run_cmd(cmd, env, timeout=1800)
    out = (r.stdout or "") + (r.stderr or "")
    m = re.search(r"(\d+) examples edited: (\d+) the same, (\d+) differ(?:, (\d+) failed)?", out)
    if not m:
        return "failed", "python examples.py --edit", "command: %s\nexit: %d\n%s" % (command_line(cmd), r.returncode, out[-3000:])
    summary = m.group(0)
    differ = int(m.group(3))
    failed = int(m.group(4) or 0)
    if r.returncode or differ or failed:
        status = "differ" if differ and not failed else "failed"
        detail = ("command: %s\nexit: %d\nsummary: %s\noutput:\n%s\n" %
                  (command_line(cmd), r.returncode, summary, out[-6000:]))
        return status, summary, detail
    return "as expected", summary, ""


def check_concurrent(work):
    project = os.path.join(work, "concurrent", "project")
    out = os.path.join(work, "concurrent", "index")
    env = base_env(os.path.join(work, "concurrent", "home"), os.path.join(work, "tmp"))
    fs_copy(os.path.join(EXAMPLES, "java-spring"), project, skip_expected=True)
    git_init(project, env)
    # One index makes graph.db so every one of the three measured runs has an answer to read beside it.
    r0, detail0 = index_result("setup", [PROGRAM, "index", project, out], env, out)
    if r0.returncode:
        return "failed", "3 index with callers beside", "setup index failed\n" + detail0
    question = "callers User.setName"
    want_answer = expected_answer("java-spring", question).replace("\r\n", "\n")
    stop = threading.Event()
    failures = []
    count = [0]
    lock = threading.Lock()

    def asker():
        while not stop.is_set():
            args = [PROGRAM, "callers", out, "User.setName"]
            r = run_cmd(args, env, cwd=ROOT)
            got = (r.stdout or "").replace("\r\n", "\n")
            with lock:
                if r.returncode == 0:
                    count[0] += 1
                    if got != want_answer:
                        if len(failures) < 3:
                            failures.append("asker wrong answer\ncommand: %s\nexit: 0\nexpected:\n%s\ngot:\n%s" %
                                            (command_line(args), want_answer, got))
                else:
                    if len(failures) < 3:
                        failures.append("asker failed\ncommand: %s\nexit: %d\n%s" %
                                        (command_line(args), r.returncode, ((r.stderr or "") + (r.stdout or ""))[-1000:]))
            time.sleep(0.01)

    thread = threading.Thread(target=asker, daemon=True)
    thread.start()
    details = []
    try:
        for n in range(1, 4):
            args = [PROGRAM, "index", project, out]
            r, detail = index_result("index %d" % n, args, env, out)
            if r.returncode:
                details.append("index %d failed\n%s" % (n, detail))
                break
        time.sleep(0.05)
    finally:
        stop.set()
        thread.join(timeout=15)
        if thread.is_alive() and len(failures) < 3:
            failures.append("asker did not stop within 15 s")
    if details:
        return "failed", "3 index with callers beside", "\n".join(details + failures[:3])
    if failures:
        return "failed", "3 index with callers beside", "\n".join(failures[:3])
    if count[0] == 0:
        return "failed", "3 index with callers beside", "no callers answer was seen while index ran"
    try:
        got = ex.dump(os.path.join(out, "graph.db"))
    except Exception:
        return "failed", "3 index with callers beside", traceback.format_exc()
    want = expected_graph("java-spring")
    if got != want:
        detail = ("first 20 differing lines:\n" + first_diff(want, got) + "\n" +
                  "index.log (end):\n" + tail_lines(os.path.join(out, "index.log")))
        return "differ", "3 index, %d caller answers" % count[0], detail
    return "as expected", "3 index, %d caller answers" % count[0], ""


def line_end_checks(work):
    lines = []
    for label, crlf in (("lf", False), ("crlf", True)):
        project = os.path.join(work, "endings-" + label)
        fs_copy(os.path.join(EXAMPLES, "java-method-ref"), project, skip_expected=True)
        for d, ds, fs in os.walk(project):
            for name in fs:
                path = os.path.join(d, name)
                with open(path, "rb") as f:
                    data = f.read()
                data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
                if crlf:
                    data = data.replace(b"\n", b"\r\n")
                with open(path, "wb") as f:
                    f.write(data)
        lines.append((label, project))
    env = base_env(os.path.join(work, "home-endings"), os.path.join(work, "tmp"))
    graphs = {}
    details = []
    for label, project in lines:
        git_init(project, env)
        out = os.path.join(work, "index-endings-" + label)
        args = [PROGRAM, "index", project, out]
        r, detail = index_result(label, args, env, out)
        if r.returncode:
            details.append("%s failed\n%s" % (label, detail))
        else:
            graphs[label] = ex.dump(os.path.join(out, "graph.db"))
    if details:
        return "failed", "CRLF and LF", "\n".join(details)
    if graphs.get("crlf") != graphs.get("lf"):
        return "differ", "CRLF and LF", ("first 20 differing lines:\n" + first_diff(graphs.get("lf", ""), graphs.get("crlf", "")) +
                                         "\nindex.log (end):\n" + tail_lines(os.path.join(work, "index-endings-crlf", "index.log")))
    want = expected_graph("java-method-ref")
    if graphs.get("lf") != want:
        return "differ", "CRLF and LF", ("first 20 differing lines:\n" + first_diff(want, graphs.get("lf", "")))
    return "as expected", "CRLF and LF graphs same, lines included", ""


def one_path_check(work, label, project, env):
    fs_copy(os.path.join(EXAMPLES, "java-method-ref"), project, skip_expected=True)
    git_init(project, env)
    out = os.path.join(work, "index-" + label)
    args = [PROGRAM, "index", project, out]
    r, detail = index_result(label, args, env, out)
    if r.returncode:
        return "failed", detail
    want = expected_graph("java-method-ref")
    got = ex.dump(os.path.join(out, "graph.db"))
    if got != want:
        return "differ", ("first 20 differing lines:\n" + first_diff(want, got) +
                          "\nindex.log (end):\n" + tail_lines(os.path.join(out, "index.log")))
    return "as expected", ""


def check_long_path(work):
    base = os.path.join(work, "long")
    parts = []
    while len(os.path.join(base, *parts, "project")) <= 270:
        parts.append("segment-" + "x" * 48 + "-" + str(len(parts)))
    project = os.path.join(base, *parts, "project")
    env = base_env(os.path.join(work, "long-home"), os.path.join(work, "tmp"))
    status, detail = one_path_check(work, "long", project, env)
    return status, "path %d characters" % len(project), detail


def check_unicode(work):
    base = os.path.join(work, "spaces and \u00fc")
    env = base_env(os.path.join(work, "unicode-home"), os.path.join(work, "tmp"))
    project = os.path.join(base, "project")
    out = os.path.join(base, "index")
    # Index folder also has the spaces and the umlaut in its path.
    fs_copy(os.path.join(EXAMPLES, "java-method-ref"), project, skip_expected=True)
    git_init(project, env)
    args = [PROGRAM, "index", project, out]
    r, detail = index_result("unicode", args, env, out)
    if r.returncode:
        return "failed", "spaces and umlaut", detail
    want = expected_graph("java-method-ref")
    got = ex.dump(os.path.join(out, "graph.db"))
    if got != want:
        return "differ", "spaces and umlaut", ("first 20 differing lines:\n" + first_diff(want, got) +
                                               "\nindex.log (end):\n" + tail_lines(os.path.join(out, "index.log")))
    return "as expected", "spaces and umlaut in project and index path", ""


def main():
    if not shutil.which("git"):
        print("windows: git was not found in PATH; install Git for Windows and run again")
        return 1
    if not os.path.exists(PROGRAM):
        print("windows: grafel.exe is missing beside check.cmd")
        return 1
    work = tempfile.mkdtemp(prefix="grafel-win-")
    os.makedirs(os.path.join(work, "tmp"), exist_ok=True)
    checks = [
        ("examples", lambda: check_examples(work)),
        ("examples --edit", lambda: check_edit(work)),
        ("concurrent index and callers", lambda: check_concurrent(work)),
        ("crlf", lambda: line_end_checks(work)),
        ("long path", lambda: check_long_path(work)),
        ("spaces and umlaut", lambda: check_unicode(work)),
    ]
    results = []
    for name, fn in checks:
        try:
            status, brief, detail = fn()
        except Exception:
            status, brief, detail = "failed", "", traceback.format_exc()
        results.append(status)
        line = "%s: %s" % (name, status)
        if brief:
            line += " (%s)" % brief.replace("\n", " ")
        print(line, flush=True)
        if detail and status != "as expected":
            for l in detail.rstrip().splitlines():
                print("  " + l, flush=True)
    good = sum(x == "as expected" for x in results)
    differ = sum(x == "differ" for x in results)
    failed = sum(x == "failed" for x in results)
    print("windows: %d as expected, %d differ, %d failed" % (good, differ, failed), flush=True)
    if differ == 0 and failed == 0:
        remove_tree(work)
    else:
        print("work folder kept: %s" % work, flush=True)
    return 0 if differ == 0 and failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
