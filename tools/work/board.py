#!/usr/bin/env python3
"""Board: the state of the work, at http://127.0.0.1:47812. Run: python3 tools/work/board.py [--port N]"""
import glob, http.server, json, os, sqlite3, sys, threading, urllib.parse
from datetime import datetime, timezone
import cost, work
PORT = 47812
HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = threading.Lock()
LAST = None
STATES = ("idea", "ready", "taken", "review", "done", "blocked", "dropped")
TEXT, JSON_T = "text/plain; charset=utf-8", "application/json; charset=utf-8"
ITEM_COLS = "key,level,parent,title,state,data,held_by,until,commit_id,created,changed,ord"
RUN_COLS = "id,item,lane,model,machine,started,minutes,result,new,cached,out,note"

def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError, UnicodeError): return default

def item_data(item):
    try:
        d = json.loads(item.get("data") or "{}")
        return d if isinstance(d, dict) else {}
    except (ValueError, TypeError): return {}

def read_db():
    path = os.path.abspath(os.path.join(work.HOME, "backlog.db"))
    c = sqlite3.connect("file:" + urllib.parse.quote(path, safe="/:") + "?mode=ro", uri=True, timeout=2.0)
    c.row_factory = sqlite3.Row
    try:
        items = [dict(r) for r in c.execute(f"select {ITEM_COLS} from item order by ord, key")]
        runs = [dict(r) for r in c.execute(f"select {RUN_COLS} from run order by id")]
    finally:
        c.close()
    return items, runs
def spent(runs):
    """Tokens and dollars of building and of reviewing; Haiku runs on a subscription and has no price."""
    out = {}
    for kind in ("build", "review"):
        R = [r for r in runs if (r.get("lane") == "reviewer") == (kind == "review")]
        usd, free = 0.0, 0
        for r in R:
            if "deepseek" not in (r.get("model") or ""): free += 1; continue
            try: when = datetime.fromisoformat(r["started"]).astimezone(timezone.utc)
            except (TypeError, ValueError): continue
            usd += cost.cost(r.get("new") or 0, r.get("cached") or 0, r.get("out") or 0, when)
        out[kind] = {"runs": len(R), "minutes": round(sum(r.get("minutes") or 0 for r in R), 1), "usd": round(usd, 4), "unpriced": free,
                     **{k: sum(r.get(k) or 0 for r in R) for k in ("new", "cached", "out")}}
    return out

def ord_key(x):
    o = x.get("ord")
    return (o if isinstance(o, (int, float)) else 0, x.get("key") or "")

def read_verdicts():
    out = {}
    for path in sorted(glob.glob(os.path.join(work.HOME, "reviews", "*.md"))):
        key = os.path.basename(path)[:-3]
        try:
            with open(path, encoding="utf-8", errors="replace") as f: text = f.read()
        except OSError: continue
        verdict = None
        for line in text.splitlines():
            s = line.strip()
            if s.upper().startswith("VERDICT:"): verdict = s.split(":", 1)[1].strip()
        out[key] = (verdict, text)
    return out

def pid_alive(pid):
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0: return False
    try: os.kill(pid, 0)
    except (ProcessLookupError, OverflowError, ValueError): return False
    except PermissionError: return True
    except OSError: return False
    return True

def read_edits():
    try:
        with open(os.path.join(work.HOME, "edits.jsonl"), encoding="utf-8", errors="replace") as f: lines = f.readlines()
    except OSError: lines = []
    hist, last = {}, None
    for line in lines:
        line = line.strip()
        if not line: continue
        try: d = json.loads(line)
        except ValueError: continue
        if not isinstance(d, dict) or not isinstance(d.get("runs"), dict): continue
        values = {}
        for name, v in d["runs"].items():
            if isinstance(v, list) and v: v = v[0]
            if isinstance(name, str): values[name] = v if isinstance(v, (int, float)) and not isinstance(v, bool) else None
        last = d
        for name, v in values.items(): hist.setdefault(name, []).append(v)
    rows, history = [], {}
    if last:
        for name in sorted(last.get("runs", {})):
            vs = hist.get(name, [])
            if vs:
                rows.append({"name": name, "first": vs[0], "previous": vs[-2] if len(vs) > 1 else None,
                             "last": vs[-1], "slow": vs[-1] is not None and vs[-1] > 5.0})
                history[name] = [v for v in vs if v is not None][-10:]
    return {"commit": last.get("commit") if last else None, "at": last.get("at") if last else None, "rows": rows,
            "history": history}

