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
import datetime as _dt, glob, json, os, time
from zoneinfo import ZoneInfo
_NY = ZoneInfo("America/New_York")

OPS = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
import renderstat as _rs
RENDER = _rs.TARGET   # one render target: roles/render-target.json via renderstat (REV-ROLES defect 2)
from focus import WIP_CAP   # one source (focus.py): 6 open in-focus jobs, Hadi's yes Dec 25 01:55
DAILIES_MAX_MIN = 60  # older than this while work runs = order to send a preview


from blender_detect import blender_live as _blender_live  # noqa: E402  (one Blender detector, shared)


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
        rep = focus.wip_stage_report(reg or {})
        st, c = rep["stages"], rep["counts"]
        return dict(in_progress=c["in_progress"], in_progress_cap=focus.IN_PROGRESS_CAP,
                    review=c["awaiting_review"], review_cap=focus.REVIEW_CAP,
                    review_ids=list(st["awaiting_review"]),
                    under_review=c["under_review"], under_review_ids=list(st["under_review"]),
                    under_review_cap=rep["caps"]["under_review"],
                    review_column=rep["review_column"],
                    total_started=rep["total_started"],
                    blender=c["waiting_blender"])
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
        # t is epoch float on older items, ISO string on the live
        # 2026-12-26 00:54 item: sorting raw mixed shapes raised and the
        # except below read "nothing yet" (OPS-AUDITOR-0108). Normalise
        # through _epoch; unparseable items are skipped, never fatal.
        items = []
        for x in d.get("items", []):
            if isinstance(x, dict):
                t = _epoch(x.get("t")) or _epoch(x.get("when"))
                if t is not None:
                    items.append(dict(x, t=t))
        items.sort(key=lambda x: x["t"])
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
                preview=_preview(reg, r, now), headline=headline(reg, now),
                render_kind=_render_kind(reg), final_queue=_final_queue(reg))


def _render_kind(reg):
    """'draft' / 'final' / None for the render target's job (H143 policy)."""
    try:
        import render_policy
        for j in (reg or {}).get("jobs", []):
            if isinstance(j, dict) and j.get("id") == RENDER.get("job"):
                return render_policy.render_kind(j)
    except Exception:
        return None
    return None


def _final_queue(reg):
    """(n queued finals, released) -- render policy H143; (0, False) on any fault."""
    try:
        import render_policy
        return render_policy.queue_summary(reg or {})
    except Exception:
        return (0, False)


def _preview(reg, render, now):
    """Live preview job + trigger state/ETA (focus.preview_state, one source
    with the drift DAILIES finding)."""
    try:
        import focus
        return focus.preview_state(reg or {}, render, now)
    except Exception:
        return None


def _epoch(v):
    """Finite epoch seconds from a number or ISO string, else None. Bool,
    inf/nan, huge ints (float() would OverflowError) and out-of-range
    values are refused, never raised (SYS-CONSTRAINT-STRIP-STR)."""
    import math
    if isinstance(v, bool) or v is None:
        return None
    try:
        if isinstance(v, (int, float)):
            t = float(v)
        elif isinstance(v, str) and v.strip():
            import drift_check
            t = drift_check.parse_t(v)
            if t is None:
                return None
            t = float(t)
        else:
            return None
    except Exception:
        return None
    return t if math.isfinite(t) and 0 < t < 4102444800 else None  # before 2100


def _safe_label(v, limit=40):
    """Short label for problem text, never raising: repr() of a huge int
    (10**5000) raises ValueError at the digit limit BEFORE any truncation
    of the formatted string can apply, so size/type is named instead
    (SYS-CONSTRAINT-STRIP-STR-2)."""
    if isinstance(v, str):
        return repr(v)[:limit]
    if isinstance(v, bool) or v is None or isinstance(v, float):
        return repr(v)
    if isinstance(v, int):
        return repr(v) if -10**18 < v < 10**18 else f"int({v.bit_length()} bits)"
    return type(v).__name__


def _next_watchable(raw):
    """Normalise deliverables.next_watchable -> (next|None, problem|None).
    Accepted shapes: absent/None/''/{} (none), a plain string (what only,
    time written in the text by the register writer -- the live shape since
    Dec 25 14:15, which crashed the strip), or {what, at?} with `at` an
    epoch or ISO time. Anything else is a named problem, never a crash and
    never a silently missing panel."""
    if raw is None or raw == "" or raw == {}:
        return None, None
    if isinstance(raw, str):
        return dict(what=raw, at=None), None
    if not isinstance(raw, dict):
        return None, f"deliverables.next_watchable is a {type(raw).__name__}, not text or {{what, at}}"
    what = raw.get("what")
    if not isinstance(what, str) or not what.strip():
        return None, "deliverables.next_watchable.what is missing or not text"
    if raw.get("at") is None:
        return dict(what=what, at=None), None
    at = _epoch(raw.get("at"))
    if at is None:
        return dict(what=what, at=None), \
            f"deliverables.next_watchable.at {_safe_label(raw.get('at'))} is not a usable time"
    return dict(what=what, at=at), None


