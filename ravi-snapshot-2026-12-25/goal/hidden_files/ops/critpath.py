#!/usr/bin/env python3
"""Decomposition metrics for the dashboard (Hadi, Dec 23 2026 22:59: does the 15-minute report
analyse task decomposition for effectiveness, smooth progress without backlogs, faster delivery?).

Every number comes from evidence: critical-path.json names evidence files (birth = start,
mtime = finish), history.jsonl process samples, workers.json, deliverable files on disk.

    python3 critpath.py            # metrics since the last dashboard run, printed as JSON
    python3 critpath.py --since-request   # whole window since Hadi asked for this delivery (backfill)

Six rules (also in README.md). Each broken rule becomes a DO NOW order.
 1 Critical path idle: a ready critical-path block (all real inputs done) is not running and
   no critical-path block is running  -> DO NOW start it.
   1b Granularity: a plan block on the critical path running longer than max_block_min that
   bundles 3+ outputs -> DO NOW split it into named blocks with their own estimate.
 2 Render slot: minutes the slot ran non-render work while a ready render waited -> DO NOW
   start that render next; diagnose the other work outside the slot.
 3 Gates: a block whose real inputs are done waits only on ordering ("after") -> DO NOW start it.
 4 Rework: a unit re-rendered since the last delivery to Hadi, or a block attempted 3+ times
   -> DO NOW deliver what exists / stop and find the cause before attempt N+1.
 5 Delivery gap: a finished unit file on disk newer than the last delivery to Hadi for more than
   15 min -> DO NOW send it to Hadi with the joined film from Unit 1.
 6 Side work: worker-minutes off the critical path while the critical path sat idle -> DO NOW
   give the slot to the critical path first.
"""
import glob, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import focus as _focus   # orders respect the current focus (H121); metric lines stay historical

OPS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/workspace/projects/section-zero-blender")
SAMPLE_S = 900          # history.jsonl: one sample per 15-minute run
CUT = None              # replay: evidence newer than this time is treated as not there yet


def _p(path):
    if path.startswith("~") or path.startswith("/"):
        return os.path.expanduser(path)
    return os.path.join(ROOT, path)


def birth(path):
    p = _p(path)
    if not os.path.exists(p):
        return None
    try:
        b = int(subprocess.run(["stat", "-c", "%W", p], capture_output=True, text=True).stdout.strip() or 0)
    except Exception:
        b = 0
    b = b if b > 0 else int(os.stat(p).st_mtime)
    return None if CUT and b > CUT else b


def mtime(path):
    p = _p(path)
    if not os.path.exists(p):
        return None
    m = int(os.stat(p).st_mtime)
    if CUT and m > CUT:
        return None if birth(path) is None else CUT   # existed, still being written at CUT
    return m


def proc_running(sub):
    if CUT:
        return False
    try:
        out = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout
    except Exception:
        return False
    return any(sub in l and "grep" not in l and "critpath" not in l for l in out.splitlines())


def requested_at(cp):
    """When Hadi asked for this delivery; evidence older than this is stale."""
    return max(cp.get("requested_at") or 0, cp.get("requested_at_ev", {}).get("t") or 0) or None


def resolve(cp, now):
    """Fill started/finished/ready for every block from evidence."""
    req = requested_at(cp)
    B = {b["id"]: dict(b) for b in cp["blocks"]}
    for b in B.values():
        b["started"] = birth(b["start_ev"]) if b.get("start_ev") else None
        f = mtime(b["finish_ev"]) if b.get("finish_ev") else None
        if f is not None and req and f <= req:
            f = None   # finish file predates this delivery (12:29 run: GG8 read
                       # done from last night's joined film); not done yet
        if f is not None and b.get("proc") and proc_running(b["proc"]):
            f = None                       # file exists from an earlier attempt, work still running
        b["finished"] = f
        if b["finished"] and not b["started"]:
            b["started"] = b["finished"]
        b["attempts"] = sum(1 for a in b.get("attempts_ev", []) if birth(a) is not None) or (1 if b["started"] else 0)
    def ready_at(bid, seen=()):
        b = B[bid]
        ts = []
        if b.get("ready_ev"):              # a real input that is a file, not a block (e.g. kit fix)
            r = mtime(b["ready_ev"])
            if r is None:
                return None
            ts.append(r)
        if not b.get("needs"):
            return max(ts + [cp.get("requested_at_ev", {}).get("t") or 0])
        for d in b["needs"]:
            if d not in B or B[d]["finished"] is None:
                return None
            ts.append(B[d]["finished"])
        return max(ts)
    for bid, b in B.items():
        b["ready"] = ready_at(bid)
        b["state"] = ("done" if b["finished"] else "running" if b["started"] else
                      "ready" if b["ready"] is not None else "waiting")
    return B


