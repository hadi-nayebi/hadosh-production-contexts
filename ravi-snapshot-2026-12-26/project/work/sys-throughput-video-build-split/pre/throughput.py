"""THROUGHPUT: is system work paying off in faster video work? (Hadi, Dec 25 2026
02:14, H132: system work is allowed only while it shows measured progress --
more video jobs processed, faster -- not paperwork.)

Kanban flow metrics computed from jobs.json timestamps only:
  video_done / video_per_h   video jobs done (right-way reviewed) in the window;
                             code-done is reported apart as awaiting_review
  lead_med_min               median launch -> finished minutes of those jobs
  fix_turn_med_min           median fix start -> verified (its reviewer's finish) for
                             fix/redo video builds verified in the window.
                             A verdict that is a backfill, not a verification --
                             reviewer is a legacy-verdict job, verdict lands
                             over 24h after the job finished, reviewer missing,
                             or verdict before the fix started -- is excluded
                             and named in fix_turn_excluded, never averaged in
                             (SYS-FIX-TURN-LEGACY-VERDICT: RD-AUDIO's legacy
                             backfill read as a 535.6 min fix, Dec 26)
  unit_focus_to_render_min   per unit: jobs.json focus.starts[unit] -> RENDER-<U> start
                             (Unit 1 baseline 97 min: 00:06 -> 01:43 Dec 25); takt_min
                             render start -> next unit's render start
  defects_pre_hadi           shortcut verdicts reached by reviews in the window
  first_round_right_rate     of video builds whose FIRST method verdict landed
                             in the window and which are not a redo round
                             (redo_of set, or id ending -2/-3/...), the share
                             judged right way first time (SYS-BUILDER-
                             SELFPROBE; baseline 06:00-06:41 EST Dec 25 2026:
                             8/12 = 0.67, 4 of the 8 right-ways being
                             method-batch verdicts on earlier builds).
                             Same-timestamp verdicts order by the review
                             job's register position, never by verdict
                             class; a verdict whose review has no finish
                             timestamp windows by the next recorded
                             timestamp (review start/created, then the
                             reviewed job's finish) and is named in
                             first_round_approx_timestamp when it counts in
                             the window; only a verdict with no recorded
                             timestamp anywhere is named in
                             first_round_unwindowed (+ _targets), never
                             silently dropped (SYS-BUILDER-SELFPROBE-2,
                             SYS-REVIEW-TIMESTAMP-WINDOW: 3 timeless
                             reviews hid 2 shortcuts from 07:41-09:39)
  defects_by_hadi            Hadi requests in the window tagged defect: true by the
                             request clerk; untagged ones are shown as unknown
  rework                     redo jobs (redo_of) registered in the window
  system_job_min / system_done  system work in the window (job-minutes overlap)
Verdict per window vs the previous window: improving | flat_or_worse |
insufficient. "improving" needs video jobs/hour >10% up or lead time >10% down
AND no protected number worse: video_per_h not down >20% and first-round
right-way not under 50% (with >= 3 first-round verdicts); a blocked window reads
flat_or_worse with its reasons named (SYS-THROUGHPUT-VERDICT-HONEST, Dec 25 2026); video_flat_2 when video throughput was flat or worse for 2
windows in a row -> the order is to fill the VIDEO lane (decompose code-only
video jobs aimed at the measured video bottleneck). Two lanes, never traded
(Hadi, Dec 25, 2026 14:51): the system lane is never cut for slow video, so no
verdict here ever orders system jobs stopped, held or reduced.

Series: throughput.jsonl (one line per process-reviewer window). Only the
process-reviewer appends (--append); the coordinator reports (--report) the
open window without appending.

Usage: python3 throughput.py [--report|--append] [--now EPOCH] [--json]
"""
import json, math, os, re, statistics, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import focus  # noqa: E402
from drift_check import parse_t, clock  # noqa: E402

