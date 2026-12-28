#!/usr/bin/env python3
"""The life of a task, once, with a made-up agent that does what the title says. Run: python3 tools/work/test_work.py"""
import json, os, stat, subprocess, sys, tempfile, time
T = tempfile.mkdtemp(prefix="work-test-"); os.environ |= {"HOME": T, "GRAFEL_DEV": T + "/dev", "GIT_CONFIG_GLOBAL": "/dev/null"}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import work
AGENT = r'''#!/usr/bin/env python3
import json, os, re, sys, time
a = sys.argv; open(os.environ["HOME"] + "/calls", "a").write(" ".join(a[1:11]) + "\n")
if a[1] == "session": sys.exit()
t = a[-1]; new = "fork-%d" % time.time_ns() if "--fork" in a else "shared-1"
print(json.dumps({"type": "step_start", "sessionID": new}), flush=True)
if "Tasks follow" not in t:
    wt = re.search(r"Work only in the folder (\S+)", t)[1]
    if "sleeps" in t: time.sleep(60)
    if "solves" in t: open(wt + "/a.txt", "a").write("two\n")
    if "strays" in t: open(wt + "/a.txt", "a").write("two\n"); open(wt + "/b.txt", "w").write("x")
    if "guesses" in t: open(wt + "/a.txt", "a").write("three\n")
print(json.dumps({"type": "step_finish", "sessionID": new, "part": {"tokens": {"input": 5, "output": 1, "cache": {"read": 95}}}}))
print(json.dumps({"type": "text", "sessionID": new, "part": {"text": "done"}}))
'''
os.makedirs(T + "/.opencode/bin"); p = T + "/.opencode/bin/opencode"; open(p, "w").write(AGENT); os.chmod(p, 0o755)
tree = T + "/tree"; os.makedirs(tree); g = lambda *a: subprocess.run(["git", "-C", tree, "-c", "user.name=t", "-c", "user.email=t", *a], check=True, capture_output=True, text=True).stdout
g("init", "-q", "-b", "rewrite"); open(tree + "/a.txt", "w").write("one\n"); g("add", "-A"); g("commit", "-qm", "start")
os.makedirs(T + "/dev"); lane = lambda n: {"kind": "opencode", "model": "m", "host": None, "base": T + "/base", "side_by_side": n, "minutes": 5}
json.dump({"tree": tree, "branch": "rewrite", "author": {"name": "t", "email": "t"}, "check": "test -f a.txt", "lanes": {"x": lane(3), "y": lane(1)}}, open(T + "/dev/config.json", "w"))
task = lambda key, title, **m: {"key": key, "parent": "E1", "title": title, "goal": "a.txt has a second line", "why": "test", "change": ["a.txt"], "leave": "the rest", "example": "one -> one, two", "edges": ["empty file -> stays"], "proof": "grep -q two a.txt", "test": "none, it is a test"} | m


def refused(f, word):
    try: f()
    except work.Refused as e: assert word in str(e), e
    else: raise AssertionError(f"not refused: {word}")


state = lambda k: json.loads(work.show(k))
work.add([{"key": "M0", "level": "milestone", "title": "first"}, {"key": "E1", "level": "epic", "parent": "M0", "title": "epic", "shared": "Rules."}, task("T1", "solves"), task("T2", "strays"), task("T3", "guesses", proof=""), task("T4", "solves", after=["T1"], proof="grep -c two a.txt | grep -q 2")])
refused(lambda: work.add({"key": "T960", "title": "no parent"}), "T960: name the epic (parent); work epics shows them")
refused(lambda: work.add(task("T961", "under milestone", parent="M0")), "parent")
refused(lambda: work.add(task("T962", "under task", parent="T1")), "parent")
refused(lambda: work.ready(["T3"]), "proof is empty"); r3 = task("T3", "guesses", goal="which line?"); r3.pop("parent"); work.add(r3); assert state("T3")["parent"] == "E1"; refused(lambda: work.ready(["T3"]), "open question"); work.add(task("T3", "guesses"))
work.ready(["T1", "T2", "T3", "T4"]); refused(lambda: work.take("T4", "x"), "waits"); refused(lambda: work.finish("T1"), "is ready")
# taken once only; free again when nobody shows a sign of life
work.take("T1", "x"); refused(lambda: work.take("T1", "x"), "held by x")
with work.db() as c: c.execute("update item set until=? where key='T1'", (time.time() - 1,))
assert state("T1")["state"] == "ready"
assert work.run("T1", "x")[0] == "review", state("T1"); assert open(tree + "/a.txt").read() == "one\n"
assert work.finish("T1") == "done" and open(tree + "/a.txt").read() == "one\ntwo\n" and state("T1")["commit_id"] == g("rev-parse", "HEAD").strip()
# outside of its files, and a wrong result: twice each, then it is for the coordinator. T2 and T3 start red again:
g("reset", "-q", "--hard", "HEAD~1")
for k, w in (("T2", "outside"), ("T3", "proof fails")):
    r = work.run(k, "x"); assert r[0] == "failed" and w in r[1], r; assert state(k)["state"] == "ready"; work.run(k, "x"); assert state(k)["state"] == "blocked"