def slot_intervals(cp, now):
    out = []
    for s in cp.get("slot_log", []):
        if "start_ev" not in s:  # event record (e.g. render restart), not a slot interval
            continue
        st = mtime(s["start_ev"]) if s.get("start_use") == "mtime" else birth(s["start_ev"])
        en = mtime(s["end_ev"])
        if st is None:
            continue
        if s.get("proc") and proc_running(s["proc"]):
            en = now
        if en is None or en < st:
            en = st
        out.append(dict(what=s["what"], kind=s["kind"], start=st, end=en))
    out.sort(key=lambda x: x["start"])
    for a, b in zip(out, out[1:]):   # one slot: a reused log's mtime must not double-count
        if b["start"] > a["start"]:
            a["end"] = min(a["end"], b["start"])
    return out


def overlap(a0, a1, b0, b1):
    return max(0, min(a1, b1) - max(a0, b0))


def classify_sample(h):
    kinds = []
    for p in h.get("procs", []):
        if p.get("comm") not in ("blender", "ffmpeg"):
            continue
        c = p.get("cmd", "")
        if p["comm"] == "ffmpeg" and " -frames:v 1" in c:
            kinds.append("check")
        elif any(k in c for k in ("render.py", "film.py", "render_v", "render-", " -a", "assemble", "-c:v")):
            kinds.append("render")
        else:
            kinds.append("blender")
    return "render" if "render" in kinds else ("other" if kinds else "idle")