def counts_of(ts):
    n = {s: 0 for s in STATES}
    for t in ts: n[t["state"]] = n.get(t["state"], 0) + 1
    rem = sum(v for s, v in n.items() if s not in ("done", "dropped"))
    return {"done": n["done"], "open": rem - n["idea"], "ideas": n["idea"], "dropped": n["dropped"], "taken": n["taken"]}

def bar_counts(c):
    return {"done": c["done"], "open": c["open"], "ideas": c["ideas"], "dropped": c["dropped"]}
def counts_row(ac):  # overview line counts
    return {"done": ac["done"], "in_progress": ac["taken"], "remaining": ac["open"] + ac["ideas"],
            "ideas": ac["ideas"], "total": ac["done"] + ac["open"] + ac["ideas"], "dropped": ac["dropped"]}

def build_state(items, runs):
    read_at = datetime.now().isoformat(timespec="seconds")
    for i in items: i["data"] = item_data(i)
    by_key = {i["key"]: i for i in items}
    children = {}
    for i in items: children.setdefault(i.get("parent"), []).append(i)
    def descendants(key):
        out, stack = [], list(children.get(key, []))
        while stack:
            x = stack.pop(); out.append(x); stack.extend(children.get(x["key"], []))
        return out
    def epic_of(item):
        seen, x = set(), item
        while x and x.get("key") not in seen:
            if x.get("level") == "epic": return x
            seen.add(x.get("key")); x = by_key.get(x.get("parent"))
        return None
    def epic_name(item):
        ep = epic_of(item) if item else None
        return (ep["key"] if ep else None), (ep.get("title") if ep else None)
    tasks = sorted([i for i in items if i.get("level") == "task"], key=ord_key)
    counts = counts_row(counts_of(tasks))
    cf = load_json(os.path.join(work.HOME, "config.json"), {})
    lanes = cf.get("lanes") if isinstance(cf, dict) else {}
    if not isinstance(lanes, dict): lanes = {}
    def lane_host(name):
        L = lanes.get(name) if isinstance(lanes.get(name), dict) else {}
        return L.get("host") or None
    slots = {"this": 0, "other": 0}
    for L in lanes.values():
        if not isinstance(L, dict): continue
        try: n = max(0, int(L.get("side_by_side", 1)))
        except (TypeError, ValueError, OverflowError): n = 0
        slots["other" if L.get("host") else "this"] += n
    def job(what, kind, key, title, ek, et, lane, grp, host, started, pid):
        name = "Other Mac" if grp == "other" else "This Mac"
        return {"what": what, "kind": kind, "key": key, "title": title, "epic": ek, "epic_title": et,
                "lane": lane, "machine": grp, "machine_name": name, "host": host, "started": started, "pid": pid}
    jobs = []
    for t in tasks:
        if t.get("state") != "taken": continue
        lane = t.get("held_by") or t["data"].get("lane") or ""
        host = lane_host(lane); ek, et = epic_name(t)
        jobs.append(job("building", "task", t["key"], t.get("title"), ek, et, lane or None,
                        "other" if host else "this", host, t.get("changed"), None))
    for path in sorted(glob.glob(os.path.join(work.HOME, "now", "*.json"))):
        d = load_json(path, None)
        if not isinstance(d, dict): continue
        if d.get("pid") is not None and not pid_alive(d.get("pid")): continue
        kind = d.get("kind")
        what = {"review": "reviewing", "merge": "merging", "measure": "measuring",
                "correct": "correcting", "subagent": "correcting"}.get(kind, str(kind or "working"))
        key = d.get("key") or ""; it = by_key.get(key)
        ek, et = epic_name(it) if it else (None, None)
        m = d.get("machine"); grp = "this" if m in (None, "", "here") else "other"
        jobs.append(job(what, kind, key, it.get("title") if it else "", ek, et, None, grp,
                        None if grp == "this" else m, d.get("started"), d.get("pid")))
    machines = []
    for gid, name in (("other", "Other Mac"), ("this", "This Mac")):
        gj = [j for j in jobs if j["machine"] == gid]
        machines.append({"id": gid, "name": name, "busy": sum(1 for j in gj if j["what"] == "building"),
                         "slots": slots[gid], "jobs": gj})
    in_flight = {"machines": machines, "jobs": jobs, "running": len(jobs)}
    verdicts = read_verdicts()
    review, blocked, waiting = [], [], []
    for t in tasks:
        ek, et = epic_name(t)
        base = {"key": t["key"], "title": t.get("title"), "state": t.get("state"), "epic": ek, "epic_title": et}
        if t.get("state") == "review":
            v = verdicts.get(t["key"], (None, ""))[0]
            if v is None or v.strip().lower() != "keep": review.append(base | {"verdict": v})
        if t.get("state") == "blocked": blocked.append(base)
        if t.get("state") not in ("done", "dropped") and t["data"].get("held"):
            held = t["data"]["held"]
            waiting.append(base | {"held": held if isinstance(held, str) else json.dumps(held, ensure_ascii=False)})
    needs_look = {"review": review, "blocked": blocked, "waiting": waiting}
    milestones, epics = [], []
    for m in sorted([i for i in items if i.get("level") == "milestone"], key=ord_key):
        desc = descendants(m["key"]); mts = [x for x in desc if x.get("level") == "task"]
        m_epics = []
        for e in sorted([x for x in desc if x.get("level") == "epic"], key=ord_key):
            ets = sorted([x for x in descendants(e["key"]) if x.get("level") == "task"], key=ord_key)
            etasks = [{"key": x["key"], "title": x.get("title"), "state": x.get("state"), "parent": x.get("parent")} for x in ets]
            m_epics.append({"key": e["key"], "title": e.get("title"), "about": e["data"].get("about", ""),
                            "counts": bar_counts(counts_of(ets)), "tasks": etasks})
            epics.append({"key": e["key"], "title": e.get("title")})
        milestones.append({"key": m["key"], "title": m.get("title"), "started": len(mts) > 0,
                           "counts": bar_counts(counts_of(mts)), "epics": m_epics})
    prio = {"ready": 0, "idea": 1, "taken": 2, "review": 3, "blocked": 4}
    backlog = []
    for t in sorted(tasks, key=lambda x: (prio.get(x.get("state"), 9), ord_key(x))):
        if t.get("state") in ("done", "dropped"): continue
        ek, et = epic_name(t)
        backlog.append({"key": t["key"], "title": t.get("title"), "state": t.get("state"), "parent": t.get("parent"),
                        "epic": ek, "epic_title": et, "held": t["data"].get("held") or None})
    runs_by_item = {}
    for r in runs: runs_by_item.setdefault(r.get("item"), []).append(r)
    today_runs = [r for r in runs if (r.get("started") or "")[:10] == datetime.now().date().isoformat()]
    done = sorted([t for t in tasks if t.get("state") == "done"],
                  key=lambda x: (x.get("changed") or "", x["key"]), reverse=True)
    today = datetime.now().date().isoformat()
    finished = []
    for i, t in enumerate(done):
        if i >= 25 and not (t.get("changed") or "")[:10] == today: continue
        lr = ([r for r in runs_by_item.get(t["key"], []) if r.get("lane") != "reviewer"] or [None])[-1]; ek, et = epic_name(t)
        finished.append({"key": t["key"], "title": t.get("title"), "changed": t.get("changed"), "epic": ek,
                         "epic_title": et, "minutes": lr.get("minutes") if lr else None,
                         "machine": lr.get("machine") if lr else None, "lane": lr.get("lane") if lr else None,
                         "result": lr.get("result") if lr else None, "commit": (t.get("commit_id") or "")[:9] or None})
    shown = {t["key"] for t in tasks if t.get("state") in ("taken", "review", "blocked", "ready")} | {f["key"] for f in finished}
    return {"read_at": read_at, "counts": counts, "in_flight": in_flight, "needs_look": needs_look,
            "milestones": milestones, "epics": epics, "backlog": backlog, "finished": finished, "speed": read_edits(),
            "spent": {"all": spent(runs), "today": spent(today_runs), "tasks": {k: spent(v) for k, v in runs_by_item.items() if k in shown}}}