SERIES = os.path.join(HERE, "throughput.jsonl")
REBUILD_ERA = parse_t("2026-12-25T00:06")
U1_BASELINE_MIN = 97.0
DEFAULT_WINDOW_S = 2 * 3600
IMPROVE = 0.10        # >10 % better on jobs/hour or lead time = improving
DEFECT_RE = re.compile(r"\b(wrong|defect|broken|bug|reject|mistake|not right|glitch|jump|slant|misalign|off[- ]cent)", re.I)
FINISHED = ("done",)   # Hadi's Definition of Done: done only after a right-way review; code-done is WIP (REV-ROLES defect 5)


def t_start(j):
    return parse_t(j.get("started_at") or j.get("started"))


def t_finish(j):
    # First truthy field wins (the precedence jobsdb's verdict guard now
    # mirrors); bool is not an epoch and -1/0/inf/nan are not finish times
    # (REV-SYS-REVIEW-TIMESTAMP-WINDOW: they windowed exact nowhere).
    v = j.get("finished_at") or j.get("finished") or j.get("closed_at")
    if isinstance(v, bool):
        return None
    t = parse_t(v)
    return t if t is not None and math.isfinite(t) and t > 0 else None


def t_created(j):
    return parse_t(j.get("created_at") or j.get("created") or j.get("registered_at")) or t_start(j)


# Sane verdict-timestamp bounds, shared with jobsdb._finish_time (keep in
# sync; test_verdict_per_job cross-checks guard vs consumer): a verdict
# landed at a real past instant -- not before 2000-01-01 UTC, not more
# than a day of clock skew in the future. An invalid exact/approx source
# falls through to the next recorded timestamp, named approx, or to
# unwindowed -- never exact at a time no window contains.
_VERDICT_TIME_MIN = 946684800.0          # 2000-01-01T00:00:00Z
_VERDICT_TIME_SKEW_S = 86400.0


def _verdict_field_t(j, fields):
    """Epoch of the first truthy field, or None when bool/unparseable/
    non-finite/outside the sane bounds."""
    v = next((j.get(k) for k in fields if j.get(k)), None)
    if v is None or isinstance(v, bool):
        return None
    t = parse_t(v)
    if t is None or not math.isfinite(t) \
            or not (_VERDICT_TIME_MIN <= t <= time.time() + _VERDICT_TIME_SKEW_S):
        return None
    return t


def verdict_time(review, target=None):
    """(epoch, approx) a verdict landed. Exact: the review's finish time.
    Approx, from the next recorded timestamp, never silently out of every
    window (SYS-REVIEW-TIMESTAMP-WINDOW): the review's start/created
    (median review duration 1.9 min live), then the reviewed job's finish
    (median 3.7 min before its review's finish live -- the 3 timeless
    09:01/09:10/09:24 reviews window by their targets' finished_at).
    Every source must be a finite sane timestamp (_verdict_field_t):
    -1/inf/nan/bool/garbage-first-field never read exact or approx.
    (None, False) only when no valid recorded timestamp exists anywhere."""
    if review is not None:
        t = _verdict_field_t(review, ("finished_at", "finished", "closed_at"))
        if t:
            return t, False
        t = _verdict_field_t(review, ("started_at", "started")) \
            or _verdict_field_t(review, ("created_at", "created", "registered_at"))
        if t:
            return t, True
    if target is not None:
        t = _verdict_field_t(target, ("finished_at", "finished", "closed_at"))
        if t:
            return t, True
    return None, False


def _reviewer(byid, rb):
    """The reviewed_by job only when it is a review; a non-review job's
    finish is an unrelated instant, never the verdict's exact time
    (REV-SYS-REVIEW-TIMESTAMP-WINDOW). None -> approx/unwindowed, named."""
    rv = byid.get(rb) if isinstance(rb, str) else None
    return rv if rv is not None and rv.get("type") == "review" else None


def _med(xs):
    return round(statistics.median(xs), 1) if xs else None


