#!/usr/bin/env python3
"""work: the backlog of the rewrite. Hands out tasks to agents, proves them, merges them. Design: docs/plan/backlog.md.

  work add FILE.json        items, one or a list: {"key","level","parent","title",...}; a key that exists is changed
  work ready KEY...         checks the template; refuses what is not complete
  work list [STATE] | show KEY | status | epics [KEY]
  work run KEY [LANE]       one task by an agent: worktree, prompt, proof before and after, limits
  work go [N]               keeps the lanes busy with ready tasks until none is left or N were started
  work finish KEY           merges a task in review into the branch, then cleans up
  work back KEY "WHY"       gives a task back and cleans up
  work measure FILE.json    [{"milestone","machine","repo","name","value","unit"}]
  work save "MESSAGE"       commits the coordinator's own changes as the account in the settings
  work push                 export, look for private data, push the branch as the account in the settings
  work export               writes docs/plan/backlog/<epic>.md
  work mcp                  the same over stdio, for the coordinator. Agents reach a smaller one while `run` and `go` work.
"""
import contextlib, datetime, hashlib, http.server, io, json, os, re, shlex, shutil, sqlite3, subprocess, sys, threading, time
# Some examples hold files that a .gitignore of theirs names; `git add -A` leaves those out without a word.
EXAMPLES_TOO = "for d in examples support; do [ ! -d $d ] || git add -f -- $d; done"

HOME = os.environ.get("GRAFEL_DEV", os.path.expanduser("~/.grafel-dev"))
SCHEMA = """
create table if not exists item(key text primary key, level text not null, parent text, title text not null, state text not null default 'idea',
  data text not null default '{}', held_by text, until real, commit_id text, created text, changed text, ord integer);
create table if not exists run(id integer primary key, item text, lane text, model text, machine text, started text, minutes real, result text,
  new int, cached int, out int, first_new int, first_cached int, note text);
create table if not exists warm(epic text, lane text, digest text, session text, primary key(epic, lane));
create table if not exists measure(milestone text, commit_id text, day text, machine text, repo text, name text, value real, unit text);
"""
LEVELS = ["milestone", "epic", "story", "task"]
STATES = ["idea", "ready", "taken", "review", "done", "blocked", "dropped"]
LEASE = 180  # seconds a task stays taken without a sign of life
now = lambda: datetime.datetime.now().isoformat(timespec="seconds")


class Refused(Exception):
    pass


@contextlib.contextmanager
def db():
    os.makedirs(HOME, exist_ok=True)
    c = sqlite3.connect(HOME + "/backlog.db", timeout=30, isolation_level=None)
    c.row_factory = sqlite3.Row
    try:
        c.execute("pragma journal_mode=wal"); c.executescript(SCHEMA)
        c.execute("begin immediate")
        c.execute("update item set state='ready', held_by=null, until=null where state='taken' and until < ?", (time.time(),))
        yield c
        c.execute("commit")
    except BaseException:
        if c.in_transaction: c.execute("rollback")
        raise
    finally:
        c.close()


def config():
    """~/.grafel-dev/config.json: {"tree": folder of the branch, "branch": name, "check": complete check, "private_check": script,
    "prepare", "drop": run in a new working copy, and before it goes; both may be missing,
    "author": {"name", "email"}, "account": the only GitHub account to push with, "port": for the backlog of the agents,
    "lanes": {name: {"kind": "opencode"|"claude", "model", "host": ssh name or null, "base": folder there, "side_by_side", "minutes", "env"}}}"""
    with open(HOME + "/config.json", encoding="utf-8") as f: return json.load(f)


def get(c, key):
    r = c.execute("select * from item where key=?", (key,)).fetchone()
    if not r: raise Refused(f"there is no {key}")
    return dict(r) | {"data": json.loads(r["data"])}


def add(items):
    lines = []
    with db() as c:
        for x in items if isinstance(items, list) else [items]:
            x = dict(x); key, level = x.pop("key"), x.pop("level", "task")
            old = c.execute("select * from item where key=?", (key,)).fetchone()
            if old and old["state"] in ("taken", "review", "done"): raise Refused(f"{key} is {old['state']} and cannot be changed")
            if level not in LEVELS: raise Refused(f"{key}: level {level}")
            named_parent = "parent" in x
            parent = x.pop("parent", old["parent"] if old else None)
            if not old and level == "task" and not (named_parent and parent):
                raise Refused(f"{key}: name the epic (parent); work epics shows them")
            par = get(c, parent) if parent else None
            if level == "task" and par and par["level"] not in ("epic", "story"):
                raise Refused(f"{key}: a task needs an epic or a story as parent, not {parent}")
            if par and LEVELS.index(par["level"]) >= LEVELS.index(level): raise Refused(f"{key}: a {level} cannot be under {parent}")
            if not parent and level != "milestone": raise Refused(f"{key}: a {level} needs a parent")
            title = x.pop("title", old["title"] if old else None); data = (json.loads(old["data"]) if old else {}) | x
            c.execute("insert into item(key,level,parent,title,data,created,changed,ord) values(?,?,?,?,?,?,?,(select coalesce(max(ord),0)+1 from item)) "
                      "on conflict(key) do update set level=excluded.level,parent=excluded.parent,title=excluded.title,data=excluded.data,state='idea',changed=excluded.changed",
                      (key, level, parent, title, json.dumps(data, ensure_ascii=False), now(), now()))
            lines.append(f"{key} -> {parent} {par['title']}" if par else f"{key} {title}")
    print("\n".join(lines))