def headline(reg, now=None, promises_path=None):
    """Coordinator headline (REV-DASH-V2 F2; HEADLINE-WATCHABLE, Dec 25 2026):
    units locked of 14 and the next thing HADI CAN WATCH. Order:
    1. jobs.json `deliverables.next_watchable` (text, or {what, at});
    2. else the open promises.json item flagged `watchable: true` with the
       earliest time (`watch_at` = time told to Hadi, else `due`, else
       `told_finish`), whatever its `kind`: the clerk writes render
       estimates as kind=estimate, and filtering kind=promise silently
       hid both live Unit 2 watchable items (SYS-CONSTRAINT-STRIP-STR-2).
       The watchable flag is the meaning filter (HEADLINE-WATCHABLE);
    3. else None ("none scheduled"). Internal promises (no watchable flag, e.g.
       "dashboard interval set from measured run time") are never shown.
    Malformed register/promises shapes return a named `problem` (drawn as a
    FAULT in the strip line) instead of raising or vanishing
    (SYS-CONSTRAINT-STRIP-STR: a string next_watchable killed the strip)."""
    problems = []
    if reg is not None and not isinstance(reg, dict):
        problems.append(f"register is a {type(reg).__name__}, not an object")
        reg = {}
    d = (reg or {}).get("deliverables")
    if d is None:
        d = {}
    elif not isinstance(d, dict):
        problems.append(f"deliverables is a {type(d).__name__}, not an object")
        d = {}
    locked_raw = d.get("locked_units")
    if locked_raw is None:
        locked = 0
    elif isinstance(locked_raw, (list, tuple)):
        locked = len(locked_raw)
    else:
        problems.append(f"deliverables.locked_units is a {type(locked_raw).__name__}, not a list")
        locked = 0
    nxt, problem = _next_watchable(d.get("next_watchable"))
    if problem:
        problems.append(problem)
    if not nxt:
        pp = promises_path or os.path.join(OPS, "promises.json")
        try:
            pr = json.load(open(pp))
            items = pr.get("items") if isinstance(pr, dict) else None
            if not isinstance(items, list):
                problems.append("promises.json items is missing or not a list")
                items = []
        except Exception as e:
            problems.append(f"promises.json unreadable ({type(e).__name__})")
            items = []
        op = []
        for p in items:
            if not isinstance(p, dict):
                problems.append(f"promises item is a {type(p).__name__}, not an object, skipped")
                continue
            # kind is NOT read: promise and estimate are both watchable
            # when flagged. status spellings normalised (drift_check
            # _norm_word); a closed item (done/closed/superseded/
            # cancelled -- the history set drift_check._estimate_open
            # names) closes silently, whatever its other fields say:
            # SYS-HEADLINE-FAULT, the 17:08 dashboard printed FAULT for
            # superseded P-1328-U2-FULL while correctly showing none
            # scheduled. FAULT is only for an open (or unknown-status)
            # watchable item with broken shape, never for closed history.
            status = p.get("status")
            status = status.strip().lower() if isinstance(status, str) else None
            if status in ("done", "closed", "superseded", "cancelled"):
                continue
            watchable = p.get("watchable")
            if watchable is not True:
                if watchable:   # truthy but not the flag the clerk writes
                    problems.append(f"promises item {_safe_label(p.get('id'), 30)} "
                                    f"watchable {_safe_label(watchable)} is not true, skipped")
                continue
            if status != "open":
                problems.append(f"watchable item {_safe_label(p.get('id'), 30)} "
                                f"status {_safe_label(p.get('status'), 30)} is not open, skipped")
                continue
            what = p.get("what")
            t = None
            for field in ("watch_at", "due", "told_finish"):
                if p.get(field) is None:
                    continue
                t = _epoch(p.get(field))
                if t is None:
                    problems.append(f"watchable item {_safe_label(p.get('id'), 30)} "
                                    f"{field} {_safe_label(p.get(field))} is not a usable time")
                    continue
                break
            if not isinstance(what, str) or not what.strip() or t is None:
                problems.append(f"watchable item {_safe_label(p.get('id'), 30)} has no usable what/time")
                continue
            op.append((t, what))
        if op:
            t, what = min(op)
            nxt = dict(what=what, at=t)
    return dict(locked=locked, of=14, next=nxt,
                problem="; ".join(problems) if problems else None)


def _clock(t):
    return _dt.datetime.fromtimestamp(t, _NY).strftime("%-I:%M %p")


