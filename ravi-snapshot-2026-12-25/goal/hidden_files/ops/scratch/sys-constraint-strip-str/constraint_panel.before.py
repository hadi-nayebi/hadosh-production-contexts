"""Constraint strip (Hadi, Dec 25, 2026 01:47, request H129).

Ravi runs Section Zero as a VFX production manager + pipeline supervisor with
Theory of Constraints and Kanban (SOUL.md "Which professional I am"). The
dashboard therefore opens with the one constraint and whether it is busy,
render progress, work in progress against its cap, and how long since Hadi last
had something to watch (dailies). Worker/job/block counts are inventory, never
progress.

metrics() reads evidence only:
  - constraint: the Blender slot. busy now = a live blender process (ps).
  - slot busy % last hour: share of history.jsonl samples in the last hour
    (plus the live sample) with renders >= 1.
  - render progress: renderstat.progress (done frame = assemble_u1 test;
    whole-run mean s/frame with 10-90th pct range; finish = ESTIMATE).
  - WIP: started-not-finished (running+code-done+waiting_blender_admission) focus jobs vs cap; Ready counted apart.
  - dailies: newest entry of dailies.json.
"""
import datetime as _dt, glob, json, os, subprocess, time
from zoneinfo import ZoneInfo
_NY = ZoneInfo("America/New_York")

OPS = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
import renderstat as _rs
RENDER = _rs.TARGET   # one render target: roles/render-target.json via renderstat (REV-ROLES defect 2)
from focus import WIP_CAP   # one source (focus.py): 6 open in-focus jobs, Hadi's yes Dec 25 01:55
DAILIES_MAX_MIN = 60  # older than this while work runs = order to send a preview


def _blender_live():
    try:
        out = subprocess.run(["pgrep", "-f", "blender-4.3.2/blender"], capture_output=True, text=True).stdout
        return bool(out.strip())
    except Exception:
        return False


def render_progress(folder, pattern, total, now=None, window=None):
    """Delegates to renderstat (one done-frame test, whole-run mean rate with a
    10-90th percentile range). `window` is ignored and kept for old callers."""
    import renderstat
    return renderstat.progress(dict(folder=folder, pattern=pattern, total=total,
                                    unit=RENDER["unit"], size=RENDER.get("size")))


def slot_busy_pct(hist, now, live):
    import collect   # Blender renders only; old samples counted ffmpeg checks too
    xs = [h for h in hist if now - h.get("t", 0) <= 3600]
    flags = [1 if collect.blender_render_count(h) >= 1 else 0 for h in xs] + [1 if live else 0]
    return round(100 * sum(flags) / len(flags)), len(flags)


def wip(reg):
    """Kanban WIP (REV-DASH-V2 S2): started-but-unfinished in-focus jobs =
    running + code-done (awaiting review) + waiting_blender_admission. Backlog
    and Ready are buffers, never WIP. One source: focus.wip_jobs."""
    try:
        import focus
        allowed = focus.focus_units(reg or {})
        return len(focus.wip_jobs(reg or {})), sorted(allowed)
    except Exception:
        return None, None


def stages(reg):
    """Per-stage WIP (Hadi's yes, Dec 25 2026 03:51): counts against the stage
    caps, or None when stage limits are off. One source: focus.wip_stages."""
    try:
        import focus
        if not focus.STAGE_LIMITS_APPROVED:
            return None
        st = focus.wip_stages(reg or {})
        return dict(in_progress=len(st["in_progress"]), in_progress_cap=focus.IN_PROGRESS_CAP,
                    review=len(st["awaiting_review"]), review_cap=focus.REVIEW_CAP,
                    review_ids=list(st["awaiting_review"]), blender=len(st["waiting_blender"]))
    except Exception:
        return None


def ready(reg, render=None):
    try:
        import focus
        return len(focus.ready_jobs(reg or {}, render))
    except Exception:
        return None


def last_daily(path=None):
    path = path or os.path.join(OPS, "dailies.json")
    try:
        d = json.load(open(path))
        items = sorted(d.get("items", []), key=lambda x: x["t"])
        return items[-1] if items else None
    except Exception:
        return None