def epic_of(c, item):
    while item["level"] != "epic":
        if not item["parent"]: raise Refused(f"{item['key']} belongs to no epic")
        item = get(c, item["parent"])
    return item


def gaps(c, item):
    """What the template still misses."""
    d, g = item["data"], []
    if item["level"] != "task": return ["only tasks are handed out"]
    for f in ("goal", "why", "change", "leave", "example", "proof", "test"):
        if not d.get(f): g.append(f"{f} is empty")
    if len(d.get("change", [])) > 6: g.append("more than 6 files: split it")
    if len(d.get("edges", [])) > 5: g.append("more than 5 edge cases: split it")
    for f in ("goal", "leave", "test"):
        if "?" in str(d.get(f, "")): g.append(f"an open question in {f}")
    g += [f"edge case without an answer: {e}" for e in d.get("edges", []) if "->" not in e]
    g += [f"depends on {k}, which does not exist" for k in d.get("after", []) if not c.execute("select 1 from item where key=?", (k,)).fetchone()]
    try:
        if not epic_of(c, item)["data"].get("shared"): g.append("its epic has no shared text")
    except Refused as e: g.append(str(e))
    return g


def ready(keys):
    with db() as c:
        for k in keys:
            i = get(c, k); g = gaps(c, i)
            if i["state"] not in ("idea", "blocked", "ready"): g.append(f"it is {i['state']}")
            if g: raise Refused(f"{k} is not ready: " + "; ".join(g))
            c.execute("update item set state='ready', changed=? where key=?", (now(), k))


def free(c):
    done = {r[0] for r in c.execute("select key from item where state='done'")}
    return [i for r in c.execute("select key from item where state='ready' and level='task' order by ord").fetchall()
            for i in [get(c, r[0])] if set(i["data"].get("after", [])) <= done]


def take(key, lane):
    with db() as c:
        i = get(c, key)
        if i["state"] != "ready": raise Refused(f"{key} is {i['state']}" + (f", held by {i['held_by']}" if i["held_by"] else ""))
        if key not in [x["key"] for x in free(c)]: raise Refused(f"{key} waits for another task")
        c.execute("update item set state='taken', held_by=?, until=?, changed=? where key=?", (lane, time.time() + LEASE, now(), key))
        return i, epic_of(c, i)


def settle(key, state, **more):
    with db() as c:
        c.execute("update item set state=?, held_by=null, until=null, changed=?, commit_id=coalesce(?,commit_id) where key=?", (state, now(), more.get("commit"), key))


# ---- machines, worktrees

def sh(host, cmd, folder=None, minutes=5, stdin="", ok=False):
    """Runs a shell line here or on another machine, with an end after `minutes`."""
    line = f"cd {shlex.quote(folder)} && {cmd}" if folder else cmd
    # The line gets its own process group, so that at the end of the time everything it started ends too.
    end = "$t=shift; $p=fork; if(!$p){setpgrp(0,0); exec @ARGV; exit 127} $SIG{ALRM}=sub{kill 9,-$p; exit 142}; alarm $t; waitpid $p,0; exit($?>>8 || ($? ? 1 : 0))"
    line = f"perl -e '{end}' {int(minutes * 60)} bash -c {shlex.quote('export PATH=$HOME/Developer/grafel-work/bin:$HOME/.opencode/bin:/opt/homebrew/bin:$PATH; ' + line)}"
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", host, line] if host else ["bash", "-c", line], input=stdin, capture_output=True, text=True, errors="replace")
    if ok and p.returncode: raise Refused(f"{cmd.split()[0]} failed on {host or 'this machine'}: {(p.stderr or p.stdout).strip()[-400:]}")
    return p


def git(folder, *a, ok=True):
    p = subprocess.run(["git", "-C", folder, *a], capture_output=True, text=True, errors="replace")
    if ok and p.returncode: raise Refused(f"git {a[0]}: {(p.stderr or p.stdout).strip()[-400:]}")
    return p.stdout.strip()


def worktree(cf, L, key):
    """A copy of the branch for one task, on the lane's machine. Returns its folder."""
    base, host, b = L["base"], L.get("host"), f"task/{key}"; wt = f"{base}/wt/{key}"
    home = sh(host, "echo $HOME").stdout.strip(); wt, base = wt.replace("~", home), base.replace("~", home)
    drop(cf, L, key)
    git(cf["tree"], "branch", "-f", b, cf["branch"])
    if host:
        sh(host, f"test -d {base}/repo.git || git init -q --bare {base}/repo.git", ok=True)
        with SENDING: git(cf["tree"], "push", "-q", "--force", f"ssh://{host}{base}/repo.git", f"refs/heads/{b}:refs/heads/{b}")
        sh(host, f"git --git-dir={base}/repo.git worktree add -q {wt} {b}", ok=True)
    else:
        git(cf["tree"], "worktree", "add", "-q", wt, b)
    return wt


def drop(cf, L, key):
    """Removes worktree and branch of a task, on both sides."""
    host, b = L.get("host"), f"task/{key}"; home = sh(host, "echo $HOME").stdout.strip(); base = L["base"].replace("~", home); wt = f"{base}/wt/{key}"
    if cf.get("drop"): sh(host, f"test ! -d {wt} || {cf['drop']}", wt if sh(host, f"test -d {wt}").returncode == 0 else None)
    if host: sh(host, f"git --git-dir={base}/repo.git worktree remove --force {wt}; git --git-dir={base}/repo.git branch -D {b}; git --git-dir={base}/repo.git worktree prune")
    else: git(cf["tree"], "worktree", "remove", "--force", wt, ok=False)
    git(cf["tree"], "worktree", "prune"); git(cf["tree"], "branch", "-D", b, ok=False)