def lines(m):
    r = m["render"]
    st = "BUSY" if m["live"] else "IDLE"
    h = m.get("headline") or {}
    if not isinstance(h, dict):
        h = dict(problem=f"headline is a {type(h).__name__}, not an object")
    nx, nx_problem = _next_watchable(h.get("next"))
    problem = h.get("problem") or nx_problem
    if nx and nx.get("at"):
        ntxt = f"next to watch: {nx['what']} ~{_clock(nx['at'])}"
    elif nx:
        ntxt = f"next to watch: {nx['what']}"
    else:
        ntxt = "next to watch: none scheduled"
    if problem:
        ntxt += f" · FAULT: {problem}"
    locked = h.get("locked", 0)
    if isinstance(locked, bool) or not isinstance(locked, int):
        locked = 0
    fq = m.get("final_queue") or (0, False)
    fq_n = fq[0] if isinstance(fq, (list, tuple)) and fq and isinstance(fq[0], int) \
        and not isinstance(fq[0], bool) else 0
    fq_txt = (f" · final queue {fq_n} (runs when all video is done)" if fq_n else "")
    out = [f"Units locked: {locked} of {h.get('of', 14)} · {ntxt}",
           f"Constraint: {m['constraint']} — {st} · busy {m['busy_pct']}% last hour{fq_txt}"]
    rk = m.get("render_kind")
    rlabel = {"draft": "Draft render", "final": "Final render"}.get(rk, "Render")
    if r["done"] and r["done"] < r["total"]:
        sp = (f" · {r['s_per_frame']:.1f} s/frame ({r['rate_lo']:.1f}-{r['rate_hi']:.1f})"
              if r.get("s_per_frame") and r.get("rate_lo") else (f" · {r['s_per_frame']:.1f} s/frame" if r.get("s_per_frame") else ""))
        eta = (f" · finish ~{_clock(r['eta'])} ({_clock(r['finish_lo'])}-{_clock(r['finish_hi'])}, ESTIMATE)"
               if r.get("eta") and r.get("finish_lo") else (f" · finish ~{_clock(r['eta'])} (ESTIMATE)" if r.get("eta") else ""))
        out.append(f"{rlabel} {RENDER['unit']}: {r['done']} of {r['total']}{sp}{eta}")
    elif r["done"] >= r["total"]:
        out.append(f"{rlabel} {RENDER['unit']}: all {r['total']} frames done")
    else:
        out.append(f"{rlabel} {RENDER['unit']}: not started")
    rd = m.get("ready")
    sg = m.get("stages")
    if sg:   # per-stage caps live (Hadi's yes, Dec 25 03:51)
        # Under review always shown with its (unset) cap: hiding it at 0
        # or behind Review 0/3 was the SYS-UNDER-REVIEW-CAP known-bad.
        cap = sg.get("under_review_cap")
        under = (f" · Under review {sg['under_review']}/{cap}" if cap is not None
                 else f" · Under review {sg['under_review']} (no cap set)")
        wtxt = (f"In progress {sg['in_progress']}/{sg['in_progress_cap']} · Review {sg['review']}/{sg['review_cap']}"
                f"{under} · Blender-waiting {sg['blender']} · Ready {rd if rd is not None else '?'}")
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
            under = (f" Under review separately: {sg['under_review']} "
                     f"({', '.join(sg['under_review_ids'][:6])}).") if sg.get("under_review") else ""
            out.append(dict(sev=2, problem=f"Awaiting review {sg['review']}, over the cap of {sg['review_cap']}.{under}",
                            change=f"DO NOW: Ravi launch reviews for the code-done jobs ({ids}) before any new build. "
                                   f"Done when awaiting review is at or under {sg['review_cap']}."))
        if sg.get("under_review", 0) > sg["review_cap"] \
                and sg.get("under_review_cap") is None:
            # Reporting only (SYS-UNDER-REVIEW-CAP): the awaiting cap is
            # a reference point, not an under-review cap; Hadi decides.
            ids = ", ".join(sg["under_review_ids"][:6])
            out.append(dict(sev=1, problem=f"Under review {sg['under_review']} ({ids}), "
                            f"above the awaiting-review cap of {sg['review_cap']} used only as a "
                            f"reference; no under-review cap is set.",
                            change="WAITING ON HADI: whether under-review counts toward the "
                                   "review cap, total WIP, or its own cap. No action required "
                                   "until he decides; counting and reporting only."))
    elif m["wip"] is not None and m["wip"] > m["wip_cap"]:
        out.append(dict(sev=2, problem=f"WIP {m['wip']} open in-focus jobs, over the cap of {m['wip_cap']}.",
                        change="DO NOW: Ravi stop launching new jobs and finish open ones. "
                               f"Done when open in-focus jobs are {m['wip_cap']} or fewer."))
    if working and (m["daily_age_min"] is None or m["daily_age_min"] > DAILIES_MAX_MIN):
        pv = m.get("preview") or {}
        if pv.get("state") in ("unmet", "running", "waiting_deps"):
            # Trigger unmet / running / scheduled behind a live chain
            # (SYS-AUDITOR-DAILIES-RULE): sending an old stretch as new
            # would be a fake preview. Name the job and its state; no
            # launch order until the trigger or chain releases it.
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