LEGACY_RE = re.compile(r"\blegacy\b", re.I)
FIX_TURN_MAX_LAG_S = 24 * 3600   # verdict over this long after finish = backfill


def _is_legacy_reviewer(reviewer):
    """A legacy-verdict job: the LEGACY marker in its id or in the verdict
    fields it wrote (method_verdict / review_verdicts values). No structured
    field exists live (census Dec 26: the one legacy reviewer,
    REV-LEGACY-U3-NO-METHOD-VERDICT, carries all three); task text is never
    read -- an own review's task can mention a legacy job."""
    if not isinstance(reviewer, dict):
        return False
    if LEGACY_RE.search(str(reviewer.get("id") or "")):
        return True
    if LEGACY_RE.search(str(reviewer.get("method_verdict") or "")):
        return True
    rv = reviewer.get("review_verdicts")
    return isinstance(rv, dict) and any(
        isinstance(v, str) and LEGACY_RE.search(v) for v in rv.values())


REDO_SUFFIX = re.compile(r"-([2-9]|\d{2,})$")


def is_redo_round(j):
    """A redo round, not a first attempt: redo_of set, or the Dec 25 register
    convention of a trailing -2/-3/... round suffix on the job id."""
    return bool(j.get("redo_of")) or bool(REDO_SUFFIX.search(str(j.get("id", ""))))


def _verdict_class(v):
    s = str(v or "").strip().lower()
    if s.startswith("right"):
        return "right"
    if "shortcut" in s:
        return "shortcut"
    return None            # unsure/other: never counted (Hadi, Dec 25 00:11)


def first_round_verdicts(reg, kind, t0, t1):
    """First method verdict per video build, counted once, in the window the
    verdict landed. Events come from review jobs' review_verdicts (per-job
    verdicts, Dec 25 03:06); a reviewed build with method_verdict +
    reviewed_by but no review_verdicts entry is the fallback shape. A later
    re-review confirming the same verdict never recounts the build, and a
    redo round (-2/-3, redo_of) is never a first round."""
    jobs = reg.get("jobs", [])
    byid = {j.get("id"): j for j in jobs}
    index = {j.get("id"): i for i, j in enumerate(jobs)}
    # (review finish, review job's register position, order within that
    # review, reviewed job id, verdict class). Sorting on the first three
    # only: a same-timestamp tie breaks by register order, never by target
    # id or verdict class ("right" < "shortcut" alphabetically, which let a
    # same-minute right-way re-review erase a first-round shortcut).
    events = []
    unwindowed = []        # (review register position, review id, target id)
    seen_pairs = {(j.get("id"), target) for j in jobs
                  if isinstance(j.get("review_verdicts"), dict)
                  for target in j["review_verdicts"]}
    for i, j in enumerate(jobs):
        rv = j.get("review_verdicts")
        if isinstance(rv, dict):
            for sub, (target, verdict) in enumerate(rv.items()):
                vc = _verdict_class(verdict)
                if not vc:
                    continue
                t, approx = verdict_time(j, byid.get(target))
                if t:
                    events.append((t, i, sub, target, vc, approx, j.get("id")))
                else:
                    unwindowed.append((i, j.get("id"), target))
        rb = j.get("reviewed_by")
        vc = _verdict_class(j.get("method_verdict"))
        if rb and vc and (not isinstance(rb, str)
                           or (rb, j.get("id")) not in seen_pairs):
            t, approx = verdict_time(_reviewer(byid, rb), j)
            rid = rb if isinstance(rb, str) else repr(rb)
            if t:
                # fallback verdicts of one review order after its
                # review_verdicts entries, then by the build's position
                events.append((t, index.get(rid, i), len(jobs) + i,
                               j.get("id"), vc, approx, rid))
            else:
                # no recorded timestamp anywhere (or no such review job):
                # name it, never drop the verdict silently
                unwindowed.append((index.get(rid, i), rid, j.get("id")))
    first = {}
    for t, _pos, _sub, target, vc, approx, rid in sorted(events, key=lambda e: e[:3]):
        first.setdefault(target, (t, vc, approx, rid))   # earliest verdict is the first round's
    right, shortcut, approx_ids = [], [], []
    for target, (t, vc, approx, rid) in first.items():
        j = byid.get(target)
        if not j or not (t0 < t <= t1):
            continue
        if j.get("type") != "build" or kind.get(target) != "video" or is_redo_round(j):
            continue
        (right if vc == "right" else shortcut).append(target)
        if approx and rid:
            approx_ids.append(rid)   # counted on an approx timestamp: gap named
    n = len(right) + len(shortcut)
    return dict(first_round_n=n, first_round_right=len(right),
                first_round_shortcut=len(shortcut),
                first_round_right_rate=(round(len(right) / n, 3) if n else None),
                first_round_shortcut_ids=sorted(shortcut),
                first_round_approx_timestamp=sorted(set(approx_ids)),
                first_round_unwindowed=sorted({rid for _p, rid, _t in unwindowed if rid}),
                first_round_unwindowed_targets=sorted({t for _p, _r, t in unwindowed if t}))