def empty_state():
    return {"read_at": None, "error": "database is unavailable",
            "counts": {"done": None, "in_progress": None, "remaining": None, "ideas": None, "total": None, "dropped": None},
            "in_flight": {"machines": [], "jobs": [], "running": 0}, "needs_look": {"review": [], "blocked": [], "waiting": []},
            "milestones": [], "epics": [], "backlog": [], "finished": [], "speed": {"commit": None, "at": None, "rows": [], "history": {}}}

def get_state():
    global LAST
    with LOCK:
        try: LAST = build_state(*read_db()); return LAST
        except sqlite3.Error: return LAST if LAST is not None else empty_state()
def task_details(key):
    try: items, runs = read_db()
    except sqlite3.Error: return None, 503
    by_key = {i["key"]: i for i in items}; it = by_key.get(key)
    if not it: return None, 404
    d = item_data(it); ep = it if it.get("level") == "epic" else None
    x, seen = it, set()
    while ep is None and x and x.get("key") not in seen:
        seen.add(x.get("key")); x = by_key.get(x.get("parent"))
        if x and x.get("level") == "epic": ep = x
    v = read_verdicts().get(key); change = d.get("change")
    folders = change if isinstance(change, list) else ([change] if change else [])
    edges = d.get("edges"); edges = edges if isinstance(edges, list) else ([] if not edges else [edges])
    return {"key": it["key"], "title": it.get("title"), "level": it.get("level"), "parent": it.get("parent"),
            "parent_title": (by_key.get(it.get("parent")) or {}).get("title"), "epic": ep["key"] if ep else None,
            "epic_title": ep.get("title") if ep else None, "state": it.get("state"), "held_by": it.get("held_by"),
            "until": it.get("until"), "commit": it.get("commit_id"), "commit_id": it.get("commit_id"),
            "created": it.get("created"), "changed": it.get("changed"), "ord": it.get("ord"),
            "goal": d.get("goal"), "why": d.get("why"), "edges": edges, "folders": folders, "change": change,
            "leave": d.get("leave"), "example": d.get("example"), "test": d.get("test"), "proof": d.get("proof"),
            "held": d.get("held"), "minutes": d.get("minutes"),
            "after": d.get("after") if isinstance(d.get("after"), list) else [], "lane": d.get("lane"), "data": d,
            "runs": [r for r in runs if r.get("item") == key], "spent": spent([r for r in runs if r.get("item") == key]), "verdict": v[1] if v else None,
            "verdict_line": v[0] if v else None}, 200