# ---- prompts. Fixed parts first, what changes last: docs/plan/prompt-cache.md

def prefix(cf, epic):
    parts = []
    for f in ("AGENTS.md", "docs/map.md"):
        p = os.path.join(cf["tree"], f)
        if os.path.exists(p): parts.append(open(p, encoding="utf-8").read().strip())
    return "\n\n".join(parts + [f"# Rules for every task\n\n{epic['data']['shared'].strip()}"])


def ticket(i, wt, minutes, epic=None):
    d = i["data"]; lines = lambda v: "\n".join(f"- {x}" for x in v) if isinstance(v, list) else str(v)
    t = [f"# Task: {i['title']}", f"Goal: {d['goal']}"]
    if epic and epic["data"].get("about"): t.append(f"Epic: {epic['title']}. {epic['data']['about']}")
    t += [f"Why: {d['why']}", "Change only these files:\n" + lines(d["change"]), "Leave alone: " + lines(d["leave"]), "Example:\n" + lines(d["example"])]
    if d.get("edges"): t.append("Edge cases:\n" + lines(d["edges"]))
    t += [f"Test: {d['test']}", f"Proof, must pass: `{d['proof']}`", f"Stop after {minutes} minutes and say what is missing. Do not commit.", f"Work only in the folder {wt} and run every command there. This folder was made for you alone."]
    if d.get("tried"): t.append("Tried before:\n" + lines(d["tried"]))
    return "\n\n".join(t)


def numbers(text):
    """Session, tokens and last words from the output of opencode or claude."""
    s, steps, say = None, [], ""
    for l in text.splitlines():
        try: d = json.loads(l)
        except ValueError: continue
        s = d.get("sessionID") or d.get("session_id") or s
        if d.get("type") == "step_finish": k = d["part"]["tokens"]; steps.append((k["input"], k["cache"]["read"], k["output"] + k.get("reasoning", 0)))
        if d.get("type") == "text": say = d["part"]["text"]
        if d.get("type") == "assistant" and (u := d["message"].get("usage")):
            steps = [x for x in steps if x[3:] != (d["message"]["id"],)] + [(u["input_tokens"] + u.get("cache_creation_input_tokens", 0), u.get("cache_read_input_tokens", 0), u["output_tokens"], d["message"]["id"])]
        if d.get("type") == "result": say = d.get("result") or say
        if d.get("type") == "result" and steps and "usage" in d: steps[-1] = (*steps[-1][:2], d["usage"]["output_tokens"] - sum(x[2] for x in steps[:-1]), *steps[-1][3:])  # the messages carry only a first count
    return s, steps, say


def ask(L, folder, text, minutes, session=None):
    # A lane without a warm session goes on in its own one: GPT takes the notice of a fork as an order to change nothing.
    fork = " --fork" if L.get("warm", True) else ""
    if L["kind"] == "opencode":
        cmd = f"opencode run --standalone --auto --format json -m {L['model']}" + (f" --session {session}{fork}" if session else "") + ' "$(cat)" < /dev/stdin'
    else:
        cmd = f"claude -p --model {L['model']} --output-format stream-json --verbose --dangerously-skip-permissions --no-session-persistence --strict-mcp-config --setting-sources ''"
        if config().get("port"): cmd += " --mcp-config " + shlex.quote(json.dumps({"mcpServers": {"backlog": {"type": "http", "url": f"http://127.0.0.1:{config()['port']}/"}}}))
    env = " ".join(f"{k}={shlex.quote(v)}" for k, v in L.get("env", {}).items())
    # The prompt goes through a file: opencode reads its standard input as well.
    name = "/tmp/work-prompt-" + hashlib.sha256((text + str(time.time())).encode()).hexdigest()[:12]
    sh(L.get("host"), f"cat > {name}", stdin=text, ok=True)
    cmd = cmd.replace('"$(cat)" < /dev/stdin', f'"$(cat {name})" < /dev/null') if L["kind"] == "opencode" else f"{cmd} < {name}"
    p = sh(L.get("host"), f"export {env}; {cmd}" if env else cmd, folder, minutes); sh(L.get("host"), f"rm -f {name}")
    session2, steps, say = numbers(p.stdout)
    # The provider cuts off when too many ask at once (20 for one account): the same session goes on after a pause.
    for n in range(6):
        if L["kind"] != "opencode" or (say.strip() and "returned an empty response" not in say) or p.returncode == 142: break
        time.sleep(45 * (n + 1)); go_on = f" --session {session2}" if session2 else (f" --session {session}{fork}" if session else "")
        t = "You were cut off by a limit of the provider. Go on where you were, and end with your last message." if session2 else text
        sh(L.get("host"), f"cat > {name}", stdin=t, ok=True)
        cmd = f'opencode run --standalone --auto --format json -m {L["model"]}{go_on} "$(cat {name})" < /dev/null'
        p = sh(L.get("host"), f"export {env}; {cmd}" if env else cmd, folder, minutes); sh(L.get("host"), f"rm -f {name}")
        s2, more, say = numbers(p.stdout); session2, steps = s2 or session2, steps + more
    return p, session2, steps, say


def forget(L, session):
    if session and L["kind"] == "opencode": sh(L.get("host"), f"opencode session delete {session} < /dev/null", L["base"].replace("~", "$HOME").replace("$HOME", sh(L.get("host"), "echo $HOME").stdout.strip()))