# the end of the time ends the agent and all it started
work.add(task("T5", "sleeps", minutes=0.05)); work.ready(["T5"]); t = time.time(); r = work.run("T5", "x"); assert r[0] == "failed" and "time is up" in r[1] and time.time() - t < 20, r
assert subprocess.run(["pgrep", "-f", T + "/.opencode/bin/opencode"], capture_output=True).returncode, "the agent still runs"
# `go` gives work to two lanes, also when the other one has more room; and what is left behind
work.add([task("T6", "solves", proof="grep -q two a.txt"), task("T7", "solves", lane="y")]); work.ready(["T6", "T7"]); work.back("T5", "test"); work.go()
assert state("T6")["state"] == state("T7")["state"] == "review"; assert work.finish("T6") == "done"; assert "given back" in work.finish("T7"), "a second change of the same line does not fit"
assert g("worktree", "list").count("\n") == 1 and "task/" not in g("branch", "-a") and g("status", "--porcelain") == ""
calls = open(T + "/calls").read(); assert calls.count("--fork") == calls.count("session delete fork"), calls; assert sum(l.startswith("run") and "--fork" not in l for l in calls.splitlines()) == 2, "one shared session for each lane"
o = subprocess.run([sys.executable, work.__file__, "mcp"], input="\n".join(json.dumps(x) for x in ({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "status"}})), capture_output=True, text=True).stdout.splitlines()
assert len(json.loads(o[1])["result"]["tools"]) == 6 and "first: 2 done, 3 open, 2 ideas, 0 dropped" in o[2], o
# what agents reach over HTTP: they may propose, and nothing that moves a task
import urllib.request
cf = work.config(); s = __import__("socket").socket(); s.bind(("127.0.0.1", 0)); cf["port"] = s.getsockname()[1]; s.close(); json.dump(cf, open(T + "/dev/config.json", "w"))
post = lambda **q: json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{cf['port']}/", json.dumps({"jsonrpc": "2.0", "id": 1} | q).encode())))["result"]
with work.reach([]):
    assert {t["name"] for t in post(method="tools/list")["tools"]} == {"status", "list", "show", "propose"}
    assert "P001" in str(post(method="tools/call", params={"name": "propose", "arguments": {"key": "T7", "title": "found", "why": "seen"}})) and state("P001")["state"] == "idea" and state("P001")["data"]["found_by"] == "T7"
# epics: counts through stories; a key narrows to one milestone or epic
work.add([{"key": "M1", "level": "milestone", "title": "second"},
          {"key": "E2", "level": "epic", "parent": "M1", "title": "second epic", "shared": "Rules."},
          {"key": "S1", "level": "story", "parent": "E2", "title": "a story"}])
work.add([task("T10", "done", parent="S1"), task("T11", "dropped", parent="S1"), task("T12", "idea", parent="S1"), task("T13", "ready", parent="S1")])
work.settle("T10", "done"); work.settle("T11", "dropped"); work.settle("T13", "ready")
out = work.epics()
assert "M1 second: 1 done, 1 open, 1 ideas, 1 dropped" in out, out
assert "  E2 second epic: open; 1 done, 1 open, 1 ideas, 1 dropped" in out, out
assert "M0 first:" in out, out
m1 = work.epics("M1"); assert m1.startswith("M1 second:") and "M0 " not in m1, m1
e2 = work.epics("E2"); assert "E2 second epic: open;" in e2 and "T12" in e2 and "T13" in e2 and "T10" not in e2 and "T11" not in e2, e2
assert "M1 second: 1 done, 1 open, 1 ideas, 1 dropped" in work.status()
refused(lambda: work.epics("T1"), "not a milestone or an epic")
assert "Epic: second epic. All about it." in work.ticket({"title": "x", "data": task("T14", "x", parent="S1")}, "/wt", 10, {"title": "second epic", "data": {"about": "All about it."}})
work.add({"key": "E3", "level": "epic", "parent": "M1", "title": "empty epic", "shared": "Rules."})
assert "  E3 empty epic: empty; 0 done, 0 open, 0 ideas, 0 dropped" in work.epics("M1")
# two epics with the same shared text share one warm session
warm_calls = lambda: [l for l in open(T + "/calls").read().splitlines() if l.startswith("run") and "--fork" not in l]
n = len(warm_calls()); Lz = lane(1)
with work.db() as c: e1, e2 = work.get(c, "E1"), work.get(c, "E2")
p1, p2 = work.prefix(cf, e1), work.prefix(cf, e2)
assert p1 == p2 and "# Rules for every task" in p1, p1
s1 = work.warm(Lz, "z", e1, p1); s2 = work.warm(Lz, "z", e2, p2)
assert s2 == s1 and len(warm_calls()) == n + 1, (s1, s2, warm_calls())
with work.db() as c: rows = [tuple(r) for r in c.execute("select epic, digest from warm where lane='z'")]
assert len(rows) == 1 and rows[0][0] == "all", rows
subprocess.run(["rm", "-rf", T]); print("all right")
