#!/usr/bin/env python3
"""Kills `grafel index` at points over its run, then checks that a user can still read the index.

  tools/crash.py [--points 40] [--self-test]

Each job works in its own copy of an example, with its own GRAFEL_HOME. After a SIGKILL a plain `grafel find` must
answer as the old or the new index, or say there is no index; the next `grafel index` must give a fresh graph.
A fault exits 1, unless it is named in KNOWN: then it prints `known: ...` and exits 0.
"""
import argparse, concurrent.futures, dataclasses, difflib, glob, os, re, shutil, signal, subprocess, sys, tempfile, threading, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import examples as ex

KNOWN: dict = {}  # fault name -> why it is accepted; empty, so every fault exits 1
EXAMPLES = [("multi", "orders/order.py", "Order.total"), ("data/sql", "app/service.py", "load")]
WORKERS = 3  # the user's machine must stay responsive; never more than 4
BUDGET = 55.0  # seconds; jobs not started by then are left out
BROKEN = re.compile(r"sqlite error|database disk image|file is not a database|malformed|unable to open database|corrupt", re.I)


@dataclasses.dataclass
class Config:
    display: str; rel: str; question: str; slug: str; template: str; edited: bytes


@dataclasses.dataclass
class Measure:
    fresh_s: float; edit_s: float; old_answer: str; new_answer: str; fresh_dump: str; new_dump: str


def make_env(home):
    os.makedirs(home, exist_ok=True)
    return {**os.environ, "GRAFEL_GRAMMARS": ex.GRAMMARS, "GRAFEL_WORLD_FROM": "0", "GRAFEL_HOME": home, "HOME": home, "GIT_CONFIG_GLOBAL": os.devnull}


def kill_group(proc):
    # Only our own process group: a grafel that the script did not start is never touched.
    try: os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError: pass


def run_cmd(cmd, cwd, env, timeout):
    """Runs cmd to its end, or kills its group after timeout seconds. Returns (exit code, output, timed out)."""
    proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        out, _ = proc.communicate(timeout=timeout)
        return proc.returncode, out.decode("utf-8", "replace"), False
    except subprocess.TimeoutExpired:
        kill_group(proc)
        try: out, _ = proc.communicate(timeout=5)
        except subprocess.TimeoutExpired: out = b""
        return proc.returncode, out.decode("utf-8", "replace"), True


def kill_after(cmd, cwd, env, delay, outfile):
    """Starts cmd and SIGKILLs its group after delay seconds. Returns (killed, exit code)."""
    with open(outfile, "wb") as f:
        proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        try: return False, proc.wait(timeout=delay)
        except subprocess.TimeoutExpired:
            kill_group(proc)
            return True, proc.wait()


def graph_db(home):
    found = glob.glob(f"{home}/repos/*/graph.db")
    if len(found) != 1: raise RuntimeError(f"expected one index under {home}, found {found}")
    return found[0]


def timed_index(root, env):
    t = time.monotonic()
    rc, out, timed_out = run_cmd([ex.PROGRAM, "index", root], root, env, 120)
    if rc != 0 or timed_out: raise RuntimeError(f"grafel index of {root} failed ({rc}): {out[-800:]}")
    return time.monotonic() - t


def find(root, env, name, timeout, as_is=False):
    """A plain find brings the index up to date first, and makes a damaged one again; --as-is shows what lies there."""
    return run_cmd([ex.PROGRAM, "find", *(["--as-is"] if as_is else []), name], root, env, timeout)


def answer(root, env, name):
    rc, out, timed_out = find(root, env, name, 30)
    if rc != 0 or timed_out: raise RuntimeError(f"find {name} failed ({rc}): {out[-800:]}")
    return out


def new_job(cfg, work, uid):
    base = f"{work}/jobs/{uid}"
    shutil.copytree(cfg.template, f"{base}/p")
    return f"{base}/p", base


def measure(cfg, work):
    root, base = new_job(cfg, work, f"{cfg.slug}-measure")
    env = {name: make_env(f"{base}/{name}") for name in ("old", "fresh", "new")}
    timed_index(root, env["old"])
    old_answer = answer(root, env["old"], cfg.question)
    fresh_s = timed_index(root, env["fresh"])
    fresh_dump = ex.dump(graph_db(env["fresh"]["GRAFEL_HOME"]))
    if answer(root, env["fresh"], cfg.question) != old_answer: raise RuntimeError(f"{cfg.display}: fresh index answered differently")
    with open(f"{root}/{cfg.rel}", "wb") as f: f.write(cfg.edited)
    timed_index(root, env["new"])
    new_dump = ex.dump(graph_db(env["new"]["GRAFEL_HOME"]))
    new_answer = answer(root, env["new"], cfg.question)
    edit_s = timed_index(root, env["old"])  # the old index brought up to the edited sources
    shutil.rmtree(base, ignore_errors=True)
    return Measure(fresh_s, edit_s, old_answer, new_answer, fresh_dump, new_dump)