WARMING = threading.Lock()
SENDING = threading.Lock()   # two uploads at the same moment write the same pack file


def warm(L, lane, epic, text):
    """The session that has read the shared texts of an epic; tasks are branches of it."""
    if L["kind"] != "opencode" or not L.get("warm", True): return None
    digest = hashlib.sha256(text.encode()).hexdigest()
    with WARMING:
        with db() as c: r = c.execute("select * from warm where lane=? and digest=?", (lane, digest)).fetchone()
        if r: return r["session"]
        with db() as c: old = c.execute("select * from warm where lane=?", (lane,)).fetchall()
        for o in old: forget(L, o["session"])
        with db() as c: c.execute("delete from warm where lane=?", (lane,))
        folder = L["base"].replace("~", sh(L.get("host"), "echo $HOME").stdout.strip()) + "/warm"
        sh(L.get("host"), f"mkdir -p {folder}; cd {folder}; test -d .git || git init -q", ok=True)
        p, s, _, _ = ask(L, folder, text + "\n\nTasks follow. For now answer with the one word: read. Use no tool.", 3)
        if not s: raise Refused(f"no session from {lane}: {(p.stderr or p.stdout)[-300:]}")
        with db() as c: c.execute("insert or replace into warm values(?,?,?,?)", ("all", lane, digest, s))
        return s


# ---- one task, from ready to review

def allowed(path, change):
    """A library (libs/) always has its line in workspace.blood too."""
    return any(path == f or (f.endswith("/") and path.startswith(f)) for f in change) or path == "workspace.blood" and "libs/" in change