def metrics(reg=None, hist=(), now=None, live=None, render=None, daily=None):
    now = now or time.time()
    live = _blender_live() if live is None else live
    r = render if render is not None else render_progress(RENDER["folder"], RENDER["pattern"], RENDER["total"], now)
    busy, n = slot_busy_pct(list(hist), now, live)
    w, fu = wip(reg)
    dl = daily if daily is not None else last_daily()
    age = (now - dl["t"]) / 60 if dl else None
    return dict(constraint="Blender slot", live=live, busy_pct=busy, samples=n, render=r,
                wip=w, wip_cap=WIP_CAP, stages=stages(reg), ready=ready(reg, r), focus=fu, daily=dl, daily_age_min=age,
                preview=_preview(reg, r, now), headline=headline(reg, now))


def _preview(reg, render, now):
    """Live preview job + trigger state/ETA (focus.preview_state, one source
    with the drift DAILIES finding)."""
    try:
        import focus
        return focus.preview_state(reg or {}, render, now)
    except Exception:
        return None


def headline(reg, now=None, promises_path=None):
    """Coordinator headline (REV-DASH-V2 F2; HEADLINE-WATCHABLE, Dec 25 2026):
    units locked of 14 and the next thing HADI CAN WATCH. Order:
    1. jobs.json `deliverables.next_watchable` {what, at};
    2. else the open promise in promises.json flagged `watchable: true` with the
       earliest time (`watch_at` = time told to Hadi, else `due`);
    3. else None ("none scheduled"). Internal promises (no watchable flag, e.g.
       "dashboard interval set from measured run time") are never shown."""
    d = (reg or {}).get("deliverables", {}) or {}
    locked = d.get("locked_units") or []
    nxt = d.get("next_watchable")
    if not nxt:
        try:
            pp = promises_path or os.path.join(OPS, "promises.json")
            pr = json.load(open(pp)).get("items", [])
            import drift_check
            op = [(drift_check.parse_t(p.get("watch_at") or p.get("due")), p) for p in pr
                  if p.get("kind") == "promise" and p.get("watchable") is True
                  and p.get("status") not in ("done", "closed")]
            op = [x for x in op if x[0]]
            if op:
                t, p = min(op, key=lambda x: x[0])
                nxt = dict(what=p.get("what"), at=t)
        except Exception:
            nxt = None
    return dict(locked=len(locked), of=14, next=nxt)


def _clock(t):
    return _dt.datetime.fromtimestamp(t, _NY).strftime("%-I:%M %p")


def lines(m):
    r = m["render"]
    st = "BUSY" if m["live"] else "IDLE"
    h = m.get("headline") or {}
    nx = h.get("next")
    ntxt = f"next to watch: {nx['what']} ~{_clock(nx['at'])}" if nx and nx.get("at") else "next to watch: none scheduled"
    out = [f"Units locked: {h.get('locked', 0)} of {h.get('of', 14)} · {ntxt}",
           f"Constraint: {m['constraint']} — {st} · busy {m['busy_pct']}% last hour"]
    if r["done"] and r["done"] < r["total"]:
        sp = (f" · {r['s_per_frame']:.1f} s/frame ({r['rate_lo']:.1f}-{r['rate_hi']:.1f})"
              if r.get("s_per_frame") and r.get("rate_lo") else (f" · {r['s_per_frame']:.1f} s/frame" if r.get("s_per_frame") else ""))
        eta = (f" · finish ~{_clock(r['eta'])} ({_clock(r['finish_lo'])}-{_clock(r['finish_hi'])}, ESTIMATE)"
               if r.get("eta") and r.get("finish_lo") else (f" · finish ~{_clock(r['eta'])} (ESTIMATE)" if r.get("eta") else ""))
        out.append(f"Render {RENDER['unit']}: {r['done']} of {r['total']}{sp}{eta}")
    elif r["done"] >= r["total"]:
        out.append(f"Render {RENDER['unit']}: all {r['total']} frames done")
    else:
        out.append(f"Render {RENDER['unit']}: not started")
    rd = m.get("ready")
    sg = m.get("stages")
    if sg:   # per-stage caps live (Hadi's yes, Dec 25 03:51)
        wtxt = (f"In progress {sg['in_progress']}/{sg['in_progress_cap']} · Review {sg['review']}/{sg['review_cap']}"
                f" · Blender-waiting {sg['blender']} · Ready {rd if rd is not None else '?'}")
    else:
        wtxt = (f"{m['wip']} started in-focus jobs (cap {m['wip_cap']}) · Ready {rd if rd is not None else '?'}"
                if m["wip"] is not None else "WIP unknown")
    d = m["daily"]
    dtxt = f"{d['what']}, {_clock(d['t'])} ({m['daily_age_min']:.0f} min ago)" if d else "nothing yet"
    out.append(f"WIP: {wtxt}")
    out.append(f"Last thing Hadi could watch: {dtxt}")
    return out