class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "board"
    def log_message(self, *a): pass
    def _host_ok(self):
        port = self.server.server_address[1]
        h = (self.headers.get("Host") or "").strip().lower()
        return h in (f"127.0.0.1:{port}", f"localhost:{port}")
    def _send(self, code, body, ctype, allow=None):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        if allow: self.send_header("Allow", allow)
        self.send_header("Cache-Control", "no-store"); self.end_headers()
        try: self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError): pass
    def _not_allowed(self):
        if not self._host_ok(): return self._send(403, "forbidden host\n", TEXT)
        return self._send(405, "method not allowed\n", TEXT, allow="GET")
    def __getattr__(self, name):
        if name.startswith("do_"): return self._not_allowed
        raise AttributeError(name)
    def do_GET(self):
        if not self._host_ok(): return self._send(403, "forbidden host\n", TEXT)
        path = urllib.parse.urlsplit(self.path).path
        if path == "/":
            try:
                with open(os.path.join(HERE, "board.html"), encoding="utf-8") as f: html = f.read()
            except OSError: return self._send(500, "board.html is missing\n", TEXT)
            return self._send(200, html, "text/html; charset=utf-8")
        if path == "/state":
            return self._send(200, json.dumps(get_state(), ensure_ascii=False), JSON_T)
        if path.startswith("/task/"):
            key = urllib.parse.unquote(path[len("/task/"):])
            if not key or "/" in key: return self._send(404, "not found\n", TEXT)
            d, code = task_details(key)
            if d is None: return self._send(code, "not found\n" if code == 404 else "database unavailable\n", TEXT)
            return self._send(200, json.dumps(d, ensure_ascii=False), JSON_T)
        return self._send(404, "not found\n", TEXT)

def main(argv):
    port = PORT
    if argv:
        if len(argv) == 2 and argv[0] == "--port":
            try: port = int(argv[1])
            except ValueError: port = -1
        else: port = -1
    if not (0 <= port <= 65535):
        print("usage: board.py [--port N]", file=sys.stderr); return 2
    try: srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as e:
        print(f"board: cannot listen on 127.0.0.1:{port}: {e.strerror or e}", file=sys.stderr); return 1
    print(f"board on 127.0.0.1:{srv.server_address[1]}", flush=True)
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
    finally: srv.server_close()
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