def run(key, lane):
    cf = config(); L = cf["lanes"][lane]; item, epic = take(key, lane); d = item["data"]; host = L.get("host"); minutes = min(d.get("minutes", 10), L.get("minutes", 20))
    alive = threading.Event()
    def beat():
        while not alive.wait(30):
            with db() as c: c.execute("update item set until=? where key=? and state='taken'", (time.time() + LEASE, key))
    threading.Thread(target=beat, daemon=True).start()
    t0, result, note, steps, session, early = time.time(), "failed", "", [], None, 0
    try:
        wt = worktree(cf, L, key)
        if cf.get("prepare"): sh(host, cf["prepare"], wt, 5, ok=True)
        proof = lambda: sh(host, d["proof"], wt, 15)
        if not d.get("starts_green") and proof().returncode == 0: result = "bad ticket"; raise Refused("the proof passes before the change")
        text = prefix(cf, epic); s = warm(L, lane, epic, text); body = ticket(item, wt, minutes, epic)
        if L.get("say"): body += "\n\n" + L["say"]
        # The change of the last run, whose proof failed, is not lost: the next one goes on from it.
        old = d.get("patch", "")
        if old and os.path.exists(old) and sh(host, "git apply --3way && git reset -q", wt, stdin=open(old).read()).returncode == 0:
            body += "\n\nAn earlier run was not finished: its change is in the folder already (`git diff`, `git status`). Read it first, keep what is right, and go on from there. Its proof still failed."
        elif old: sh(host, "git reset -q --hard && git clean -fdq", wt)
        p, session, steps, say = ask(L, wt, body if s else text + "\n\n" + body, minutes, s)
        if p.returncode == 142 and session: raise Refused(f"time is up after {minutes} minutes and {len(steps)} steps")
        if not steps: result = "no answer"; raise Refused(f"the agent gave nothing (exit {p.returncode}): {(p.stderr or p.stdout).strip()[-300:]}")
        status = lambda: [l[3:].strip('"') for l in sh(host, "git status --porcelain -uall", wt, ok=True).stdout.splitlines()]
        changed = status()
        # An agent that ends its turn early with a list of what is open goes on in the same session, twice at most.
        for n in range(2):
            left = minutes - (time.time() - t0) / 60
            if changed or L["kind"] != "opencode" or L.get("warm", True) or not session or left < 15: break
            body = f"Nothing is changed yet, and {left:.0f} minutes are left. Go on in {wt} and do the task now: change the files, add the example, run the proof. A slow command is no reason to stop. End only when the proof passes, or with the exact thing that makes the task impossible."
            p, session, more, say = ask(L, wt, body, left, session); steps = steps + more; changed = status()
            early = n + 1
        # What an example has to give and the list of names may always change: the coordinator reads each difference.
        outside = [f for f in changed if not allowed(f, d["change"]) and not re.match(r"(examples|support)/.+/expected/|tools/limits\.json$", f)]
        if outside: raise Refused("changed outside of the ticket: " + ", ".join(outside[:5]))
        if s and sh(host, "git status --porcelain", os.path.dirname(os.path.dirname(wt)) + "/warm").stdout.strip():
            sh(host, "git clean -fdq", os.path.dirname(os.path.dirname(wt)) + "/warm"); raise Refused("worked in the folder of the shared session")
        # An empty reply of the provider says nothing about the task: it does not count as a try.
        if not changed and "empty response" in say: result = "no answer"
        if not changed: raise Refused(f"nothing changed. It said: {say[-300:]}")
        q = proof()
        # A failed proof goes back to the same session, twice at most: most of the work is there, often only a file is missing.
        for n in range(L.get("send_back", 2)):
            left = minutes - (time.time() - t0) / 60
            if not q.returncode or L["kind"] != "opencode" or not session or left < 5: break
            part = [l for l in sh(host, "set -x; " + d["proof"], wt, 15).stderr.splitlines() if l.startswith("+ ")]
            body = f"The proof fails (exit {q.returncode}). Its last lines:\n{(q.stdout + q.stderr).strip()[-1500:] or 'nothing printed'}\nThe part that failed: `{(part or ['?'])[-1][2:][:400]}`\nGo on in {wt} until the whole proof passes: `{d['proof']}`\nExpected files of an example are written by `python3 tools/examples.py --write NAME`; read each line of them. Do not commit."
            s2, old = session, steps; p, session, more, say = ask(L, wt, body, left, session); s2 == session or forget(L, s2); steps = old + more; q = proof()
        changed = [l[3:].strip('"') for l in sh(host, "git status --porcelain -uall", wt, ok=True).stdout.splitlines()]
        outside = [f for f in changed if not allowed(f, d["change"]) and not re.match(r"(examples|support)/.+/expected/|tools/limits\.json$", f)]
        if outside: raise Refused("changed outside of the ticket: " + ", ".join(outside[:5]))
        if q.returncode: raise Refused(f"the proof fails: {(q.stdout + q.stderr).strip()[-400:]} It said: {say[-400:]}")
        who = " ".join(f"-c user.{k}={shlex.quote(v)}" for k, v in cf["author"].items())
        sh(host, f"git add -A && {EXAMPLES_TOO} && git {who} commit -q -m {shlex.quote(key + ': ' + item['title'])}", wt, ok=True)
        if host: git(cf["tree"], "fetch", "-q", f"ssh://{host}{os.path.dirname(os.path.dirname(wt))}/repo.git", f"+task/{key}:refs/task/{key}")
        else: git(cf["tree"], "update-ref", f"refs/task/{key}", f"task/{key}")
        result, note = "review", (f"[sent back {early} times after an early end] " if early else "") + say[-600:]
        # The coordinator may have taken the work from its patch in the meantime.
        with db() as c: over = get(c, key)["state"] == "done"
        if not over: settle(key, "review")
    except Exception as e:
        note = str(e) if isinstance(e, Refused) else f"{type(e).__name__}: {e}"
        with db() as c:
            bad = c.execute("select count(*) from run where item=? and result='failed'", (key,)).fetchone()[0] + (result == "failed")
            c.execute("update item set state=?, held_by=null, until=null, data=?, changed=? where key=?",
                      ("blocked" if bad >= 2 or result == "bad ticket" else "ready", json.dumps(d | ({"tried": d.get("tried", []) + [note[:400]]} if result == "failed" else {}), ensure_ascii=False), now(), key))
        if result == "failed":
            os.makedirs(HOME + "/patches", exist_ok=True)
            with contextlib.suppress(Exception):
                name = f"{HOME}/patches/{key}-{int(t0)}.patch"; text = sh(host, f"git add -A -N; {EXAMPLES_TOO}; git diff HEAD", wt).stdout
                open(name, "w").write(text)
                if text.strip():
                    with db() as c: c.execute("update item set data=json_set(data, '$.patch', ?) where key=?", (name, key))
    finally:
        alive.set(); forget(L, session)
        with contextlib.suppress(Exception): drop(cf, L, key)
        f = steps[0] if steps else (None, None)
        with db() as c: c.execute("insert into run(item,lane,model,machine,started,minutes,result,new,cached,out,first_new,first_cached,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                  (key, lane, L["model"], host or "here", datetime.datetime.fromtimestamp(t0).isoformat(timespec="seconds"), round((time.time() - t0) / 60, 2), result, sum(x[0] for x in steps), sum(x[1] for x in steps), sum(x[2] for x in steps), f[0], f[1], note))
    return result, note


def tight():
    """True when this machine has no room for one more agent: under 30% of the memory free, or more work than processors."""
    if os.getloadavg()[0] > (os.cpu_count() or 4): return True
    p = subprocess.run(["memory_pressure", "-Q"], capture_output=True, text=True) if shutil.which("memory_pressure") else None
    m = re.search(r"(\d+)%", p.stdout) if p else None
    return bool(m) and int(m[1]) < 30


def go(most=10**9):
    """Keeps every lane at its number of tasks side by side. A lane that gives no answer three times in a row rests."""
    cf = config(); started, busy, silent, lock = 0, {l: 0 for l in cf["lanes"]}, {l: 0 for l in cf["lanes"]}, threading.Lock(); threads = []
    def one(k, l):
        try: r, note = run(k, l)
        except Refused as e: r, note = "refused", str(e)
        with lock: busy[l] -= 1; silent[l] = silent[l] + 1 if r == "no answer" else 0
        print(f"{k} {l}: {r}. {note[:160]}".replace("\n", " "), flush=True)
    while True:
        cf["lanes"].update(config()["lanes"])   # a limit that is changed counts at once, without a new start
        with db() as c: F = free(c)
        with lock:
            room = [l for l, L in cf["lanes"].items() if busy.setdefault(l, 0) < L["side_by_side"] and silent.setdefault(l, 0) < 3]
            taken = {t.name for t in threads if t.is_alive()}
        F = [i for i in F if i["key"] not in taken]
        # The lane with the most room first; a task that names a lane waits for that one only.
        fit = next(((l, i["key"]) for l in sorted(room, key=lambda l: busy[l] - cf["lanes"][l]["side_by_side"]) for i in F if i["data"].get("lane") in (None, l)), None)
        if started < most and fit and not cf["lanes"][fit[0]].get("host") and busy[fit[0]] and tight():
            time.sleep(20); continue
        if started < most and fit:
            with lock: busy[fit[0]] += 1
            t = threading.Thread(target=one, args=(fit[1], fit[0]), name=fit[1]); threads.append(t); t.start(); started += 1; continue
        if not any(t.is_alive() for t in threads) and (started >= most or not fit): return
        time.sleep(1)


def finish(key):
    """Merges a task in review: the branch goes into it first, then proof and complete check, then the branch moves."""
    cf = config(); T, B = cf["tree"], cf["branch"]
    with db() as c: i = get(c, key)
    if i["state"] != "review": raise Refused(f"{key} is {i['state']}")
    if git(T, "status", "--porcelain"): raise Refused("the branch folder has changes that belong to no task")
    before = git(T, "rev-parse", "HEAD")
    author = [x for k, v in cf["author"].items() for x in ("-c", f"user.{k}={v}")]
    if subprocess.run(["git", "-C", T, *author, "cherry-pick", f"refs/task/{key}"], capture_output=True).returncode:
        # Two tasks changed the result of the same example: the results are written again by the merged program, and shown.
        clash = git(T, "diff", "--name-only", "--diff-filter=U").splitlines(); names = sorted({m[1] for f in clash if (m := re.match(r"examples/(.+)/expected/", f))})
        if not names or any("/expected/" not in f for f in clash) or not cf.get("rewrite"): git(T, "cherry-pick", "--abort", ok=False); return back(key, "does not fit the branch any more: " + ", ".join(clash[:4]))
        git(T, "checkout", "--ours", "--", *clash); p = sh(None, cf["rewrite"] + " " + " ".join(names), T, 5)
        if p.returncode: git(T, "cherry-pick", "--abort", ok=False); return back(key, f"the results cannot be written again: {(p.stdout + p.stderr)[-300:]}")
        git(T, "add", "-A"); git(T, *author, "-c", "core.editor=true", "cherry-pick", "--continue"); print("written again:", ", ".join(names))
    for name, cmd in (("proof", i["data"]["proof"]), ("check", cf["check"]), ("private data", cf.get("private_check", "true"))):
        p = sh(None, cmd, T, 10)
        if p.returncode: git(T, "reset", "-q", "--hard", before); git(T, "clean", "-fdq"); return back(key, f"{name} fails after the merge: {(p.stdout + p.stderr).strip()[-300:]}")
    git(T, "update-ref", "-d", f"refs/task/{key}"); settle(key, "done", commit=git(T, "rev-parse", "HEAD")); return "done"


def back(key, why):
    cf = config()
    with db() as c:
        i = get(c, key)
        if i["state"] in ("done", "dropped"): raise Refused(f"{key} is {i['state']}")
        c.execute("update item set state='idea', held_by=null, until=null, data=?, changed=? where key=?", (json.dumps(i["data"] | {"tried": i["data"].get("tried", []) + [why[:400]]}, ensure_ascii=False), now(), key))
    git(cf["tree"], "update-ref", "-d", f"refs/task/{key}", ok=False); return f"given back: {why}"


# ---- looking at it

def task_states(c, key):
    return [r[0] for r in c.execute("with recursive k(key) as (select ? union select item.key from item join k on item.parent=k.key) select state from k join item using(key) where level='task'", (key,))]


def count_states(states):
    done, ideas, dropped = states.count("done"), states.count("idea"), states.count("dropped")
    return done, len(states) - done - ideas - dropped, ideas, dropped


def count_text(n):
    return f"{n[0]} done, {n[1]} open, {n[2]} ideas, {n[3]} dropped"


def status():
    out = []
    with db() as c:
        for m in c.execute("select * from item where level='milestone' order by ord").fetchall():
            n = count_states(task_states(c, m["key"]))
            out.append(f"{m['key']} {m['title']}: " + (count_text(n) if sum(n) else "no tasks yet"))
        for r in c.execute("select key,held_by,until from item where state='taken'"): out.append(f"  taken: {r['key']} by {r['held_by']}")
        for r in c.execute("select lane,count(*) n,sum(result in ('review','keep','back')) good,avg(minutes) m,sum(new) new,sum(cached) cached,sum(out) o from run group by lane"):
            line = f"  {r['lane']}: {r['n']} runs, {r['good']} passed, {r['m']:.1f} min each, tokens new {r['new']:,} cached {r['cached']:,} out {r['o']:,}"
            import cost
            total, priced = 0.0, False
            for q in c.execute("select model,started,new,cached,out from run where lane=?", (r["lane"],)):
                if (q["model"] or "").split("/")[-1].startswith("deepseek-v4.1-flash"):
                    when = datetime.datetime.fromisoformat(q["started"]).astimezone(datetime.timezone.utc)
                    total += cost.cost(q["new"] or 0, q["cached"] or 0, q["out"] or 0, when); priced = True
            if priced: line += f", ${total:.2f}"
            out.append(line)
    try:
        cf = config(); known = {r[0] for r in sqlite3.connect(HOME + "/backlog.db").execute("select commit_id from item where commit_id is not null")}
        lost = [l for l in git(cf["tree"], "log", "--format=%H %s", "--grep", "^[A-Z][A-Z0-9.-]*: ", f"origin/main..{cf['branch']}", ok=False).splitlines() if l.split()[0] not in known]
        out += [f"  commit without a task: {l[:100]}" for l in lost]
    except (OSError, sqlite3.Error): pass
    return "\n".join(out) or "empty"


def epics(key=None):
    out = []
    with db() as c:
        def milestone_line(m):
            n = count_states(task_states(c, m["key"]))
            return f"{m['key']} {m['title']}: " + (count_text(n) if sum(n) else "no tasks yet")
        def epic_line(e):
            n = count_states(task_states(c, e["key"]))
            state = "empty" if not sum(n) else ("open" if n[1] + n[2] else "done")
            return f"  {e['key']} {e['title']}: {state}; {count_text(n)}"
        def under(parent):
            return [epic_line(e) for e in c.execute("select * from item where level='epic' and parent=? order by ord", (parent,)).fetchall()]
        if key:
            i = get(c, key)
            if i["level"] == "milestone":
                out.append(milestone_line(i)); out.extend(under(key))
            elif i["level"] == "epic":
                out.append(epic_line(i))
                rows = c.execute("with recursive k(key) as (select ? union select item.key from item join k on item.parent=k.key) select item.* from k join item using(key) where level='task' and state not in ('done','dropped') order by ord", (key,)).fetchall()
                out.extend(f"    {r['key']} {r['state']} {r['title']}" for r in rows)
            else:
                raise Refused(f"{key} is not a milestone or an epic")
        else:
            for m in c.execute("select * from item where level='milestone' order by ord").fetchall():
                out.append(milestone_line(m)); out.extend(under(m["key"]))
    return "\n".join(out) or "empty"


def listing(state=None):
    with db() as c: return "\n".join(f"{r['key']:12} {r['level']:9} {r['state']:8} {r['title']}" for r in c.execute("select * from item where ? is null or state=? order by ord", (state, state)))


def show(key):
    with db() as c:
        i = get(c, key); R = [dict(r) for r in c.execute("select lane,started,minutes,result,new,cached,out,note from run where item=?", (key,))]
        return json.dumps(i | {"gaps": gaps(c, i) if i["level"] == "task" else [], "runs": R}, indent=1, ensure_ascii=False)


def measure(rows):
    cf = config(); h = git(cf["tree"], "rev-parse", "--short", "HEAD")
    with db() as c: c.executemany("insert into measure values(?,?,?,?,?,?,?,?)", [(r["milestone"], r.get("commit", h), r.get("day", now()[:10]), r["machine"], r["repo"], r["name"], r["value"], r["unit"]) for r in rows])


def export():
    cf = config(); d = cf["tree"] + "/docs/plan/backlog"; os.makedirs(d, exist_ok=True)
    with db() as c:
        for e in c.execute("select * from item where level='epic' order by ord").fetchall():
            kin = c.execute("with recursive k(key) as (select ? union select item.key from item join k on item.parent=k.key) select item.* from k join item using(key) order by ord", (e["key"],)).fetchall()
            with open(f"{d}/{e['key']}.md", "w", encoding="utf-8") as f:
                f.write(f"# {e['key']} {e['title']}\n\nWritten by `work export`; not for editing.\n\n{json.loads(e['data']).get('shared', '')}\n\n| Key | | State | Title | Goal |\n|---|---|---|---|---|\n")
                for r in kin[1:]:
                    goal = str(json.loads(r["data"]).get("goal", "")).replace("\n", " ")
                    f.write(f"| {r['key']} | {r['level']} | {'open' if r['state'] == 'taken' else r['state']} | {r['title']} | {goal} |\n")


def save(message, allowed=("docs/", "tools/")):
    """Refuses files that nobody named: a commit once took another task's files with it. A merge names "."."""
    cf = config(); T = cf["tree"]; names = [n for n in (git(T, "diff", "--name-only", "HEAD") + "\n" + git(T, "ls-files", "-o", "--exclude-standard")).split("\n") if n]
    odd = [n for n in names if "." not in allowed and not any(n == a or a.endswith("/") and n.startswith(a) for a in allowed)]
    if odd: raise Refused(f"files that were not named: {', '.join(odd[:8])}{' ..' if len(odd) > 8 else ''}")
    big = [n for n in names if os.path.isfile(os.path.join(T, n)) and os.path.getsize(os.path.join(T, n)) > 500000 and git(T, "ls-files", n) == "" and "/sqlite3." not in n]
    if big: raise Refused(f"large new files: {', '.join(big[:5])}")
    texts = all(n.endswith(".md") and not n.startswith(("examples/", "support/")) for n in names)  # no test reads them
    p = sh(None, "python3 tools/limits.py" if texts else cf["check"], T, 10)
    if p.returncode: raise Refused(f"the check fails: {(p.stdout + p.stderr).strip()[-300:]}")
    git(T, "add", "-A"); sh(None, EXAMPLES_TOO, T); git(T, *[x for k, v in cf["author"].items() for x in ("-c", f"user.{k}={v}")], "commit", "-q", "-m", message); return git(T, "log", "-1", "--format=%h %s")


def push():
    """Never with the account that happens to be active: the token of the named one is asked for by name."""
    cf = config(); T = cf["tree"]; export()
    if git(T, "status", "--porcelain", "--", "docs/plan/backlog"):
        git(T, "add", "docs/plan/backlog"); git(T, *[x for k, v in cf["author"].items() for x in ("-c", f"user.{k}={v}")], "commit", "-qm", "Backlog")
    if git(T, "status", "--porcelain"): raise Refused("the branch folder has changes that belong to no task")
    p = sh(None, cf.get("private_check", "true"), T, 10)
    if p.returncode: raise Refused(f"private data: {p.stdout[-300:]}")
    who = shlex.quote(cf["account"]); helper = f"!f() {{ echo username={who}; echo password=$(gh auth token -u {who}); }}; f"
    git(T, "-c", "credential.helper=", "-c", f"credential.helper={helper}", "push", "-q", "origin", cf["branch"]); return "pushed as " + cf["account"]


def add_quiet(items):
    with contextlib.redirect_stdout(io.StringIO()): add(items)
    return "added"


TOOLS = {"status": ("State of all milestones, tasks in work, tokens for each lane.", {}, lambda a: status()),
         "list": ("Items, all or of one state: " + ", ".join(STATES), {"state": "string"}, lambda a: listing(a.get("state"))),
         "show": ("One item with its runs and what its template misses.", {"key": "string"}, lambda a: show(a["key"])),
         "add": ("Adds or changes items. A task needs: key, parent, title, goal, why, change[], leave, example, edges['case -> answer'], proof, test, after[].", {"items": "array"}, lambda a: add_quiet(a["items"])),
         "ready": ("Marks tasks as ready, or says what is missing.", {"keys": "array"}, lambda a: ready(a["keys"]) or "ready"),
         "finish": ("Merges a task in review after proof and complete check.", {"key": "string"}, lambda a: finish(a["key"]))}


def propose(key, title, why):
    """What an agent found beside its task. It becomes an idea under the same story; only the coordinator makes a task of it."""
    with db() as c:
        story = get(c, key)["parent"]; n = c.execute("select count(*) from item where key like 'P%'").fetchone()[0] + 1
    add({"key": f"P{n:03}", "parent": story, "title": title[:120], "why": why[:2000], "found_by": key}); return f"noted as P{n:03}; go on with your own task"


# Agents see the backlog and may add to it. Taking, proving and merging stay with the runner.
WORKER = {n: TOOLS[n] for n in ("status", "list", "show")} | {
    "propose": ("Notes something that should be done and is not part of your task. Do not do it yourself. key: your own task.", {"key": "string", "title": "string", "why": "string"}, lambda a: propose(a["key"], a["title"], a["why"]))}


def answer(q, tools):
    """The reply to one MCP message, or None when none is due."""
    m, i = q.get("method"), q.get("id")
    if i is None: return None
    if m == "initialize": r = {"protocolVersion": q["params"].get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "backlog", "version": "1"}}
    elif m == "tools/list": r = {"tools": [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": {k: {"type": t} | ({"items": {}} if t == "array" else {}) for k, t in p.items()}, "required": [k for k in p if k != "state"]}} for n, (d, p, _) in tools.items()]}
    elif m == "tools/call":
        try: r = {"content": [{"type": "text", "text": str(tools[q["params"]["name"]][2](q["params"].get("arguments", {})))}]}
        except Exception as e: r = {"content": [{"type": "text", "text": f"{type(e).__name__}: {e}"}], "isError": True}
    elif m == "ping": r = {}
    else: return {"jsonrpc": "2.0", "id": i, "error": {"code": -32601, "message": f"no {m}"}}
    return {"jsonrpc": "2.0", "id": i, "result": r}


def mcp():
    for l in sys.stdin:
        if (a := answer(json.loads(l), TOOLS)): print(json.dumps(a, ensure_ascii=False), flush=True)


class Http(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        a = answer(json.loads(self.rfile.read(int(self.headers["Content-Length"]))), WORKER); b = json.dumps(a).encode() if a else b""
        self.send_response(200 if a else 202); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self.send_error(405)
    def log_message(self, *a): pass


@contextlib.contextmanager
def reach(lanes):
    """The backlog for agents, here and through SSH on the other machines, as long as the runner lives. No port is open to the network."""
    port = config().get("port")
    if not port: yield; return
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Http); threading.Thread(target=server.serve_forever, daemon=True).start()
    tunnels = [subprocess.Popen(["ssh", "-N", "-o", "BatchMode=yes", "-o", "ExitOnForwardFailure=yes", "-o", "ServerAliveInterval=15", "-R", f"127.0.0.1:{port}:127.0.0.1:{port}", h]) for h in {L["host"] for L in lanes if L.get("host")}]
    try:
        for h in {L["host"] for L in lanes if L.get("host")}: sh(h, f"for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null http://127.0.0.1:{port}/ && exit 0; sleep 1; done; exit 1", ok=True)
        yield
    finally:
        for t in tunnels: t.terminate(); t.wait()
        server.shutdown(); server.server_close()


def main(a):
    load = lambda p: json.load(sys.stdin if p == "-" else open(p, encoding="utf-8"))
    match a:
        case ["add", p]: add(load(p))
        case ["ready", *k] if k: ready(k)
        case ["list", *s]: print(listing(*s[:1]))
        case ["show", k]: print(show(k))
        case ["status"]: print(status())
        case ["epics", *k]: print(epics(*k[:1]))
        case ["run", k, *l]: 
            l = l[0] if l else next(iter(config()["lanes"]))
            with reach([config()["lanes"][l]]): r = run(k, l)
            print(*r, sep="\n"); return r[0] != "review"
        case ["go", *n]:
            with reach(config()["lanes"].values()): go(*map(int, n[:1]))
        case ["finish", k]: r = finish(k); print(r); return r != "done"
        case ["back", k, why]: print(back(k, why))
        case ["measure", p]: measure(load(p))
        case ["export"]: export()
        case ["save", m, *files]: print(save(m, files or ("docs/", "tools/")))
        case ["push"]: print(push())
        case ["mcp"]: mcp()
        case _: print(__doc__); return 2


if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Refused as e: print(f"work: {e}", file=sys.stderr); sys.exit(1)