def metrics(since=None, now=None):
    global CUT
    now = int(now or time.time())
    CUT = now if now < time.time() - 60 else None
    cp = json.load(open(os.path.join(OPS, "critical-path.json")))
    if since is None:
        runs = sorted(glob.glob(os.path.join(OPS, "runs", "run-*.json")))
        since = now - SAMPLE_S
        for r in reversed(runs):
            try:
                t = json.load(open(r))["t"]
            except Exception:
                continue
            if t < now - 60:
                since = t
                break
    req = requested_at(cp) or since
    since = max(since, req)
    B = resolve(cp, now)
    win = max(now - since, 1)
    orders, lines = [], []
    order = [B[b["id"]] for b in cp["blocks"]]
    # Current focus from jobs.json (H121): a held unit's ready block is
    # correctly waiting, never a DO NOW start/run order.
    try:
        _reg = json.load(open(os.path.join(OPS, "jobs.json")))
        _allowed = _focus.focus_units(_reg)
    except Exception:
        _reg, _allowed = None, set()
    _in = lambda b: _focus.in_focus(b, _allowed)
    # Review gate (REV-WIP-STAGES-LIVE-2/-4): rule 1/2/3/6 start/run orders
    # obey the same gate as every launch order — at REVIEW_CAP or more
    # awaiting review only a review block may be ordered started.
    _n_rev = _focus.awaiting_review_count(_reg)
    _may_start = lambda b: bool(_focus.gated_ready([b], _n_rev, _reg))

    # 1 critical path idle: ready block not running while nothing on the path runs
    cp_runs = [(b["started"], b["finished"] or now) for b in order if b["started"]]
    idle = 0
    first_idle = None
    for b in order:
        if b["ready"] is None:
            continue
        r0, r1 = b["ready"], (b["started"] or now)
        if r1 <= r0:
            continue
        # subtract time some other critical-path block was running (a real slot user)
        segs = [(max(r0, since), min(r1, now))]
        for s0, s1 in cp_runs:
            nxt = []
            for a0, a1 in segs:
                if s1 <= a0 or s0 >= a1:
                    nxt.append((a0, a1))
                    continue
                if a0 < s0: nxt.append((a0, s0))
                if s1 < a1: nxt.append((s1, a1))
            segs = nxt
        m = sum(max(0, a1 - a0) for a0, a1 in segs)
        if m > 0 and (first_idle is None):
            first_idle = b
        idle = max(idle, m)
    waiting_ready = [b for b in order if b["state"] == "ready" and _in(b)]
    running = [b for b in order if b["state"] == "running"]
    nxt = running[0] if running else (waiting_ready[0] if waiting_ready else None)
    lines.append(cp["delivery"] + ": " +
                 " > ".join(f"{b['id']}{'✓' if b['state']=='done' else '▶' if b['state']=='running' else ''}" for b in order))
    lines.append(f"1 Path idle: {idle/60:.0f} min" + (f" (next ready: {nxt['id']} {nxt['title']})" if nxt else ""))
    if waiting_ready and not running:
        _startable = [b for b in waiting_ready if _may_start(b)]
        if _startable:
            b = _startable[0]
            orders.append(f"DO NOW: Ravi start {b['id']} ({b['title']}) in the {'render slot' if b['slot']!='none' else 'next worker'}. Done when its start file exists.")
        else:
            lines.append(f"1 Review column full ({_n_rev}/{_focus.REVIEW_CAP} awaiting review): "
                         "reviews launch before any new build, no start order.")
    # 1b granularity
    pb = cp.get("plan_blocks", [])
    try:
        plan = json.load(open(os.path.join(OPS, "plan.json")))
        path_units = {b.get("unit") for b in order if b.get("unit")}
        for p in plan["blocks"]:
            # a bundle = one plan block covering 2+ delivery units with no named steps of its own
            if p["status"] == "running" and p.get("started_at") and len(set(p.get("units", [])) & path_units) >= 2 \
               and not any(x.startswith(p["id"]) and x != p["id"] for x in pb):
                mins = (now - p["started_at"]) / 60
                if mins > cp.get("max_block_min", 30) and len(order) >= 3:
                    lines.append(f"1b {p['id']} is one block for {len(order)} steps, {mins:.0f} min running.")
                    orders.append(f"DO NOW: Ravi split {p['id']} into named blocks, each with its own estimate and done-when. Done when the dashboard shows each step.")
    except Exception:
        pass

    # 2 render slot
    iv = slot_intervals(cp, now)
    held = 0
    held_by = {}
    for b in order:
        if b["slot"] != "render" or b["ready"] is None:
            continue
        w0, w1 = max(b["ready"], since), min(b["started"] or now, now)
        if w1 <= w0:
            continue
        for s in iv:
            if s["kind"] == "render":
                continue
            o = overlap(w0, w1, s["start"], s["end"])
            if o:
                held += o
                held_by[s["kind"]] = held_by.get(s["kind"], 0) + o
    # worst wait of a ready render: ready -> start, split into slot held by other work vs slot empty
    worst = None
    for b in order:
        if b["slot"] != "render" or b["ready"] is None:
            continue
        w0, w1 = max(b["ready"], since), min(b["started"] or now, now)
        if w1 - w0 < 60:
            continue
        hb = sum(overlap(w0, w1, s["start"], s["end"]) for s in iv if s["kind"] != "render")
        if worst is None or w1 - w0 > worst[1]:
            worst = (b, w1 - w0, hb)
    rend = sum(overlap(since, now, s["start"], s["end"]) for s in iv if s["kind"] == "render")
    hist = []
    hp = os.path.join(OPS, "history.jsonl")
    if os.path.exists(hp):
        for l in open(hp):
            try:
                h = json.loads(l)
            except Exception:
                continue
            if since - SAMPLE_S / 2 <= h.get("t", 0) <= now:
                hist.append(classify_sample(h))
    samp = (f"; samples {hist.count('render')}/{len(hist)} rendering" if hist else "")
    lines.append(f"2 Slot: rendering {100*rend/win:.0f}%{samp}; held {held/60:.0f} min"
                 + (" (" + ", ".join(f"{k} {v/60:.0f}" for k, v in held_by.items()) + ")" if held_by else "")
                 + " while a render was ready")
    if worst:
        b, w, hb = worst
        lt = lambda t: time.strftime("%H:%M", time.localtime(t))
        lines.append(f"2 Worst: {b['id']} {b['title']} ready {lt(max(b['ready'], since))}, "
                     + (f"started {lt(b['started'])}" if b["started"] else "not started")
                     + f": waited {w/60:.0f} min ({hb/60:.0f} behind other slot work, {(w-hb)/60:.0f} slot empty)")
    ready_render = [b for b in order if b["slot"] == "render" and b["state"] == "ready" and _in(b) and _may_start(b)]
    if ready_render and any(s["end"] >= now - 60 and s["kind"] != "render" for s in iv):
        b = ready_render[0]
        orders.append(f"DO NOW: Ravi run {b['id']} ({b['title']}) next in the slot; do diagnosis outside the slot. Done when its start file exists.")

    # 3 gates
    gl = []
    for b in order:
        if b["state"] in ("done", "running"):
            continue
        needs_done = all(B[d]["finished"] for d in b.get("needs", []) if d in B)
        if needs_done and b.get("after") and b["ready"] is not None:
            gl.append(f"{b['id']} waits {(now-max(b['ready'],since))/60:.0f} min on {','.join(b['after'])} (ordering only)")
            if not running and _in(b) and _may_start(b):
                orders.append(f"DO NOW: Ravi start {b['id']}; its wait on {','.join(b['after'])} is ordering, not input. Done when it runs.")
        elif not needs_done:
            miss = [d for d in b.get("needs", []) if d in B and not B[d]["finished"]]
            gl.append(f"{b['id']} needs {','.join(miss)} (real)")
    lines.append("3 Gates: " + ("; ".join(gl[:2]) + (f"; +{len(gl)-2} more" if len(gl) > 2 else "") if gl else "none"))

    # 4 rework
    last_del = max([d["t"] for d in cp.get("deliveries", []) if d["t"] <= now] or [0])
    vs, rr = [], 0
    for u, pat in cp.get("units", {}).items():
        files = [f for f in glob.glob(_p(pat)) if "phone-strip" not in f and birth(f) is not None]
        vs.append(f"{u} ×{len(files)}")
        rr += sum(1 for f in files if birth(f) and birth(f) >= since)
    redo = [b for b in order if b["attempts"] >= 2]
    lines.append(f"4 Rework: deliver files {' '.join(vs)}; {rr} unit renders this window; "
                 + ("redone: " + ", ".join(f"{b['id']}×{b['attempts']}" for b in redo) if redo else "no block redone"))
    for b in redo:
        if b["attempts"] >= 3 and b["state"] != "done":
            orders.append(f"DO NOW: Ravi stop before {b['id']} attempt {b['attempts']+1} and write the cause of the last failure in its block note. Done when the cause is recorded.")

    # 5 delivery gap
    undelivered = []
    delivery_units = {b.get("unit") for b in order if b["slot"] == "render"}
    for u, pat in cp.get("units", {}).items():
        if delivery_units and u not in delivery_units:
            continue
        files = [f for f in glob.glob(_p(pat)) if "phone-strip" not in f and birth(f) is not None]
        if files:
            newest = max(files, key=lambda f: mtime(f) or 0)
            if (mtime(newest) or 0) > last_del:
                undelivered.append((u, os.path.basename(newest), mtime(newest)))
    gap = (now - last_del) / 60 if last_del else None
    lines.append("5 Last unit to Hadi: " + (f"{gap:.0f} min ago" if gap is not None else "none recorded")
                 + (f"; finished, not sent: {', '.join(u for u,_,_ in undelivered)}" if undelivered else ""))
    for u, f, t in undelivered:
        if now - t > 900 and (not _allowed or u in _allowed):
            orders.append(f"DO NOW: Ravi send {f} to Hadi with the joined film from Unit 1 once its review passes. Done when it is in the chat.")

    # 6 side work share
    try:
        ws = json.load(open(os.path.join(OPS, "workers.json")))["workers"]
    except Exception:
        ws = []
    on = off = 0
    for w in ws:
        s = w.get("started_at")
        if not s:
            continue
        e = now if w.get("status") == "running" else (w.get("finished_at") or s)
        o = overlap(since, now, s, e)
        if any(b in pb or b.startswith("M51") for b in w.get("blocks", [])):
            on += o
        else:
            off += o
    tot = on + off
    lines.append(f"6 Side work: {off/60:.0f} of {tot/60:.0f} worker-min off the path" + (f" ({100*off/tot:.0f}%)" if tot else ""))
    if idle > 0 and off > 0 and waiting_ready and not running:
        # Review gate (REV-WIP-STAGES-LIVE-4): rule 6's done-when is a state
        # ("a path block runs"), satisfiable only by starting a block, so it
        # obeys _may_start like rules 1/2/3 — at a full review column with
        # no startable (review) path block it is a note, never an order to
        # start a build into the full column.
        if any(_may_start(b) for b in waiting_ready):
            orders.append("DO NOW: Ravi give the slot to the critical path before any side job. Done when a path block runs.")
        else:
            lines.append(f"6 Review column full ({_n_rev}/{_focus.REVIEW_CAP} awaiting review): "
                         "reviews launch before any new build, no side-work order.")
    seen, uniq = set(), []
    for o in orders:
        if o not in seen:
            seen.add(o); uniq.append(o)
    return dict(since=since, now=now, idle_min=round(idle / 60, 1), held_min=round(held / 60, 1), render_pct=round(100 * rend / win),
                lines=lines, orders=uniq,
                blocks={k: {x: v[x] for x in ("state", "ready", "started", "finished", "attempts")} for k, v in B.items()},
                slot=iv)


if __name__ == "__main__":
    os.environ.setdefault("TZ", "America/New_York"); time.tzset()
    since = None
    now = None
    if "--at" in sys.argv:      # replay at a past local time, e.g. --at "2026-12-23 22:00"
        now = int(subprocess.run(["date", "-d", sys.argv[sys.argv.index("--at") + 1], "+%s"], capture_output=True, text=True).stdout)
    if "--since-request" in sys.argv:
        since = 0
    m = metrics(since=since, now=now)
    tz = lambda t: time.strftime("%H:%M:%S", time.localtime(t)) if t else "-"
    os.environ.setdefault("TZ", "America/New_York")
    for l in m["lines"]:
        print(l)
    for o in m["orders"]:
        print("  " + o)
    for k, v in m["blocks"].items():
        print(f"  {k:4} {v['state']:8} ready {tz(v['ready'])} start {tz(v['started'])} end {tz(v['finished'])} attempts {v['attempts']}")
    for s in m["slot"]:
        print(f"  slot {tz(s['start'])}-{tz(s['end'])} {s['kind']:7} {s['what']}")