def diag(m, working=True):
    out = []
    if not m["live"] and working:
        out.append(dict(sev=3, problem="Constraint idle: the Blender slot is not running anything while work is open.",
                        change="DO NOW: Ravi admit the next proven Blender session or render on the focus unit. "
                               "Done when a blender process is running."))
    sg = m.get("stages")
    if sg:   # per-stage caps (Hadi's yes, Dec 25 03:51); same orders as drift_check.r_wip
        if sg["in_progress"] > sg["in_progress_cap"]:
            out.append(dict(sev=2, problem=f"In progress {sg['in_progress']}, over the cap of {sg['in_progress_cap']}.",
                            change="DO NOW: Ravi launch nothing new until running in-focus jobs finish. "
                                   "Done when in progress is at or under the cap."))
        if sg["review"] > sg["review_cap"]:
            ids = ", ".join(sg["review_ids"][:6])
            out.append(dict(sev=2, problem=f"Awaiting review {sg['review']}, over the cap of {sg['review_cap']}.",
                            change=f"DO NOW: Ravi launch reviews for the code-done jobs ({ids}) before any new build. "
                                   f"Done when awaiting review is at or under {sg['review_cap']}."))
    elif m["wip"] is not None and m["wip"] > m["wip_cap"]:
        out.append(dict(sev=2, problem=f"WIP {m['wip']} open in-focus jobs, over the cap of {m['wip_cap']}.",
                        change="DO NOW: Ravi stop launching new jobs and finish open ones. "
                               f"Done when open in-focus jobs are {m['wip_cap']} or fewer."))
    if working and (m["daily_age_min"] is None or m["daily_age_min"] > DAILIES_MAX_MIN):
        pv = m.get("preview") or {}
        if pv.get("state") in ("unmet", "running"):
            # Trigger unmet: sending an old stretch as new would be a fake
            # preview. Name the job, trigger state and ETA; no launch order
            # until the trigger fires (SYS-DAILIES-TRIGGER).
            out.append(dict(sev=1, problem=f"Dailies stale: {pv['evidence']}.",
                            change=pv["order"]))
        elif pv.get("job"):
            out.append(dict(sev=2, problem=f"Dailies stale: Hadi has had nothing new to watch for over "
                                           f"{DAILIES_MAX_MIN} min while work runs; {pv['evidence']}.",
                            change=pv["order"]))
        else:
            out.append(dict(sev=2, problem="Dailies stale: Hadi has had nothing new to watch for over "
                                           f"{DAILIES_MAX_MIN} min while work runs.",
                            change="DO NOW: Ravi send Hadi a preview of the latest changed stretch and log it in dailies.json. "
                                   f"Done when the newest dailies entry is under {DAILIES_MAX_MIN} min old."))
    return out


def slot_job_live(now=None, max_quiet_s=120):
    """A job run by Ravi in the slot (worker "ravi-slot") is live when a blender
    process is alive and the render folder got a new non-empty frame within
    max_quiet_s (a frame takes ~6-9 s)."""
    now = now or time.time()
    if not _blender_live():
        return False
    import renderstat
    fr = renderstat.done_frames(RENDER["folder"], RENDER["pattern"], RENDER.get("size"))
    return bool(fr) and now - fr[-1][0] <= max_quiet_s
