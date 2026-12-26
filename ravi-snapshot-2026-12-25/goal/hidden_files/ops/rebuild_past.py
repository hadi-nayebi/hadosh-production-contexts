#!/usr/bin/env python3
"""Redraw every past dashboard in the current style into snapshots-v2/ (originals in snapshots/ are kept).

State at each snapshot time t:
- After git starts (01:13 EST Dec 23): plan.json / workers.json / asks-ledger.md / history.jsonl from the last commit <= t.
- Before git: runs/*.json archive <= t if any; otherwise reconstructed from the current plan's evidence times
  (block done if finished_at <= t, running if started_at <= t, else waiting; blocks not yet started and with
  unstarted dependencies created later are left out), workers from started_at/finished_at, resources from history.jsonl <= t.
  Work debt before the ledger existed (00:49 EST) shows "not tracked yet".
Usage: python3 rebuild_past.py [--only dash-20261223-0024]
"""
import os, sys, re, json, glob, datetime as dt, copy
from dashstyle import TZ, ts
import history_src as H
import dashboard as D

OPS = H.OPS
SNAP = os.path.join(OPS, "snapshots")
V2 = os.path.join(OPS, "snapshots-v2")
STYLE_V2_START = int(dt.datetime(2026, 12, 23, 1, 19, tzinfo=TZ).timestamp())   # snapshots from here on are already new-style
LEDGER_START = int(dt.datetime(2026, 12, 23, 0, 49, tzinfo=TZ).timestamp())


def snap_time(name):
    m = re.search(r"dash-(\d{8})-(\d{4})", name)
    d = dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M").replace(tzinfo=TZ)
    return int(d.timestamp()) + 59     # end of that minute


def reconstruct_plan(cur, t):
    plan = copy.deepcopy(cur)
    keep = []
    for b in plan["blocks"]:
        s, f = b.get("started_at"), b.get("finished_at")
        if f and f <= t:
            b["status"] = "done"
        elif s and s <= t:
            b["status"] = "blocked" if (cur_status(cur, b["id"]) == "blocked") else "running"
            b["finished_at"] = None
        else:
            b["status"] = "waiting"; b["started_at"] = None; b["finished_at"] = None
        keep.append(b)
    # leave out blocks that did not exist yet: not started at t, and either independent or their chain was not in progress
    orig = {x["id"]: x for x in cur["blocks"]}
    out, inc = [], {}
    for b in keep:
        if b["status"] != "waiting" or not (orig[b["id"]].get("started_at") or 0) > t:
            if b["status"] != "waiting" or not orig[b["id"]].get("started_at"):
                inc[b["id"]] = b
                continue
        inc[b["id"]] = None
    changed = True
    while changed:
        changed = False
        for b in keep:
            if inc.get(b["id"]) is None and b["status"] == "waiting":
                deps = b.get("depends_on", [])
                if deps and all(inc.get(d) for d in deps) and any(inc[d]["status"] != "done" for d in deps) \
                        and (orig[b["id"]].get("started_at") or 0) - t < 400:
                    inc[b["id"]] = b; changed = True
    # waiting blocks never started: keep only if their deps are included
    for bid, b in list(inc.items()):
        if b is not None and b["status"] == "waiting" and any(not inc.get(d) for d in b.get("depends_on", [])):
            inc[bid] = None
    out = [b for b in keep if inc.get(b["id"])]
    plan["blocks"] = out
    return plan


def cur_status(cur, bid):
    return next(x for x in cur["blocks"] if x["id"] == bid)["status"]


def reconstruct_workers(cur_w, t, plan_blocks=()):
    out = []
    for w in cur_w:
        s, f = w.get("started_at"), w.get("finished_at")
        if s and s > t:
            continue
        w = dict(w)
        run_titles = [b["title"] for b in plan_blocks if b["id"] in w.get("blocks", []) and b["status"] in ("running", "blocked")]
        w["task"] = ", ".join(run_titles) if run_titles else ""
        if f and f <= t:
            w["status"] = "done"
        else:
            w["status"] = "running"; w["finished_at"] = None; w["last_activity_age_s"] = None
        out.append(w)
    return out


def state_at(t, cur_plan, cur_w, hist_all, ledger_now):
    gs = H.git_start()
    src = []
    if gs and t >= gs:
        plan = H.json_at("plan.json", t) or cur_plan
        wd = H.json_at("workers.json", t)
        workers = wd["workers"] if wd else cur_w
        ledger = H.parse_ledger_text(H.file_at("asks-ledger.md", t))
        htxt = H.file_at("history.jsonl", t)
        hist = [json.loads(l) for l in (htxt or "").splitlines() if l.strip()] if htxt else [h for h in hist_all if h["t"] <= t]
        return plan, workers, hist, ledger, True, "git history"
    run = H.run_at(t)
    if run:
        return (run["plan"], run["workers"].get("workers", []), [h for h in hist_all if h["t"] <= t],
                run["ledger"]["rows"], True, "runs archive")
    plan = reconstruct_plan(cur_plan, t)
    workers = reconstruct_workers(cur_w, t, plan["blocks"])
    hist = [h for h in hist_all if h["t"] <= t]
    known = t >= LEDGER_START
    ledger = [r for r in ledger_now if (H.asked_epoch(r["asked"]) or 0) <= t] if known else []
    return plan, workers, hist, ledger, known, "reconstructed from evidence times (approx)"


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    cur_plan, cur_w, hist_all = D.load()
    ledger_now = D.load_ledger()
    os.makedirs(V2, exist_ok=True)
    done = []
    for p in sorted(glob.glob(os.path.join(SNAP, "dash-*.png"))):
        name = os.path.basename(p)
        if only and only not in name:
            continue
        t = snap_time(name)
        if t >= STYLE_V2_START and "--all" not in sys.argv:
            continue
        plan, workers, hist, ledger, known, src = state_at(t, cur_plan, cur_w, hist_all, ledger_now)
        if not hist:
            hist = [h for h in hist_all[:1]]
        note = f"Redrawn in the new colours from {src}. Original kept."
        if "approx" in src and known:
            note += " Ask statuses are today's (approx)."
        D.render(plan, workers, hist, ledger, t, os.path.join(V2, name), footnote=note, ledger_known=known)
        done.append((name, src))
    for n, s in done:
        print(n, "<-", s)


if __name__ == "__main__":
    main()