def trial(cfg, m, scen, point, count, uid, work, damage=False):
    root, base = new_job(cfg, work, uid)
    env = make_env(f"{base}/home")
    if scen == "edit":
        timed_index(root, env)  # the good index that the edit starts from
        with open(f"{root}/{cfg.rel}", "wb") as f: f.write(cfg.edited)
    delay = (m.fresh_s if scen == "fresh" else m.edit_s) * (point + 0.5) / count
    killed, _ = kill_after([ex.PROGRAM, "index", root], root, env, delay, f"{base}/kill.out")
    if damage:
        with open(graph_db(env["GRAFEL_HOME"]), "r+b") as f: f.write(bytes(4096))
    faults, detail = [], []
    frc, fout, ftimeout = find(root, env, cfg.question, 10, as_is=damage or point % 2 == 1)
    if ftimeout: faults.append("find did not end within 10 s")
    elif frc == 0:
        wanted = [m.old_answer] if scen == "fresh" else [m.old_answer, m.new_answer]
        if fout not in wanted:
            faults.append("find answered neither the old nor the new index")
            detail.append(f"find got:\n{fout}")
    elif frc in (3, 4):
        if not re.search(r"no index|first index", fout, re.I): faults.append(f"find exited {frc} without saying there is no index")
    else: faults.append(f"find exited {frc}")
    if BROKEN.search(fout): faults.append("find printed a broken-database message")
    irc, iout, itimeout = run_cmd([ex.PROGRAM, "index", root], root, env, 15)
    if itimeout: faults.append("the next index did not end within 15 s")
    elif irc != 0:
        faults.append(f"the next index exited {irc}")
        detail.append(iout[-1500:])
    else:
        want = m.fresh_dump if scen == "fresh" else m.new_dump
        try: got = ex.dump(graph_db(env["GRAFEL_HOME"]))
        except Exception as e: faults.append(f"graph.db could not be read: {e!r}")
        else:
            if got != want:
                faults.append("the next index did not give the graph of a fresh index")
                detail.append("".join(list(difflib.unified_diff(want.splitlines(True), got.splitlines(True), "fresh", "after kill", n=0))[:30]))
    shutil.rmtree(base, ignore_errors=True)
    tag = f"{cfg.display} {scen} point {point + 1}/{count} ({'killed' if killed else 'ended before the kill'})"
    return {"killed": killed, "tag": tag, "faults": faults, "detail": "\n".join([tag] + detail) if faults else ""}


def report(results):
    unknown = 0
    for r in results:
        for f in r["faults"]:
            print(f"known: {r['tag']}: {f}" if f in KNOWN else f"FAULT: {r['tag']}: {f}")
            unknown += f not in KNOWN
        if r["detail"]: print(r["detail"])
    return unknown


def make_config(i, display, rel, question, work):
    src = ex.project(display)
    template = f"{work}/templates/{i}"
    shutil.copytree(src, template, ignore=lambda d, names: ["expected"] if d == src else [])
    git = ["git", "-c", "user.name=t", "-c", "user.email=t"]
    for args in (["git", "init", "-q"], [*git, "add", "-Af"], [*git, "commit", "-qm", "x"]):
        subprocess.run(args, cwd=template, env=make_env(f"{work}/git-home"), check=True, capture_output=True)
    with open(f"{template}/{rel}", "rb") as f: orig = f.read()
    edited = ex.add_comment("", rel).lstrip("\n").encode("utf-8") + orig
    return Config(display, rel, question, display.replace("/", "-"), template, edited)


def main(argv):
    start = time.monotonic()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--points", type=int, default=40, help="kill points over each run; each point is one fresh and one edit kill (default 40)")
    ap.add_argument("--self-test", action="store_true", help="damage graph.db after an edit kill; exits 0 only if that is reported")
    args = ap.parse_args(argv)
    if args.points < 1: ap.error("--points must be at least 1")
    work = tempfile.mkdtemp(prefix="grafel-crash-")
    try:
        cfgs = [make_config(i, *e, work) for i, e in enumerate(EXAMPLES)]
        ms = [measure(c, work) for c in cfgs]
        if args.self_test:
            r = trial(cfgs[0], ms[0], "edit", 0, 1, "self-test", work, damage=True)
            # The damage has to be seen as it is, and be repaired by the next index run.
            if not any(f.startswith("find") for f in r["faults"]) or any("next index" in f for f in r["faults"]):
                print("self-test: the damage was NOT reported")
                return 1
            report([r])
            print("self-test: the damage was reported")
            return 0
        n = len(cfgs)
        counts = [args.points // n + (1 if i < args.points % n else 0) for i in range(n)]
        todo = [(uid, i, p, scen) for uid, (p, i, scen) in enumerate(
            (p, i, scen) for p in range(max(counts)) for i in range(n) if p < counts[i] for scen in ("fresh", "edit"))]
        lock, results = threading.Lock(), []

        def worker():
            while True:
                with lock:
                    if not todo or time.monotonic() - start > BUDGET: return
                    uid, i, p, scen = todo.pop(0)
                r = trial(cfgs[i], ms[i], scen, p, counts[i], str(uid), work)
                with lock: results.append(r)

        with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
            for f in [pool.submit(worker) for _ in range(WORKERS)]: f.result()
        unknown = report(results)
        bad = sum(1 for r in results if r["faults"])
        killed = sum(r["killed"] for r in results)
        left = f"; {len(todo)} left out at {BUDGET:.0f} s" if todo else ""
        print(f"{len(results)} kills ({killed} in the middle of the run): {len(results) - bad} fine, {bad} faults; {time.monotonic() - start:.1f} s{left}")
        return 1 if unknown else 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