def compute(reg, t0, t1):
    jobs = reg.get("jobs", [])
    byid = {j.get("id"): j for j in jobs}
    kind = {j.get("id"): focus.job_kind(j, reg) for j in jobs}
    vfin = [j for j in jobs if kind[j["id"]] == "video" and j.get("status") in FINISHED
            and t_finish(j) and t0 < t_finish(j) <= t1]
    leads = [(t_finish(j) - t_start(j)) / 60 for j in vfin if t_start(j) and t_finish(j) >= t_start(j)]
    # fix turnaround: fix/redo video build -> its reviewer's finish.
    # Backfill verdicts (legacy reviewer, verdict >24h after the job
    # finished, missing reviewer, verdict before the fix started) are
    # excluded and named in fix_turn_excluded, never averaged in and never
    # silently dropped (SYS-FIX-TURN-LEGACY-VERDICT).
    turns, fix_excluded = [], []
    for j in jobs:
        if kind[j["id"]] != "video":
            continue
        is_fix = bool(j.get("redo_of")) or re.search(r"FIX|REDO", str(j.get("id", "")).upper()) \
            or re.match(r"\s*(fix|redo)\b", str(j.get("task") or ""), re.I)
        # candidate = verified fix: the module's single verdict classifier,
        # never a substring test -- shortcut prose containing "right"
        # counted as verified (REV-SYS-FIX-TURN-LEGACY-VERDICT)
        if not is_fix or _verdict_class(j.get("method_verdict")) != "right":
            continue
        rb = j.get("reviewed_by")
        reviewer = byid.get(rb) if isinstance(rb, str) and rb else None
        tv, _approx = verdict_time(_reviewer(byid, rb), j)
        if not tv or not (t0 < tv <= t1):
            continue
        tfin = t_finish(j)
        if reviewer is None or _is_legacy_reviewer(reviewer) \
                or not t_start(j) or tv < t_start(j) \
                or (tfin and tv - tfin > FIX_TURN_MAX_LAG_S):
            fix_excluded.append(j["id"])
            continue
        turns.append((tv - t_start(j)) / 60)
    # defects caught before Hadi: shortcut verdicts reached in the window
    pre = 0
    for j in jobs:
        if "shortcut" not in str(j.get("method_verdict") or "").lower():
            continue
        tv, _approx = verdict_time(_reviewer(byid, j.get("reviewed_by")), j)
        if tv and t0 < tv <= t1:
            pre += 1
    by_hadi, defect_unknown = 0, 0
    for r in reg.get("requests", []):
        if str(r.get("from", "hadi")).lower() != "hadi":
            continue
        tr = parse_t(r.get("time"))
        if tr and t0 < tr <= t1:
            if r.get("defect") is True:      # tagged by the request clerk (REV-ROLES defect 7)
                by_hadi += 1
            elif r.get("defect") is None:
                defect_unknown += 1          # untagged: unknown, shown, never counted
    rework = sum(1 for j in jobs if j.get("redo_of") and t_created(j) and t0 < t_created(j) <= t1)
    # system work in the window
    sys_min, sys_done = 0.0, 0
    for j in jobs:
        if kind[j["id"]] != "system" or not t_start(j):
            continue
        a = max(t_start(j), t0)
        b = min(t_finish(j) or (t1 if j.get("status") == "running" else t_start(j)), t1)
        if b > a:
            sys_min += (b - a) / 60
        if j.get("status") in FINISHED and t_finish(j) and t0 < t_finish(j) <= t1:
            sys_done += 1
    # unit focus start -> render start (REV-ROLES defect 6): measured from
    # jobs.json focus.starts[unit] (when the unit became the focus), never from
    # prep jobs run during the previous unit's focus. Takt = render start ->
    # next unit's render start.
    units, rstart = {}, {}
    for j in jobs:
        # a full-unit render job: id RENDER*, exactly one unit, started in the rebuild era, not superseded
        us = focus.item_units(j)
        if not str(j.get("id", "")).upper().startswith("RENDER") or len(us) != 1 or not t_start(j) \
                or t_start(j) < REBUILD_ERA or j.get("status") == "superseded":
            continue
        u = next(iter(us))
        rstart[u] = min(rstart.get(u, t_start(j)), t_start(j))
    for u, rs in rstart.items():
        fs = focus.focus_start(reg, u)
        if fs and rs >= fs:
            units[u] = round((rs - fs) / 60, 1)
    units.setdefault("U1", U1_BASELINE_MIN)
    order = sorted(rstart, key=lambda u: int(u[1:]))
    takt = {f"{a}->{b}": round((rstart[b] - rstart[a]) / 60, 1) for a, b in zip(order, order[1:])}
    awaiting = [j["id"] for j in jobs if kind[j["id"]] == "video" and j.get("status") == "code-done"]
    hours = max((t1 - t0) / 3600, 1e-9)
    waiting = [j["id"] for j in jobs if j.get("status") == "waiting_blender_admission" and kind[j["id"]] == "video"]
    lead = _med(leads)
    bottleneck = (f"Blender slot admission ({len(waiting)} video jobs waiting)" if waiting
                  else (f"video lead time (median {lead} min)" if lead else "no video flow measured"))
    return dict(window_start=t0, window_end=t1, hours=round(hours, 2),
                video_done=len(vfin), video_per_h=round(len(vfin) / hours, 2), lead_med_min=lead,
                fix_turn_med_min=_med(turns), fix_n=len(turns),
                fix_turn_excluded=sorted(fix_excluded),
                unit_focus_to_render_min=units, u1_baseline_min=U1_BASELINE_MIN,
                defects_pre_hadi=pre, defects_by_hadi=by_hadi, defects_untagged=defect_unknown, rework=rework,
                awaiting_review=len(awaiting), takt_min=takt,
                system_job_min=round(sys_min, 1), system_done=sys_done, bottleneck=bottleneck,
                **first_round_verdicts(reg, kind, t0, t1))


