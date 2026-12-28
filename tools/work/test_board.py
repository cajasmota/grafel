#!/usr/bin/env python3
"""Checks tools/work/board.py. Run: python3 tools/work/test_board.py"""
import hashlib, http.client, json, os, re, shutil, socket, sqlite3, subprocess, sys, tempfile, time
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "board.py")
T = tempfile.mkdtemp(prefix="board-test-")


def put_json(path, obj):
    with open(path, "w", encoding="utf-8") as f: json.dump(obj, f)


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def dead_pid():
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


def snapshot(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        for fn in sorted(fns):
            p = os.path.join(dp, fn); st = os.stat(p)
            out[os.path.relpath(p, root)] = (st.st_size, st.st_mtime_ns,
                                             hashlib.sha256(open(p, "rb").read()).hexdigest())
    return out


def luminance(color):
    h = color.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = [linear(c) for c in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def test_page():
    html = open(os.path.join(HERE, "board.html"), encoding="utf-8").read()
    assert "<!doctype html" in html.lower()
    ids = set(re.findall(r"\$\('([^']+)'\)", html))
    ids |= set(re.findall(r"getElementById\('([^']+)'\)", html))
    assert ids, "no ids found"
    for i in sorted(ids):
        assert re.search(r'id="' + re.escape(i) + r'"', html), "missing id " + i
    for text in ("Nothing is running", "waits for a reviewer", "parked", "free",
                 "Done today", "Done lately", "finished epics", "Find a task",
                 "Board", "Epics", "Speed", "Stuck", "Next", "Building", "Review", "Finishing"):
        assert text in html, "missing text " + text
    assert "innerHTML" not in html
    assert not re.search(r"(?:https?|wss?)://", html), "network address in page"
    low = html.lower()
    for bad in ("text-transform", "letter-spacing", "gradient", "monospace"):
        assert bad not in low, bad
    assert "scroll-snap" in html
    root = re.search(r":root\s*\{([^}]*)\}", html).group(1)
    dark_m = re.search(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*:root\s*\{([^}]*)\}", html)
    assert dark_m, "dark palette missing"
    def variables(block):
        return {k: v for k, v in re.findall(r"--([\w-]+)\s*:\s*(#[0-9A-Fa-f]{6})", block)}
    light = variables(root)
    dark = dict(light)
    dark.update(variables(dark_m.group(1)))
    pairs = [("ink", "ground"), ("ink", "column"), ("ink", "card"),
             ("quiet", "ground"), ("quiet", "column"), ("quiet", "card"),
             ("stuck", "ground"), ("stuck", "column"), ("stuck", "card"),
             ("done", "ground"), ("done", "column"), ("done", "card"),
             ("on-running", "running")]
    for name, palette in (("light", light), ("dark", dark)):
        for fg, bg in pairs:
            assert fg in palette and bg in palette, (name, fg, bg)
            ratio = contrast(palette[fg], palette[bg])
            assert ratio >= 4.5, (name, fg, bg, round(ratio, 2))


def check_finished_today(request, dbp):
    conn = sqlite3.connect(dbp)
    now = datetime.now().replace(microsecond=0)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday = today - timedelta(hours=1)
    ordn = [conn.execute("select coalesce(max(ord), 0) from item").fetchone()[0]]
    def ins(key, changed):
        ordn[0] += 1
        conn.execute("insert into item values(?,?,?,?,?,?,?,?,?,?,?,?)",
                     (key, "task", "E1", "Done " + key, "done", "{}", None, None,
                      "abcdef1234567890", now.isoformat(timespec="seconds"),
                      changed.isoformat(timespec="seconds"), ordn[0]))
    for i in range(30):
        ins("OLD%02d" % (i + 1), yesterday - timedelta(seconds=i))
    for i in range(2):
        ins("TD%02d" % (i + 1), today + timedelta(seconds=i + 1))
    conn.commit()
    st = json.loads(request("GET", "/state")[1])
    keys = [x["key"] for x in st["finished"]]
    assert len(keys) >= 25, len(keys)
    for k in ("T5", "TD01", "TD02"):
        assert k in keys, (k, keys)
    assert "OLD30" not in keys, keys
    for i in range(30):
        ins("TD%02d" % (i + 3), today + timedelta(seconds=i + 3))
    conn.commit()
    conn.close()
    st = json.loads(request("GET", "/state")[1])
    keys = [x["key"] for x in st["finished"]]
    assert len(keys) >= 33, len(keys)
    for i in range(32):
        assert "TD%02d" % (i + 1) in keys, ("TD%02d" % (i + 1), keys)
    assert "T5" in keys


def main():
    test_page()
    dbp = os.path.join(T, "backlog.db")
    c = sqlite3.connect(dbp)
    c.executescript("""
    create table item(key text primary key, level text not null, parent text, title text not null, state text not null default 'idea',
      data text not null default '{}', held_by text, until real, commit_id text, created text, changed text, ord integer);
    create table run(id integer primary key, item text, lane text, model text, machine text, started text, minutes real, result text,
      new int, cached int, out int, note text);
    """)
    ordn = [0]
    def add(key, level, parent, title, state, data=None, held_by=None, commit_id=None, changed=None):
        if changed is None: changed = datetime.now().replace(microsecond=0).isoformat()
        ordn[0] += 1
        c.execute("insert into item values(?,?,?,?,?,?,?,?,?,?,?,?)",
                  (key, level, parent, title, state, json.dumps(data or {}), held_by, None, commit_id,
                   "2026-12-28T11:00:00", changed, ordn[0]))
    add("M1", "milestone", None, "First milestone", "idea")
    add("M2", "milestone", None, "Empty milestone", "idea")
    add("E1", "epic", "M1", "Epic <script>alert(1)</script>", "idea", {"about": "About the epic", "shared": "Rules."})
    add("S1", "story", "E1", "A story", "idea")
    add("T1", "task", "E1", "Ready task", "ready",
        {"goal": "Goal one", "why": "Why one", "edges": ["a -> b"], "change": ["src/a.blood", "src/b.blood"],
         "leave": "the rest", "example": "one -> two", "test": "test", "proof": "proof"})
    add("T2", "task", "E1", "Idea task", "idea", {"goal": "g2"})
    add("T3", "task", "S1", "Taken task", "taken",
        {"goal": "g3", "why": "w3", "edges": [], "change": ["x"], "lane": "deepseek"}, held_by="deepseek")
    add("T4", "task", "S1", "Review task", "review",
        {"goal": "g4", "why": "w4", "edges": ["e -> f"], "change": ["src/c.blood"]})
    add("T5", "task", "S1", "Done task", "done", {"goal": "g5", "why": "w5"}, commit_id="1234567890abcdef")
    add("T6", "task", "E1", "Blocked task", "blocked", {"goal": "g6"})
    add("T7", "task", "E1", "Dropped task", "dropped", {"goal": "g7"})
    add("T8", "task", "S1", "Keep review", "review", {"goal": "g8"})
    add("T9", "task", "S1", "Waiting task", "ready", {"goal": "g9", "held": "waiting for a thing"})
    c.execute("insert into run values(?,?,?,?,?,?,?,?,?,?,?,?)",
              (1, "T5", "deepseek", "m", "newmac", "2026-12-28T11:50:00", 12.5, "review", 10, 20, 5, "ok"))
    c.execute("insert into run values(?,?,?,?,?,?,?,?,?,?,?,?)",
              (2, "T4", "haiku", "m", "here", "2026-12-28T12:01:00", 4.0, "failed", 3, 4, 5, "note"))
    c.execute("insert into run values(?,?,?,?,?,?,?,?,?,?,?,?)",
              (3, "T5", "reviewer", "x/deepseek-v4.1-flash", "newmac", "2026-12-28T12:10:00", 6.0, "keep", 1000000, 0, 0, None))
    c.commit(); c.close()

    cfg_path = os.path.join(T, "config.json")
    put_json(cfg_path, {"lanes": {
        "deepseek": {"host": "newmac", "side_by_side": 3, "model": "m"},
        "haiku": {"host": None, "side_by_side": 1, "model": "m"}}})
    now_dir = os.path.join(T, "now"); os.makedirs(now_dir)
    put_json(os.path.join(now_dir, "living.json"),
             {"kind": "review", "key": "T4", "machine": "here", "started": "2026-12-28T12:50:11", "pid": os.getpid()})
    put_json(os.path.join(now_dir, "dead.json"),
             {"kind": "merge", "key": "T5", "machine": "newmac", "started": "2026-12-28T12:52:00", "pid": dead_pid()})
    reviews = os.path.join(T, "reviews"); os.makedirs(reviews)
    with open(os.path.join(reviews, "T4.md"), "w", encoding="utf-8") as f: f.write("Some notes.\nVERDICT: fix the name\n")
    with open(os.path.join(reviews, "T8.md"), "w", encoding="utf-8") as f: f.write("VERDICT: keep\n")
    edits_path = os.path.join(T, "edits.jsonl")
    with open(edits_path, "w", encoding="utf-8") as f:
        f.write(json.dumps({"commit": "abc T1: title", "at": "2026-12-28 12:00",
                            "runs": {"ts function": [4.0, {"needs": 1.0}], "slow thing": 6.6}}) + "\n")
        f.write(json.dumps({"commit": "92e9aa953 T960: title", "at": "2026-12-28 12:14",
                            "runs": {"ts function": [5.4, {"needs": 1.31}], "slow thing": 7.9, "new thing": 2.1}}) + "\n")

    env = os.environ.copy(); env["GRAFEL_DEV"] = T
    port = free_port()

    def request(method, path, host=None):
        hdrs = {"Host": host} if host else {}
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=12)
        conn.request(method, path, headers=hdrs)
        r = conn.getresponse(); body = r.read()
        hs = {k.lower(): v for k, v in r.getheaders()}
        conn.close()
        return r.status, body, hs

    before = snapshot(T)
    proc = subprocess.Popen([sys.executable, BOARD, "--port", str(port)], env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        deadline = time.time() + 8
        while True:
            try:
                code, body, _ = request("GET", "/state")
                if code == 200: break
            except OSError:
                pass
            if proc.poll() is not None: raise AssertionError("board exited: " + proc.stderr.read())
            if time.time() > deadline: raise AssertionError("board did not answer")
            time.sleep(0.05)

        code, body, hs = request("GET", "/")
        assert code == 200 and "<!doctype html" in body.decode().lower(), code
        assert "innerHTML" not in body.decode() and "text/html" in hs.get("content-type", ""), hs
        assert "access-control-allow-origin" not in hs, hs

        code, body, hs = request("GET", "/state")
        assert code == 200 and "application/json" in hs.get("content-type", "") and "access-control-allow-origin" not in hs
        st = json.loads(body)
        assert st["counts"] == {"done": 1, "in_progress": 1, "remaining": 7, "ideas": 1, "total": 8, "dropped": 1}, st["counts"]
        assert st["read_at"], st

        ms = {m["key"]: m for m in st["milestones"]}
        assert ms["M2"]["started"] is False and ms["M2"]["counts"]["done"] == 0, ms["M2"]
        assert ms["M1"]["started"] is True
        assert ms["M1"]["counts"] == {"done": 1, "open": 6, "ideas": 1, "dropped": 1}, ms["M1"]
        e1 = ms["M1"]["epics"][0]
        assert e1["key"] == "E1" and "<script>" in e1["title"] and e1["about"] == "About the epic"
        assert e1["counts"] == ms["M1"]["counts"], e1["counts"]
        assert len(e1["tasks"]) == 9 and any(t["key"] == "T4" for t in e1["tasks"]), e1["tasks"]

        flight = st["in_flight"]
        mach = {m["id"]: m for m in flight["machines"]}
        assert mach["other"]["name"] == "Other Mac" and mach["other"]["slots"] == 3 and mach["other"]["busy"] == 1
        assert mach["this"]["name"] == "This Mac" and mach["this"]["slots"] == 1 and mach["this"]["busy"] == 0
        jobs = {j["key"]: j for j in flight["jobs"]}
        assert set(jobs) == {"T3", "T4"}, jobs
        assert jobs["T3"]["what"] == "building" and jobs["T3"]["machine"] == "other" and jobs["T3"]["lane"] == "deepseek"
        assert jobs["T4"]["what"] == "reviewing" and jobs["T4"]["machine"] == "this"
        assert all(j["what"] != "merging" for j in flight["jobs"]), "dead now file must be left out"

        look = st["needs_look"]
        assert [x["key"] for x in look["review"]] == ["T4"] and look["review"][0]["verdict"] == "fix the name", look
        assert [x["key"] for x in look["blocked"]] == ["T6"], look["blocked"]
        assert [x["key"] for x in look["waiting"]] == ["T9"] and look["waiting"][0]["held"] == "waiting for a thing", look["waiting"]

        bl = st["backlog"]
        keys = [x["key"] for x in bl]
        assert "T5" not in keys and "T7" not in keys
        assert keys.index("T1") < keys.index("T2") < keys.index("T3"), keys
        assert st["finished"][0]["key"] == "T5" and st["finished"][0]["commit"] == "123456789", st["finished"]
        x = st["spent"]["tasks"]["T5"]
        assert x["build"]["out"] == 5 and x["review"]["new"] == 1000000 and x["review"]["usd"] in (0.15, 0.3), x
        assert st["finished"][0]["minutes"] == 12.5, "the minutes of the build, not of the review"
        assert st["finished"][0]["minutes"] == 12.5 and st["finished"][0]["machine"] == "newmac"

        rows = {r["name"]: r for r in st["speed"]["rows"]}
        assert set(rows) == {"ts function", "slow thing", "new thing"}, rows
        assert rows["ts function"] == {"name": "ts function", "first": 4.0, "previous": 4.0, "last": 5.4, "slow": True}
        assert rows["slow thing"]["last"] == 7.9 and rows["slow thing"]["slow"] is True
        assert rows["new thing"]["previous"] is None and rows["new thing"]["first"] == 2.1
        assert st["speed"]["commit"] == "92e9aa953 T960: title" and st["speed"]["at"] == "2026-12-28 12:14"

        code, body, _ = request("GET", "/task/T4")
        assert code == 200
        d = json.loads(body)
        assert d["goal"] == "g4" and d["why"] == "w4" and d["edges"] == ["e -> f"] and d["folders"] == ["src/c.blood"]
        assert len(d["runs"]) == 1 and d["runs"][0]["result"] == "failed" and d["runs"][0]["minutes"] == 4.0
        assert "VERDICT: fix the name" in d["verdict"]
        code, body, _ = request("GET", "/task/T5")
        d = json.loads(body)
        assert d["commit"] == "1234567890abcdef" and d["runs"][0]["minutes"] == 12.5
        code, body, _ = request("GET", "/task/T1")
        d = json.loads(body)
        assert d["goal"] == "Goal one" and d["edges"] == ["a -> b"] and d["folders"] == ["src/a.blood", "src/b.blood"]
        assert d["runs"] == []

        assert request("GET", "/nope")[0] == 404
        assert request("GET", "/task/NOPE")[0] == 404
        assert request("GET", "/state", host="evil.example")[0] == 403
        assert request("GET", "/state", host="127.0.0.1")[0] == 403
        assert request("GET", "/state", host=f"127.0.0.1:{port}")[0] == 200
        assert request("GET", "/state", host=f"localhost:{port}")[0] == 200
        assert request("POST", "/state")[0] == 405
        assert request("PUT", "/task/T1")[0] == 405
        assert request("DELETE", "/")[0] == 405

        # locked database: waits up to 2 s, then returns the last state with its time
        old = json.loads(request("GET", "/state")[1])
        lk = sqlite3.connect(dbp, isolation_level=None)
        lk.execute("BEGIN EXCLUSIVE")
        try:
            t0 = time.time()
            code, body, _ = request("GET", "/state")
            took = time.time() - t0
        finally:
            lk.execute("ROLLBACK"); lk.close()
        assert code == 200
        old2 = json.loads(body)
        assert old2["read_at"] == old["read_at"], (old["read_at"], old2["read_at"])
        assert 1.0 <= took <= 6.0, took

        assert snapshot(T) == before, "the board changed files in the data folder"
        time.sleep(1.1)
        fresh = json.loads(request("GET", "/state")[1])
        assert fresh["read_at"] != old["read_at"], (old["read_at"], fresh["read_at"])

        # the port is in use: one line and exit code 1
        r = subprocess.run([sys.executable, BOARD, "--port", str(port)], env=env,
                           capture_output=True, text=True, timeout=10)
        lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
        assert r.returncode == 1 and len(lines) == 1 and str(port) in lines[0] and "127.0.0.1" in lines[0], (r.returncode, lines)

        count = {"done": 1, "in_progress": 1, "remaining": 7, "ideas": 1, "total": 8, "dropped": 1}
        cfg_bytes = open(cfg_path, "rb").read()
        os.remove(cfg_path)
        assert json.loads(request("GET", "/state")[1])["counts"] == count
        open(cfg_path, "wb").write(b"{bad json")
        assert json.loads(request("GET", "/state")[1])["counts"] == count
        open(cfg_path, "wb").write(cfg_bytes)

        shutil.move(now_dir, now_dir + ".bak")
        s = json.loads(request("GET", "/state")[1])
        assert s["counts"] == count and set(j["key"] for j in s["in_flight"]["jobs"]) == {"T3"}
        shutil.move(now_dir + ".bak", now_dir)
        bad_now = os.path.join(now_dir, "bad.json")
        open(bad_now, "w").write("not json")
        s = json.loads(request("GET", "/state")[1])
        assert set(j["key"] for j in s["in_flight"]["jobs"]) == {"T3", "T4"}
        os.remove(bad_now)

        t4_review = open(os.path.join(reviews, "T4.md"), "rb").read()
        shutil.move(reviews, reviews + ".bak")
        s = json.loads(request("GET", "/state")[1])
        assert set(x["key"] for x in s["needs_look"]["review"]) == {"T4", "T8"}
        shutil.move(reviews + ".bak", reviews)
        open(os.path.join(reviews, "T4.md"), "w").write("notes without a verdict\n")
        s = json.loads(request("GET", "/state")[1])
        assert set(x["key"] for x in s["needs_look"]["review"]) == {"T4"}
        open(os.path.join(reviews, "T4.md"), "wb").write(t4_review)

        edits_bytes = open(edits_path, "rb").read()
        shutil.move(edits_path, edits_path + ".bak")
        s = json.loads(request("GET", "/state")[1])
        assert s["speed"]["rows"] == [] and s["speed"]["at"] is None
        shutil.move(edits_path + ".bak", edits_path)
        open(edits_path, "wb").write(edits_bytes.split(b"\n")[0] + b"\n{bad line\n")
        s = json.loads(request("GET", "/state")[1])
        assert [r["name"] for r in s["speed"]["rows"]] == ["slow thing", "ts function"]
        open(edits_path, "wb").write(b"{bad line\n")
        s = json.loads(request("GET", "/state")[1])
        assert s["speed"]["rows"] == []
        open(edits_path, "wb").write(edits_bytes)

        check_finished_today(request, dbp)
    finally:
        proc.terminate()
        try: proc.wait(timeout=5)
        except subprocess.TimeoutExpired: proc.kill(); proc.wait()
    shutil.rmtree(T, ignore_errors=True)
    print("all right")


if __name__ == "__main__":
    main()