def _num(v):
    """Finite real number or None (bools, strings, NaN/inf, huge ints are not measurements)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        f = float(v)
    except (OverflowError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _count(v):
    """Non-negative whole-number count or None (24.5 jobs is not a count)."""
    f = _num(v)
    return f if f is not None and f >= 0 and f == int(f) else None


def flat_or_worse(cur, prev):
    """Video throughput did not improve: jobs/hour not >10 % up AND lead time not >10 % down.
    Unusable numbers (missing, bool, text, NaN/inf) never count as better."""
    c, p, done = _num(cur.get("video_per_h")), _num(prev.get("video_per_h")), _count(cur.get("video_done"))
    up = c is not None and p is not None and done is not None and c > p * (1 + IMPROVE) and done > 0
    cl, pl = _num(cur.get("lead_med_min")), _num(prev.get("lead_med_min"))
    faster = cl is not None and pl is not None and cl < pl * (1 - IMPROVE)
    return not (up or faster)


HONEST_FALL = 0.20     # video_per_h down >20 % window-over-window blocks "improving"
HONEST_FR_MIN_N = 3    # first-round right-way rate judged only with >= 3 first-round verdicts
HONEST_FR_RATE = 0.5   # ... and below 0.5 blocks "improving"


def honesty_blocks(cur, prev):
    """SYS-THROUGHPUT-VERDICT-HONEST (process reviewer 15:41 Dec 25, 2026):
    reasons a window may NOT read "improving" whatever lead time did. Each is
    named in the verdict. video_per_h falling >20 % on the previous window, or
    first-round right-way rate < 0.5 with >= 3 first-round verdicts. n == 0
    (or missing) is "not measured", never a 0.0 rate. Unusable numbers are
    named in `verdict_unmeasured` and block "improving" (fail closed); only an
    absent/None/0 first-round count means "not measured yet" and blocks nothing."""
    reasons, unmeasured = [], []
    c, p = _num(cur.get("video_per_h")), _num(prev.get("video_per_h"))
    if c is None or p is None:
        unmeasured.append("video_per_h")
        reasons.append("video jobs/hour not measured")
    elif p > 0 and c < p * (1 - HONEST_FALL) - 1e-9:
        reasons.append(f"video jobs/hour fell {p:g}->{c:g} ({(c - p) / p:+.0%})")
    raw_n = cur.get("first_round_n")
    n = _count(raw_n)
    if n is not None and n >= HONEST_FR_MIN_N:
        raw_rate, raw_right = cur.get("first_round_right_rate"), cur.get("first_round_right")
        rate, right = _num(raw_rate), _count(raw_right)
        bad = []
        if raw_rate is not None and (rate is None or not 0 <= rate <= 1):
            bad.append(f"first_round_right_rate {str(raw_rate)[:20]!r}")
            rate = None
        if raw_right is not None and (right is None or right > n):
            bad.append(f"first_round_right {str(raw_right)[:20]!r}")
            right = None
        if rate is not None and right is not None and abs(rate - right / n) > 0.01:
            bad.append(f"first-round rate {rate:g} disagrees with {right:g}/{n:g}")
            rate = None
        if bad:
            unmeasured.append("first_round_right_rate")
            reasons.append("first-round right-way unusable: " + "; ".join(bad))
            rate = None
        elif rate is None and right is not None:
            rate = right / n
        elif rate is None:
            unmeasured.append("first_round_right_rate")
            reasons.append("first-round right-way rate not measured")
        if rate is not None and rate < HONEST_FR_RATE:
            got = f"{right:g}/{n:g}" if right is not None else f"{rate:.0%} of {n:g}"
            reasons.append(f"first-round right-way {got} under {HONEST_FR_RATE:.0%}")
    elif raw_n is not None and n is None:
        unmeasured.append("first_round_n")
        reasons.append("first-round verdict count not measured")
    return reasons, unmeasured


def judge(cur, history):
    """history: earlier windows, oldest first. Adds `vs_prev`, `verdict` and
    `verdict_reasons` (why a window is not improving; empty when it is)."""
    cur["verdict_reasons"], cur["verdict_unmeasured"] = [], []
    if not history:
        cur["vs_prev"], cur["verdict"] = None, "insufficient"
        return cur
    prev = history[-1]
    fw = flat_or_worse(cur, prev)
    reasons, unmeasured = honesty_blocks(cur, prev)
    cur["verdict_unmeasured"] = unmeasured
    if fw:
        reasons.insert(0, "video jobs/hour not >10% up and lead time not >10% down")
    # Honest verdict: "improving" only when no protected number got worse.
    # A blocked window reads flat_or_worse and counts toward video_flat_2
    # exactly like any other flat_or_worse window (counting rule unchanged).
    fw = fw or bool(reasons)
    cur["verdict_reasons"] = reasons
    cur["vs_prev"] = "flat_or_worse" if fw else "improving"
    cur["verdict"] = cur["vs_prev"]
    # Two lanes, never traded (Hadi, Dec 25, 2026 14:51): flat video for 2
    # windows is fixed inside the VIDEO lane by decomposing more code-only
    # video work at the measured bottleneck; system job-minutes play no part.
    if fw and prev.get("vs_prev") == "flat_or_worse":
        cur["verdict"] = "video_flat_2"
        cur["order"] = (f"DO NOW: Ravi split the measured video bottleneck ({cur.get('bottleneck', 'unmeasured')}) into code-only video jobs "
                        "for the focus or next unit and register them in jobs.json; the system lane keeps its own jobs. "
                        "Done when the next window's video_per_h or lead time is >10% better.")
    return cur


def read_series(path=SERIES):
    try:
        return [json.loads(l) for l in open(path) if l.strip()]
    except (OSError, ValueError):
        return []


def window(now=None, path=SERIES, reg=None):
    now = now or time.time()
    hist = read_series(path)
    t0 = hist[-1]["window_end"] if hist else now - DEFAULT_WINDOW_S
    reg = reg if reg is not None else json.load(open(os.path.join(HERE, "jobs.json")))
    cur = compute(reg, t0, now)
    cur["t"] = now
    return judge(cur, hist), hist


def line(c):
    u = c["unit_focus_to_render_min"]
    us = ", ".join(f"{k} {v:.0f} min" for k, v in sorted(u.items()))
    return (f"Throughput ({clock(c['window_start'])}-{clock(c['window_end'])}): {c['video_done']} video jobs done "
            f"({c['video_per_h']}/h), lead time median {c['lead_med_min'] if c['lead_med_min'] is not None else '-'} min, "
            f"fix turnaround {c['fix_turn_med_min'] if c['fix_turn_med_min'] is not None else '-'} min"
            f"{'; fix-turn excluded (backfill/missing reviewer): ' + ', '.join(c['fix_turn_excluded']) if c.get('fix_turn_excluded') else ''}; "
            f"focus→render {us} (Unit 1 baseline 97); awaiting review {c.get('awaiting_review', 0)}; defects caught before Hadi {c['defects_pre_hadi']} vs by Hadi "
            f"{c['defects_by_hadi']} (+{c.get('defects_untagged', 0)} untagged, unknown); rework {c['rework']}; "
            f"first-round right-way {c.get('first_round_right', 0)}/{c.get('first_round_n', 0)}"
            f"{' (' + format(c['first_round_right_rate'], '.0%') + ')' if c.get('first_round_right_rate') is not None else ''}"
            f"{'; approx-timestamp verdicts counted: ' + ', '.join(c['first_round_approx_timestamp']) if c.get('first_round_approx_timestamp') else ''}"
            f"{'; unwindowed verdicts (no recorded timestamp): ' + ', '.join(c['first_round_unwindowed']) if c.get('first_round_unwindowed') else ''}; "
            f"system work {c['system_job_min']:.0f} job-min. "
            f"Verdict: {c['verdict']}"
            f"{' (' + '; '.join(c['verdict_reasons']) + ')' if c.get('verdict_reasons') else ''}"
            f"{'; not measured: ' + ', '.join(c['verdict_unmeasured']) if c.get('verdict_unmeasured') else ''}.")


def main(argv):
    now = float(argv[argv.index("--now") + 1]) if "--now" in argv else None
    cur, _ = window(now)
    if "--append" in argv:
        with open(SERIES, "a") as f:
            f.write(json.dumps(cur) + "\n")
    print(json.dumps(cur, indent=1) if "--json" in argv else line(cur))
    if cur.get("order"):
        print(cur["order"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
