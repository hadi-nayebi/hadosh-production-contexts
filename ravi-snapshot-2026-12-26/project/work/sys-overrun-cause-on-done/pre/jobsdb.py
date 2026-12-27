#!/usr/bin/env python3
"""Locked, atomic access to the job register jobs.json (JOBS-LOCK, Dec 24 2026).

Why: two workers saved jobs.json at the same moment (23:49) and corrupted it.
Method: POSIX advisory lock (fcntl.flock) on a sidecar lock file serialises
read-modify-write; the write goes to a temp file in the same directory, is
fsync'd, then os.replace()s the original (atomic rename on POSIX), so readers
never see a half-written file. Standard pattern: Python docs fcntl.flock,
os.replace ("the renaming will be an atomic operation (POSIX requirement)").

Python:
    import jobsdb
    jobsdb.update(lambda d: ...mutate d in place or return new d...)
    d = jobsdb.read()            # shared lock, consistent snapshot
CLI:
    python3 jobsdb.py set JOB key=value [key=value ...]   (value parsed as JSON if it parses, else string)
    python3 jobsdb.py add-json FILE   (FILE: one job dict, a list of jobs, or {"jobs":[...],"requests":[...]};
                                      an existing id is updated (merged), a new id appended)
    python3 jobsdb.py check
"""
import fcntl, json, os, sys, tempfile, time

OPS = os.path.dirname(os.path.abspath(__file__))
PATH = os.environ.get("JOBSDB_PATH", os.path.join(OPS, "jobs.json"))
LOCK_WAIT = float(os.environ.get("JOBSDB_LOCK_WAIT", "30"))


class LockTimeout(RuntimeError):
    pass


def _lock(path, exclusive):
    fd = os.open(path + ".lock", os.O_RDWR | os.O_CREAT, 0o660)
    mode = (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB
    deadline = time.monotonic() + LOCK_WAIT
    while True:  # bounded: gives up at LOCK_WAIT seconds
        try:
            fcntl.flock(fd, mode)
            return fd
        except BlockingIOError:
            if time.monotonic() >= deadline:
                os.close(fd)
                raise LockTimeout(f"jobsdb: lock on {path}.lock not acquired in {LOCK_WAIT:.0f} s")
            time.sleep(0.05)


def _unlock(fd):
    fcntl.flock(fd, fcntl.LOCK_UN)
    os.close(fd)


# Fixed status vocabulary (AUDIT-FIXES-1, Dec 25 2026, audit item B3/#9).
# scheduled = waits only on dependencies, inside focus; held = out of focus or
# waiting its unit's turn (reason in `hold`); running = live worker or
# worker "ravi-slot" + log; code-done = built, awaiting right-way review;
# done = finished and (for build jobs) reviewed right way; superseded = replaced.
STATUSES = ("scheduled", "held", "running", "code-done", "done", "superseded",
            "waiting_blender_admission")
# Fixed type / admission_role vocabulary (SYS-VOCAB-CLOSE, Dec 25 2026,
# rescope of REV-SYS-CI-GREEN-U3-3): three rounds of test_drift spelling
# lists kept missing the next free-text word ('draft' typed on a gate id,
# admission_role 'film-gate' / 'film_gate_maybe' counted as film proof by
# a loosened classifier). Closing the vocabulary here, at the write edge,
# makes the test enumeration complete over every value the register can
# hold. Exact spellings only: no case/space/separator variants, no lists.
# A job with no `type` key at all stays valid (history/fixtures; a
# typeless gate-shaped id classifies as neither in drift_check, so it is
# not a proof hole) -- but a present type must be one of these, and a
# present admission_role (None included) must be render or film_gate.
TYPES = ("build", "ops", "research", "publish", "review", "research+build")
ADMISSION_ROLES = ("render", "film_gate")
# Lane vocabulary (SYS-STARTED-KIND-AT-LAUNCH, Dec 26 2026): kind is
# exactly video (makes/checks film) or system (improves production);
# focus.job_kind honours only these two spellings and silently infers
# for anything else, so a present kind outside the pair is refused at
# the write edge like type. Absent kind stays valid on scheduled/held
# history; entering running/code-done/done requires it (below).
KINDS = ("video", "system")
SKILL_ROOT = "~/workspace/custom-skills/"


TIME_FIELDS = ("started_at", "finished_at", "started", "finished", "queued_at", "closed_at",
               "created_at", "created", "registered_at", "slot_acquired")


def norm_time(v):
    """One timestamp form on write (REV-ROLES defect 3): ISO 8601 with seconds and
    the America/New_York offset, e.g. 2026-12-25T01:45:00-05:00. Accepts every
    shape the register held (fractional seconds, Z, +00:00, ' EST', space
    separator, naive = EST). Unparseable values are returned unchanged."""
    import datetime as _dt, re as _re
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("America/New_York")
    if not isinstance(v, str) or not v.strip():
        return v
    s = v.strip()
    if s.endswith((" EST", " EDT")):
        s = s[:-4]
    try:
        x = _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return v
    if x.tzinfo is None:
        x = x.replace(tzinfo=tz)
    return x.astimezone(tz).replace(microsecond=0).isoformat()


FUTURE_SKEW_S = 300  # clock-skew allowance: stamps <=5 min ahead pass


def _stamp_epoch(v):
    """Epoch seconds for a timestamp value in any register shape (ISO
    string, epoch int/float), or None when absent/empty. Raises ValueError
    for a present value that is not a finite time (garbage, bool, NaN)."""
    import math as _math
    if v is None or (isinstance(v, str) and not v.strip()):
        return None
    if isinstance(v, bool):
        raise ValueError("boolean is not a timestamp")
    if isinstance(v, (int, float)):
        try:
            finite = _math.isfinite(v)
        except OverflowError:
            raise ValueError("epoch out of range")
        if not finite:
            raise ValueError("non-finite epoch")
        return float(v)
    x = _parse_time(v)
    if x is None and isinstance(v, str):
        # Shapes _finish_time/throughput accept as a finish instant
        # (epoch string, 'YYYY-MM-DD HH:MM UTC'): the gate must parse
        # what the consumer parses, or it names a readable stamp garbage
        # (SYS-TIMESTAMP-ORDER-GATE, Dec 25 2026).
        import datetime as _dt, re as _re
        s = v.strip()
        if _re.fullmatch(r"\d{9,11}(\.\d+)?", s):
            return float(s)
        for fmt in ("%Y-%m-%d %H:%M %Z", "%Y-%m-%dT%H:%M:%S.%f%z"):
            try:
                x = _dt.datetime.strptime(s, fmt)
                break
            except ValueError:
                pass
        if x is not None and x.tzinfo is None:
            from zoneinfo import ZoneInfo
            x = x.replace(tzinfo=ZoneInfo("America/New_York"))
    if x is None:
        raise ValueError("unparseable timestamp")
    return x.timestamp()


def future_stamp_problems(before_jobs, after_jobs, now_epoch=None):
    """Refused: a NEW or CHANGED timestamp more than FUTURE_SKEW_S in the
    future, or a present-but-unparseable one being set (SYS-FUTURE-
    TIMESTAMP-GATE, Dec 25 2026: UTC clock time stamped with a -05:00
    offset put finished_at hours ahead -- REV-DRAFT-PRESET-4 22:01 written
    at 17:42 -- inflating system minutes and making dependents read ready
    early). Every TIME_FIELDS field is guarded: throughput reads
    started_at|started and finished_at|finished|closed_at, and `created`
    carries the same bug live, so guarding only started_at/finished_at
    leaves the spelling evasion open. History-safe: a pre-existing future
    stamp at the same instant (any spelling) is not refused and never
    rewritten; future_stamps() names it for `jobsdb check`. Comparison is
    by instant, so normalize() respelling a stamp is not a change."""
    import time as _time
    now = _time.time() if now_epoch is None else now_epoch
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    out = []
    for j in after_jobs:
        if not isinstance(j, dict):
            continue
        p = prev.get(j.get("id")) or {}
        for k in TIME_FIELDS:
            if k not in j:
                continue
            try:
                after = _stamp_epoch(j[k])
            except ValueError as e:
                try:
                    before = _stamp_epoch(p.get(k))
                except ValueError:
                    before = "garbage"
                if before != "garbage" or p.get(k) != j[k]:
                    out.append(f"{j.get('id')}: {k}={j[k]!r} is not a "
                               f"timestamp ({e}); refusing to set it")
                continue
            if after is None:
                continue
            try:
                before = _stamp_epoch(p.get(k))
            except ValueError:
                before = None
            if before is not None and abs(before - after) < 1:
                continue  # same instant already recorded: history
            if after > now + FUTURE_SKEW_S:
                out.append(f"{j.get('id')}: {k}={j[k]!r} is "
                           f"{(after - now) / 60:.0f} min in the future "
                           f"(allowance {FUTURE_SKEW_S // 60} min); stamps "
                           f"are America/New_York, not UTC with a -05:00 label")
    return out


def future_stamps(d, now_epoch=None):
    """Pre-existing future stamps in the register, named for `jobsdb
    check` (report only: history is never rewritten, and check does not
    fail on them -- a failing check would gate every worker's register
    verification while the stamps age into the past)."""
    import time as _time
    now = _time.time() if now_epoch is None else now_epoch
    out = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict):
            continue
        for k in TIME_FIELDS:
            if k not in j:
                continue
            try:
                t = _stamp_epoch(j[k])
            except ValueError:
                continue
            if t is not None and t > now + FUTURE_SKEW_S:
                out.append(f"{j.get('id')}: {k}={j[k]!r} "
                           f"({(t - now) / 60:.0f} min in the future)")
    return out


# Split timestamp spellings (SYS-TIMESTAMP-ORDER-GATE, Dec 25 2026):
# started/finished are the legacy spellings of started_at/finished_at.
# Consumers disagree on precedence (throughput reads finished_at first,
# _REVIEW_TIME_FIELDS reads finished first), so two spellings carrying
# different instants give two consumers two different durations, and a
# finished earlier than started reads as a negative duration in every
# windowed metric. normalize() canonicalises agreeing spellings to the
# _at field on every write (instants unchanged, like the estimate_min
# migration); disagreeing or unparseable pairs are left exactly as
# recorded. Refusal is transition-based, like the future-stamp gate:
# only a write that adds/changes/removes a start or finish instant is
# judged, so pre-existing bad pairs never block an unrelated edit --
# timestamp_order_issues() names them for `jobsdb check`, never rewrites.
_SPELLING_PAIRS = (("started", "started_at"), ("finished", "finished_at"))


def _concept_values(j, fields):
    """({field: epoch}, {field: raw garbage}) for present non-empty fields."""
    vals, garbage = {}, {}
    for k in fields:
        if k not in j:
            continue
        if type(j[k]) in (int, float) and j[k] == 0:
            continue  # falsy: consumers' `or` chains fall through to the
            # other spelling, so 0 records no instant (test_verdict_per_job)
        try:
            t = _stamp_epoch(j[k])
        except ValueError:
            garbage[k] = j[k]
            continue
        if t is not None:
            vals[k] = t
    return vals, garbage


def _concept_key(j, fields):
    vals, garbage = _concept_values(j, fields)
    return (frozenset(vals.values()),
            frozenset((k, repr(v)) for k, v in garbage.items()))


def _order_issues_for(j):
    """Disagreeing spellings / finished-before-started on one job, named.
    closed_at counts as the finish only when no finished spelling is
    present -- that is exactly when throughput reads it as the finish;
    beside a finished_at it may legitimately differ (closed later)."""
    out = []
    starts, s_garbage = _concept_values(j, ("started", "started_at"))
    finishes, f_garbage = _concept_values(j, ("finished", "finished_at"))
    for k, v in sorted({**s_garbage, **f_garbage}.items()):
        out.append(f"{j.get('id')}: {k}={v!r} is not a timestamp; "
                   f"start/finish order cannot be judged")
    for label, vals in (("start", starts), ("finish", finishes)):
        if len(set(vals.values())) > 1:
            named = ", ".join(f"{k}={j[k]!r}" for k in sorted(vals))
            out.append(f"{j.get('id')}: {label} spellings disagree ({named}); "
                       f"consumers read different instants")
    start = next(iter(set(starts.values())), None) \
        if len(set(starts.values())) == 1 else None
    finish = next(iter(set(finishes.values())), None) \
        if len(set(finishes.values())) == 1 else None
    finish_field = "finished_at" if "finished_at" in finishes else "finished"
    if finish is None and not finishes and not f_garbage:
        closed, c_garbage = _concept_values(j, ("closed_at",))
        if closed:
            finish = next(iter(closed.values()))
            finish_field = "closed_at"
    if start is not None and finish is not None and finish < start:
        out.append(f"{j.get('id')}: {finish_field}={j[finish_field]!r} is "
                   f"{(start - finish) / 60:.1f} min before the start "
                   f"({', '.join(f'{k}={j[k]!r}' for k in sorted(starts))}); "
                   f"negative duration")
    return out


def timestamp_order_problems(before_jobs, after_jobs):
    """Refused: a write that adds/changes/removes a start or finish
    instant and leaves disagreeing spellings, an unparseable stamp, or
    finished earlier than started. Comparison is by instant per concept,
    so normalize() migrating started->started_at at the same instant is
    not a change and history stays history; correcting a bad pair (or
    clearing one side) passes."""
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    out = []
    for j in after_jobs:
        if not isinstance(j, dict):
            continue
        p = prev.get(j.get("id")) or {}
        touched = any(
            _concept_key(p, fields) != _concept_key(j, fields)
            for fields in (("started", "started_at"),
                           ("finished", "finished_at"), ("closed_at",)))
        if touched:
            out.extend(_order_issues_for(j))
    return out


def timestamp_order_issues(d):
    """Pre-existing bad pairs in the register, named for `jobsdb check`
    (report only: history is never rewritten and check does not fail)."""
    out = []
    for j in d.get("jobs", []):
        if isinstance(j, dict):
            out.extend(_order_issues_for(j))
    return out


def _canonicalise_spellings(j):
    """started->started_at, finished->finished_at when the legacy field
    is the only spelling or both carry the same instant. Disagreeing or
    unparseable pairs are left untouched for the gate/check to name."""
    for legacy, canon in _SPELLING_PAIRS:
        if legacy not in j:
            continue
        try:
            legacy_t = _stamp_epoch(j[legacy])
        except ValueError:
            continue
        if legacy_t is None:
            del j[legacy]
            continue
        try:
            canon_t = _stamp_epoch(j.get(canon))
        except ValueError:
            continue
        if type(j.get(canon)) in (int, float) and j.get(canon) == 0:
            canon_t = None  # falsy placeholder, consumers fall through
        if canon_t is None:
            j[canon] = j[legacy]
            del j[legacy]
        elif canon_t == legacy_t:
            del j[legacy]


def normalize(d):
    """Map legacy status spellings and relative skill paths on every write.
    'held: <reason>' -> held + hold=<reason>; 'applied' -> code-done (or done
    when a right-way verdict is recorded); 'custom-skills/x' -> full path."""
    for j in d.get("jobs", []):
        if not isinstance(j, dict):
            continue  # malformed row: gates/validate refuse it by name
        st = j.get("status")
        if isinstance(st, str) and st.startswith("held:"):
            j.setdefault("prev_status", st)
            j["status"] = "held"
            j.setdefault("hold", st.split(":", 1)[1].strip())
        elif st == "applied":
            j.setdefault("prev_status", st)
            v = str(j.get("method_verdict") or "").lower()
            j["status"] = "done" if v.startswith("right") else "code-done"
        sk = j.get("skills")
        if isinstance(sk, str):
            sk = [x.strip() for x in sk.split(",") if x.strip()]
        if isinstance(sk, list):
            out = []
            for x in sk:
                x = str(x)
                if x.startswith("custom-skills/"):
                    x = "~/workspace/" + x
                elif x.startswith("/home/hatch/"):
                    x = "~/" + x[len("/home/hatch/"):]
                elif x.startswith("workspace/custom-skills/"):
                    x = "~/" + x
                elif not x.startswith(("~", "/")) and "/" not in x:
                    x = SKILL_ROOT + x + "/SKILL.md"
                elif not x.startswith(("~", "/")) and os.path.isfile(os.path.expanduser("~/workspace/" + x)):
                    x = "~/workspace/" + x
                out.append(x)
            j["skills"] = out
        dep = j.get("depends_on")
        if isinstance(dep, str):
            j["depends_on"] = [x.strip() for x in dep.split(",") if x.strip()]
        # One estimate field (OPS-RULES-0155, Dec 25 2026): est_min. Legacy
        # estimate_min is migrated on every write, then rejected by validate().
        if "estimate_min" in j:
            legacy = j.pop("estimate_min")
            if j.get("est_min") in (None, ""):
                j["est_min"] = legacy
        for k in TIME_FIELDS:
            if k in j:
                j[k] = norm_time(j[k])
        _canonicalise_spellings(j)
    _copy_review_verdicts(d)
    return d


def _reviewed_ids(j):
    r = j.get("reviews")
    if isinstance(r, str):
        r = [x.strip() for x in r.split(",") if x.strip()]
    return [x for x in (r or []) if isinstance(x, str)]


def _bucket(v):
    v = str(v or "").strip().lower()
    if not v:
        return ""
    if v.startswith("mixed"):       # before shortcut/right: "mixed: 1 right way, 3 shortcut"
        return "mixed"
    if v.startswith("right"):
        return "right"
    if "shortcut" in v or "wrong" in v:
        return "shortcut"
    return v


_REVIEW_TIME_FIELDS = ("finished", "finished_at", "closed_at", "started_at", "started",
                       "created_at", "created", "registered_at")


def _parse_time(v):
    import datetime as _dt
    if not isinstance(v, str) or not v.strip():
        return None
    s = v.strip()
    if s.endswith((" EST", " EDT")):
        s = s[:-4]
    try:
        x = _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if x.tzinfo is None:
        from zoneinfo import ZoneInfo
        x = x.replace(tzinfo=ZoneInfo("America/New_York"))
    return x


def _review_order(d):
    """{review_id: rank}, earliest first. Order is by review finished time
    (started/created when no finish was recorded — 48 of 86 live reviews have
    none). A review with no time at all inherits the latest time of the reviews
    registered before it, so register order breaks the tie and a timeless
    re-review still supersedes an earlier copied verdict."""
    import datetime as _dt
    inherited = _dt.datetime.min.replace(tzinfo=_dt.timezone.utc)
    keyed = []
    for i, j in enumerate(d.get("jobs", [])):
        if not isinstance(j, dict) or j.get("type") != "review" \
                or not isinstance(j.get("id"), str):
            continue
        t = next((x for x in (_parse_time(j.get(k)) for k in _REVIEW_TIME_FIELDS) if x), None)
        if t is None:
            t = inherited
        else:
            inherited = max(inherited, t)
        keyed.append((t, i, j["id"]))
    return {rid: rank for rank, (_, _, rid) in enumerate(sorted(keyed))}


def _given_verdict(review, rid):
    """The verdict a review gives job rid: its per-job entry, else its single
    method_verdict. A "mixed ..." summary gives nothing. None = no verdict."""
    rv = review.get("review_verdicts") if isinstance(review.get("review_verdicts"), dict) else {}
    if rv.get(rid):
        return rv[rid]
    single = review.get("method_verdict")
    if single and _bucket(single) != "mixed":
        return single
    return None


def _latest_giving(d, order=None):
    """{job_id: (review, verdict)}: the latest review, in verdict order, that
    gives the job a verdict. The latest review of a revision is the verdict of
    record (Gerrit resets votes on a new patchset; REV-U2-STRIP section 2)."""
    order = _review_order(d) if order is None else order
    latest = {}
    for j in d.get("jobs", []):
        if j.get("type") != "review":
            continue
        for rid in _reviewed_ids(j):
            v = _given_verdict(j, rid)
            if v and (rid not in latest or order[j["id"]] > order[latest[rid][0]["id"]]):
                latest[rid] = (j, v)
    return latest


def review_verdict_problems(d):
    """Refused when (a) a review's review_verdicts hold more than one bucket and
    it also sets a single method_verdict that is not "mixed ..." (JOBSDB-VERDICT-
    PER-JOB, Dec 25 2026), or (b) ANY covered job reads a different bucket from
    what its latest covering review gives it (JOBSDB-REREVIEW, REV-U2-STRIP
    section 2: the old check only looked at jobs whose reviewed_by was that
    review, so a re-review that could not land its verdict disagreed silently —
    live case REV-ROLES-FIX vs three superseded shortcut jobs). Resolve (b) by
    per-job review_verdicts on the latest review, or by aligning the verdict."""
    bad = []
    byid = {j.get("id"): j for j in d.get("jobs", [])}
    for j in d.get("jobs", []):
        if j.get("type") != "review":
            continue
        single = j.get("method_verdict")
        rv = j.get("review_verdicts") or {}
        if not isinstance(rv, dict):
            bad.append(f"{j['id']}: review_verdicts must be a {{job_id: verdict}} object")
            continue
        if single and _bucket(single) != "mixed" \
                and len({_bucket(v) for v in rv.values() if v}) > 1:
            bad.append(f"{j['id']}: single method_verdict {single!r} on a review with mixed review_verdicts")
    for rid, (rev, v) in _latest_giving(d).items():
        t = byid.get(rid)
        if t is None or not t.get("method_verdict"):
            continue
        if _bucket(t["method_verdict"]) != _bucket(v):
            bad.append(f"{rid}: reads {t['method_verdict']!r} (reviewed_by {t.get('reviewed_by')!r}) "
                       f"but latest covering review {rev['id']} gives {v!r}; give per-job "
                       f"review_verdicts on {rev['id']} or align the verdict")
    return bad


def _copy_review_verdicts(d):
    """A review job that names `reviews` writes a verdict onto each reviewed job
    (dashboard lesson Dec 25 01:53: a verdict left on the review job alone reads
    unreviewed). Per-job verdicts come from the review's `review_verdicts`
    {job_id: verdict}; a single method_verdict is the fallback for jobs not listed
    there ("mixed ..." singles are never copied).
    The target records verdict_copy {by, value} (JOBSDB-VERDICT-PER-JOB, Dec 25
    2026). Reviews are applied in verdict order (_review_order: finished time,
    register order for timeless reviews). A review may overwrite only a verdict
    that is still exactly what an earlier-or-same review copied (cur ==
    verdict_copy.value): so a re-review supersedes the earlier review's verdict
    and a review may revise its own (JOBSDB-REREVIEW, REV-U2-STRIP section 2).
    It never overwrites a hand edit (cur differs from the copy record), a legacy
    verdict with no copy record, or a later review's copy; a disagreement left
    standing is flagged by review_verdict_problems, never silent."""
    byid = {j["id"]: j for j in d.get("jobs", [])
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    order = _review_order(d)
    reviews = sorted((j for j in d.get("jobs", [])
                      if isinstance(j, dict) and j.get("type") == "review"
                      and isinstance(j.get("id"), str)),
                     key=lambda j: order[j["id"]])
    for j in reviews:
        for rid in _reviewed_ids(j):
            t = byid.get(rid)
            if t is None or t is j:
                continue
            v = _given_verdict(j, rid)
            if not v:
                continue
            cur = t.get("method_verdict")
            rec = t.get("verdict_copy") if isinstance(t.get("verdict_copy"), dict) else None
            if not cur:
                ok = True
            elif rec and cur == rec.get("value") and rec.get("by") in order \
                    and order[rec["by"]] <= order[j["id"]]:
                ok = cur != v or t.get("reviewed_by") != j["id"]   # supersede / revise own
            else:
                ok = False             # hand edit, legacy copy, or later review: never overwrite
            if ok:
                t["method_verdict"] = v
                t["reviewed_by"] = j["id"]
                t["verdict_copy"] = {"by": j["id"], "value": v}


_FINISH_TIME_FIELDS = ("finished_at", "finished", "closed_at")
# Sane verdict-timestamp bounds, shared with throughput.verdict_time (keep
# the two in sync; test_verdict_per_job cross-checks guard vs consumer over
# the shape matrix): a review finish is a real past instant -- not before
# 2000-01-01 UTC, not more than a day of clock skew in the future. Outside
# that, -1/0/inf/nan/1/1e308/year-9999 all window nowhere and the verdict
# falls out of every throughput window unnamed (REV-SYS-REVIEW-TIMESTAMP-
# WINDOW, Dec 25 2026).
_VERDICT_TIME_MIN = 946684800.0          # 2000-01-01T00:00:00Z
_VERDICT_TIME_SKEW_S = 86400.0


def _valid_verdict_epoch(t):
    import math as _math
    return t is not None and _math.isfinite(t) \
        and _VERDICT_TIME_MIN <= t <= time.time() + _VERDICT_TIME_SKEW_S


def _finish_time(j):
    """Valid finish timestamp, with throughput.t_finish's exact precedence:
    the FIRST truthy of finished_at/finished/closed_at is the value read
    (a garbage/bool/-1/inf first field is not skipped for a valid second
    one -- guard and consumer must read the same field). Shapes are the
    ones drift_check.parse_t accepts: ISO forms and epoch numbers/strings.
    None when absent, bool, unparseable, non-finite or outside the sane
    bounds above."""
    import datetime as _dt, re as _re
    v = next((j.get(k) for k in _FINISH_TIME_FIELDS if j.get(k)), None)
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        try:
            t = float(v)
        except OverflowError:
            return None     # huge int: not a finish instant, never crash
    elif isinstance(v, str) and _re.fullmatch(r"\d{9,11}(\.\d+)?", v.strip()):
        t = float(v.strip())
    else:
        parsed = _parse_time(v)
        if parsed is None and isinstance(v, str):
            s = v.strip()
            if s.endswith((" EST", " EDT")):
                s = s[:-4]
            for fmt in ("%Y-%m-%d %H:%M %Z", "%Y-%m-%dT%H:%M:%S.%f%z"):
                try:
                    parsed = _dt.datetime.strptime(s, fmt)
                    break
                except ValueError:
                    pass
            if parsed is not None and parsed.tzinfo is None:
                from zoneinfo import ZoneInfo
                parsed = parsed.replace(tzinfo=ZoneInfo("America/New_York"))
        t = parsed.timestamp() if parsed is not None else None
    return t if _valid_verdict_epoch(t) else None


def _finish_field(j):
    """(field, value) of the first truthy finish field, for naming it."""
    for k in _FINISH_TIME_FIELDS:
        if j.get(k):
            return k, j.get(k)
    return None, None


def _verdict_nonempty(v):
    if isinstance(v, dict):
        return any(str(x or "").strip() for x in v.values())
    return bool(str(v or "").strip())


def verdict_timestamp_problems(before_jobs, after_jobs):
    """Refused: a NEW or CHANGED review verdict with no finished_at
    (SYS-REVIEW-TIMESTAMP-WINDOW, Dec 25 2026). Throughput windows a verdict
    by its review's finish time; REV-U2-BUILDER-HIDE-CARRIER,
    REV-U2-BUILDER-HIDE-CARRIER-2 and REV-U2-BUILDER-CAMERA-KEYS wrote
    review_verdicts with no timestamp at all and fell out of the 07:41-09:39
    window, reporting first-round 3/3 right while two shortcuts landed in it.
    Validate at the write edge (schema validation at ingestion; a record
    missing its event timestamp is rejected, never dropped downstream).
    Transition-based, like the redo-chain cap: a verdict already in the
    register and unchanged is history and never refused here; only a verdict
    this write adds or changes (review_verdicts on any job type, since
    throughput consumes it regardless of type; method_verdict on a review;
    a hand-written method_verdict on a reviewed job) must carry a parseable
    finished_at/finished/closed_at -- on the review itself, or, for a
    target's method_verdict, on the reviewed_by review. A target verdict
    normalize() copies from a verdict the review already gave before this
    write is derived history, not a new write. Clearing a verdict is a
    change too: it needs the timestamp recorded, never a timeless erasure.
    The timestamp VALUE is validated in every accepted shape with the
    consumer's first-truthy-field precedence (_finish_time), and the
    reviewed_by job must actually be a review: -1/inf/nan/0/bool/garbage-
    first-field and a non-review reviewer all windowed exact at a time no
    window contains, or at an unrelated job's finish (REV-SYS-REVIEW-
    TIMESTAMP-WINDOW, Dec 25 2026)."""
    bad = []
    before = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    after = {j.get("id"): j for j in after_jobs if isinstance(j, dict)}
    for j in after_jobs:
        if not isinstance(j, dict) or not j.get("id"):
            continue
        prev = before.get(j["id"], {})
        rv_changed = prev.get("review_verdicts") != j.get("review_verdicts") and (
            _verdict_nonempty(prev.get("review_verdicts"))
            or _verdict_nonempty(j.get("review_verdicts")))
        if rv_changed and _finish_time(j) is None:
            k, v = _finish_field(j)
            bad.append(f"{j['id']}: review_verdicts written without a valid "
                       f"finished_at (first set of finished_at/finished/closed_at "
                       f"must be a finite sane timestamp; got {k}={v!r}); "
                       f"throughput cannot window it")
        mv_changed = prev.get("method_verdict") != j.get("method_verdict") and (
            _verdict_nonempty(prev.get("method_verdict"))
            or _verdict_nonempty(j.get("method_verdict")))
        became_review = prev.get("type") != "review" and j.get("type") == "review" \
            and _verdict_nonempty(j.get("method_verdict"))
        if not (mv_changed or became_review):
            continue
        if j.get("type") == "review":
            if _finish_time(j) is None:
                k, v = _finish_field(j)
                bad.append(f"{j['id']}: method_verdict written without a valid "
                           f"finished_at (first set of finished_at/finished/closed_at "
                           f"must be a finite sane timestamp; got {k}={v!r}); "
                           f"throughput cannot window it")
            continue
        # target job: the verdict windows by its reviewer's finish time;
        # the reviewer must be a review job, never any job with a finish
        rb = j.get("reviewed_by")
        reviewer = after.get(rb) if isinstance(rb, str) else None
        if reviewer is not None and reviewer.get("type") == "review" \
                and _finish_time(reviewer) is not None:
            continue
        prev_reviewer = before.get(rb) if isinstance(rb, str) else None
        if prev_reviewer is not None and prev_reviewer.get("type") == "review" \
                and j.get("method_verdict") \
                and _given_verdict(prev_reviewer, j["id"]) == j["method_verdict"]:
            continue    # copy of a verdict already given before this write
        if reviewer is not None and reviewer.get("type") != "review":
            why = f"reviewed_by {rb!r} is type {reviewer.get('type')!r}, not a review"
        elif reviewer is not None:
            k, v = _finish_field(reviewer)
            why = f"reviewed_by {rb!r} has no valid finished_at (got {k}={v!r})"
        else:
            why = f"reviewed_by {rb!r} names no review job"
        bad.append(f"{j['id']}: method_verdict written without a valid finished_at "
                   f"on its review ({why}); throughput cannot window it")
    return bad


# Register entry gate (SYS-REGISTER-CLAIMPROOF-AT-ENTRY, Dec 25 2026).
# Cause: the standards auditor caught, twice in one evening, jobs that had
# become READY (scheduled, dependencies done -- no write happens at that
# moment) with an incomplete claim_proof, and jobs set running with no
# worker; Ravi hand-filled them (a patch). The write-time gate below makes
# both states unreachable for anything written from now on:
#  * a job ENTERING a not-finished status (new id, or status changed to
#    scheduled/held/waiting_blender_admission/running/code-done) must carry
#    a complete claim_proof -- the auditor's own predicate,
#    focus.claim_proof_problems(..., register=True), so the two can never
#    disagree; scheduled/held are included because a dependency finishing
#    or a trigger being met makes them ready with no write to gate;
#  * an unfinished job whose claim_proof was complete may not be edited
#    into an incomplete one (weakening);
#  * a job entering `running` needs a non-empty string `worker`, and a
#    running job may not lose its worker.
# Out of scope (named, not silent): jobs already in a not-finished status
# with an incomplete claim_proof before this gate (53 legacy held/waiting
# jobs on Dec 25 19:45) are grandfathered until they change status; other
# field edits on them pass. done/superseded never checked. validate()
# stays history-safe (fixtures and the live file load unchanged); the
# gate runs only in update(), on the before/after diff.
ENTRY_STATUSES = ("scheduled", "held", "waiting_blender_admission", "running", "code-done")


def entry_problems(before_jobs, d):
    import focus as _focus
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    out = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict):
            continue
        st = j.get("status")
        if st not in ENTRY_STATUSES:
            continue
        p = prev.get(j.get("id"))
        entering = p is None or p.get("status") != st
        bad = _focus.claim_proof_problems(j, d, register=True)
        if bad:
            if entering:
                out.append(f"{j['id']}: cannot enter {st} without complete "
                           f"claim_proof: {'; '.join(bad)}")
            elif not _focus.claim_proof_problems(p, d, register=True):
                out.append(f"{j['id']}: edit would make its complete "
                           f"claim_proof incomplete: {'; '.join(bad)}")
        if st == "running":
            w = j.get("worker")
            if not (isinstance(w, str) and w.strip()):
                if entering:
                    out.append(f"{j['id']}: cannot enter running without a "
                               f"non-empty string worker (got {w!r})")
                elif isinstance(p.get("worker"), str) and p.get("worker").strip():
                    out.append(f"{j['id']}: running job may not lose its "
                               f"worker (was {p.get('worker')!r})")
    return out


# Code-done evidence gate (SYS-ARCHIVE-SKILL-GAP-SOURCE, Dec 26 2026).
# Cause: archive repeat_keys worker_build rule 1 (derived numbers/commands,
# x5) and fail-closed-by-name (x4) hit the skill-gap threshold even after
# rule 1 and rule 4 were rewritten as prose -- a builder could still mark
# code-done quoting a number with no reproduction and a check that silently
# passes hostile input, and nothing refused. Fix at the write edge, like
# claim_proof: a build job ENTERING code-done, or entering done from any
# status except code-done/done (every skip-review path: new, scheduled,
# held, waiting_blender_admission, running, superseded), must carry a
# structured `code_done` record:
#   {"derived": [{"claim","source","basis","cwd","command","log"}, ...],
#    "hostile": [{"shape","result"}, ...]}
# derived may be [] only with "derived_none": <reason>; hostile may be []
# only with "hostile_na": <reason>. Each derived entry names its source
# (file+field), basis (window/population/denominator), working folder
# (cwd OPS or PROJ), the exact command in rule-1 form (starts python3,
# bash or AUD; no placeholder, no elision) and a log file that exists.
# Each hostile entry names a shape probed (missing/empty/NaN/wrong-type/
# unhashable/...) and a result that is a refusal by name -- a silent PASS
# result refuses the transition. Wrong-type shapes anywhere in the record
# refuse by name, never crash (the gate obeys fail-closed-by-name itself).
# Re-fire (SYS-RULE1-GAP-REFIRE, Dec 26 2026): rule 1 hit the gap
# threshold again 3 times within 16 minutes of the 08:06 baseline
# (490/479 bucket counts with no stored count command, 23 PASS lines
# quoted over a 22-line log, wrapper wall times claimed over the bare
# command's log) because the gate checked that a command and a log
# EXIST, never that the numbers quoted in the claim are printed in
# that log. Structural fix at the same write edge: every number token
# in a derived claim (standalone integers/decimals; identifier digits
# like f490 or C1 are not extracted, basis numbers stay unbound) must
# appear as a standalone token in the log file, in the printed form
# (726.60 printed does not bind a 726.6 claim; 479 inside 1479 or a
# hash does not bind). A count nobody printed cannot be quoted: store
# the command that prints it, or move the number to basis. Binding
# applies to entries entering code-done/done and to NEW entries added
# to a recorded record; recorded entries are history, never re-judged.
# Redo (SYS-RULE1-GAP-REFIRE-2, Dec 26 2026; REV-SYS-RULE1-GAP-REFIRE
# shortcut): the extractor enumerated only the incident shapes.
# Integer+unit claims (842f, 2x) extracted nothing, decimal+unit
# (775.7s, -24.6px) and e-notation (2e-6, 5.83e-05) bound on integer/
# tail fragments printed for other reasons -- spellings the live claim
# census holds (unit suffixes s/px/x/f/h/u/%, e-notation 12 tokens).
# Number+unit and e-notation are now ONE token in extractor and log
# boundary alike; hash fragments (9e23b4b5, 21ca62df) still extract
# nothing, identifier digits stay unextracted. And the strengthening
# bind silently skipped a new entry whose log was missing when the
# recorded record was already invalid; new entries now validate as a
# record of their own, whatever state the recorded record is in -- a
# skip is a named refusal.
# Redo (SYS-RULE1-GAP-REFIRE-3, Dec 26 2026; REV-SYS-RULE1-GAP-REFIRE-2
# shortcut): round 2's census never inspected its residual bucket, so
# dimension 1280x720 (4 live claims) extracted nothing, slash-unit
# 0.74s/f (1 live claim) bound on the 0.74s fragment, and number/word
# 352/chunk and dotdot-range 0..5 (2 live claims each, residual
# inspected this round) bound on a fragment or one endpoint.
# Dimension, slash-unit, number/word and dotdot-range are now ONE
# token in extractor and log boundary alike. And strengthening
# validated new DERIVED entries only: a silent-PASS or wrong-shape
# HOSTILE entry appended to an already-invalid record was accepted.
# Every new entry kind now validates as a record of its own, whatever
# state the recorded record is in, and a changed record/container
# that is not an object/list refuses by name -- a skip is a named
# refusal, one entry kind over included.
# Copied-record deadlock (SYS-CODEDONE-COPIED-RECORD-BIND, Dec 26
# 2026): U3-COMPARE-HARDEN-2 was registered deep-copied from round 1
# including its code_done record, whose claim numbers (13, 352/chunk,
# 7) are not printed in the round-1 logs. Transition binding re-judged
# every entry while monotonicity forbade editing/removing the copied
# ones, so code-done was unreachable even with the redo's own bound
# entries appended -- and the write edge had accepted the copied
# record at registration, creating the deadlock. Entries now bind
# when FIRST recorded (a new job carrying a record, or the first
# record added to an existing job, validates and binds in that edit,
# whatever its status), so an unbound copied record refuses at
# creation instead of deadlocking later; the transition binds only
# entries new in that edit, recorded entries are history.
# Redo (SYS-CODEDONE-COPIED-RECORD-BIND-2, Dec 26 2026;
# REV-SYS-CODEDONE-COPIED-RECORD-BIND shortcut): the own-evidence
# check ran only when zero new entries arrived over history that did
# not bind, so a bound pure copy entered unchanged, and an unbound
# copy entered by appending a duplicate of a copied hostile entry or
# a hostile entry copied from a third job -- zero own evidence in
# all three. The floor is now judged on the whole after-record at
# entering, bound or unbound history alike: a record carrying any
# entry must carry at least one bound derived / valid hostile entry
# present in no other job's record (before or after this edit, so
# deleting the source in the entering edit does not help) -- new to
# this record is not own, and a duplicate of a copied entry is not
# own. An own entry recorded in an earlier edit meets the floor (the
# held-job flow), as does a bound own record recorded while running.
# A reasons-only record (derived_none/hostile_na, no entries) has no
# entry to copy and is judged on its reasons by review.
# History-safe: jobs already code-done/done without the record are
# untouched (legacy code-done still closes to done). Once a record is
# recorded it is monotonic (REV-SYS-ARCHIVE-SKILL-GAP-SOURCE, Dec 26):
# no edit may delete the record or remove a derived/hostile entry, and a
# record that was valid may not be edited into an invalid one --
# strengthening (adding entries) stays allowed, validity alone is not
# monotonicity (a valid-but-emptier record is still weakening). Build-ness
# is read from the before OR after job, so re-typing in the same edit
# cannot evade. Nothing here sits in front of Blender, a draft or
# delivery -- only the register transition to awaiting-review/done.
CODE_DONE_ROOTS = {"OPS": OPS,
                   "PROJ": os.path.expanduser(
                       "~/workspace/projects/section-zero-blender")}
CODE_DONE_TEMPLATE = (
    'code_done={"derived": [{"claim": "<value>", "source": "<file+field>", '
    '"basis": "<window/population/denominator>", "cwd": "OPS", '
    '"command": "python3 jobsdb.py check", "log": "<existing log path>"}], '
    '"hostile": [{"shape": "missing input", '
    '"result": "refused by name: <name>"}]} '
    '(derived [] needs derived_none reason; hostile [] needs hostile_na; '
    'every number in a derived claim must be printed in its log)')


def _cd_str(v):
    return isinstance(v, str) and bool(v.strip())


# Grammar inverted (SYS-RULE1-GAP-REFIRE-4, Ravi rescope Dec 26
# 2026): three rounds enumerated number SHAPES and each missed one
# (unit/e-notation, then dimension/slash-unit, then fraction 32/35
# in 54 live claims binding on its fragments). Stop enumerating:
# every maximal whitespace token containing a digit binds WHOLE as
# printed in its log, and the only way out is the named exemption
# list below (hashes, identifiers, paths), each shape proven
# against the live claim census -- every digit-bearing token in
# recorded claims classified bound or exempt-by-name, none residual
# (work/sys-rule1-gap-refire-4/census.py). A shape nobody listed
# binds whole: the failure direction is stricten (print the token
# or move it to basis), never a fragment quietly binding. Count-
# bearing joined forms are NOT exempt: count42, total27/0,
# arrows19, PASS1130, total-42, total_42, 19B+5C, n=124 all bind.
_CLAIM_STRIP_LEAD = "([{<\"'`#*_=<>~@!?;:,"
_CLAIM_STRIP_TAIL = ")]}>\"'`#*_.,;:!?…"
_CLAIM_EXTS = ("py|json|blend|wav|mp4|mp3|md|log|csv|png|jpe?g|"
               "txt|html|pdf|ya?ml|toml|sh")


def _claim_tokens(claim):
    """Maximal digit-bearing tokens in a claim, surrounding
    punctuation stripped, in order, de-duplicated. A non-string
    claim yields [] here; the structural check refuses it by name."""
    if not isinstance(claim, str):
        return []
    seen = []
    for raw in claim.split():
        tok = raw
        while tok.startswith(("->", "=>")):
            tok = tok[2:]
        tok = tok.lstrip(_CLAIM_STRIP_LEAD).rstrip(_CLAIM_STRIP_TAIL)
        if tok and any(c.isdigit() for c in tok) and tok not in seen:
            seen.append(tok)
    return seen


def _claim_token_exemption(tok, _list=True):
    """Named exemption for one digit-bearing token, or None when it
    binds whole. The list is hashes, identifiers and paths only,
    each shape present in the live claim census; anything else --
    including a name shape nobody listed -- binds (stricten)."""
    import re as _re
    # hash: 8+ hex chars with a digit and a hex letter, optionally
    # truncated with an ellipsis tail (9e23b4b5, e6ecc3aa...4901);
    # shorter hex-like tokens (abc123) bind.
    if _re.fullmatch(r"[0-9a-fA-F]{8,}(?:(?:\.\.\.|…)[0-9a-fA-F]*)?",
                     tok) \
            and _re.search(r"\d", tok) and _re.search(r"[a-fA-F]", tok):
        return "hash"
    # path / filename: a name on disk, not a quoted count
    # (draft/u3/compare.json, draft/u4/, u3_props.blend).
    if "/" in tok and _re.match(r"[A-Za-z~.]", tok) and (
            tok.endswith("/") or _re.search(
                r"\.(?:" + _CLAIM_EXTS + r")$", tok)):
        return "path"
    if _re.fullmatch(r"[A-Za-z][\w-]*\.(?:" + _CLAIM_EXTS + r")", tok):
        return "path"
    # identifier: one letter plus digits (f490, C1, G11, v6), or a
    # census named prefix (rc0, mp4, unit3, python3.11, float64,
    # sha256).
    if _re.fullmatch(r"[A-Za-z]\d+[A-Za-z]?", tok):
        return "identifier"
    if _re.fullmatch(r"(?i:rc|mp|unit|python|float|sha)\d+(?:\.\d+)?",
                     tok):
        return "identifier"
    # job-id: uppercase hyphen/dotdot segments (U3-GEN-C6, LIVE-5,
    # SHA-256, U3-REBIND-C01..C05-BEAD). Lowercase hyphen forms
    # (total-42, slot-1) bind.
    if _re.fullmatch(r"[A-Z][A-Z0-9]*(?:(?:-|\.\.)[A-Z0-9]+)+", tok):
        return "identifier"
    # identifier range: c01-c06, f1305-1318, B0..B3.
    if _re.fullmatch(r"[A-Za-z]\d+[A-Za-z]?(?:-|\.\.)[A-Za-z]?\d+"
                     r"[A-Za-z]?", tok):
        return "identifier"
    # underscore identifier: L5_look, u3_props, L9_probe,
    # test_rules_0155, script_sha256. total_42 binds.
    if _re.fullmatch(r"[A-Za-z]\d+[A-Za-z]?(?:_[A-Za-z]+)+", tok) \
            or _re.fullmatch(r"test(?:_[a-z]+)+_\d+", tok) \
            or _re.fullmatch(r"[a-z]+_sha256", tok):
        return "identifier"
    # identifier/hash/word list: C1/C2/C3, G8/G9/G10/FONT,
    # b31cc73c/e3131006, u3/c04. A pure-number segment (rules/44,
    # total27/0) is a count, so the whole token binds.
    if _list and "/" in tok:
        segs = tok.split("/")
        if len(segs) >= 2 and all(
                _re.fullmatch(r"[A-Za-z]+", s)
                or _claim_token_exemption(s, _list=False)
                for s in segs):
            return "identifier"
    return None


def _claim_numbers(claim):
    """Digit-bearing tokens in a claim that must be printed whole
    in its log, in order, de-duplicated: every maximal token
    containing a digit, minus the named hash/identifier/path
    exemptions (_claim_token_exemption)."""
    return [t for t in _claim_tokens(claim)
            if not _claim_token_exemption(t)]


def _token_printed(tok, text):
    """True when tok appears in text as a whole token: not flanked
    by a letter/digit/underscore, and not joined to more of a
    larger token by . / - + : , % or × (32 does not bind inside
    132, 32/35, 1,479 or 06:27; 40 does not bind inside 40%; 11
    does not bind inside +11; 74 does not bind inside .74).
    Sentence punctuation, brackets, = and ~ are boundaries."""
    start = 0
    while True:
        i = text.find(tok, start)
        if i < 0:
            return False
        j = i + len(tok)
        before = text[i - 1] if i > 0 else ""
        after = text[j] if j < len(text) else ""
        before2 = text[i - 2] if i > 1 else ""
        after2 = text[j + 1] if j + 1 < len(text) else ""
        joiners = "./-,%×"
        ok = not (before.isalnum() or before == "_"
                  or after.isalnum() or after == "_"
                  or before in "+-%"
                  or after in "+-%"
                  or (before == ":" and before2.isdigit())
                  or (after == ":" and after2.isdigit())
                  or (before in joiners
                      and (before2.isalnum() or before2 in joiners))
                  or (before == "." and tok[:1].isdigit())
                  or (after in joiners
                      and (after2.isalnum() or after2 in joiners)))
        if ok:
            return True
        start = i + 1


def _derived_number_problems(i, e, log_path):
    """Claim tokens not printed whole as tokens in the log."""
    nums = _claim_numbers(e.get("claim"))
    if not nums:
        return []
    try:
        with open(log_path, errors="replace") as f:
            text = f.read()
    except OSError as exc:
        return [f"code_done.derived[{i}].log cannot be read to bind "
                f"claim numbers ({exc}); store the command output "
                f"beside the work"]
    missing = [n for n in nums if not _token_printed(n, text)]
    if not missing:
        return []
    return [f"code_done.derived[{i}] claim numbers {missing} not "
            f"printed in {e.get('log')!r}: a count nobody printed "
            f"cannot be quoted -- store the command that prints it "
            f"(and quote the printed form), or move the number to "
            f"basis"]


HOSTILE_REFUSAL_PREFIXES = ("refused", "refuses", "fail",
                            "cannot-judge", "cannot judge")


def _log_path(e):
    """Resolved filesystem path of a derived entry's log, or None."""
    log = e.get("log") if isinstance(e, dict) else None
    if not _cd_str(log):
        return None
    p = os.path.expanduser(log.strip())
    cwd = e.get("cwd")
    if not os.path.isabs(p) and isinstance(cwd, str) \
            and cwd in CODE_DONE_ROOTS:
        p = os.path.join(CODE_DONE_ROOTS[cwd], p)
    return p


def _entry_bind_problems(i, e):
    """Claim numbers of one derived entry not printed in its log.
    Missing/wrong-shape log or claim is the structural check's named
    refusal, never a silent skip here."""
    if not isinstance(e, dict) or not _cd_str(e.get("claim")):
        return []
    p = _log_path(e)
    if p is None or not os.path.isfile(p):
        return []
    return _derived_number_problems(i, e, p)


def code_done_record_problems(rec, bind_numbers=False):
    """Problems with one code_done record; [] when valid. Never raises.
    bind_numbers: also require every claim number printed in its log
    (entering code-done/done; recorded history is never re-judged)."""
    if not isinstance(rec, dict):
        return [f"code_done must be an object, got {type(rec).__name__}"]
    bad = []
    derived = rec.get("derived")
    if not isinstance(derived, list):
        bad.append(f"code_done.derived must be a list, got "
                   f"{type(derived).__name__}")
        derived = []
    if not derived and not _cd_str(rec.get("derived_none")):
        bad.append("code_done.derived is empty and derived_none gives no "
                   "reason (every derived number needs its reproduction, "
                   "or say why there are none)")
    for i, e in enumerate(derived):
        if not isinstance(e, dict):
            bad.append(f"code_done.derived[{i}] must be an object, got "
                       f"{type(e).__name__}")
            continue
        for f in ("claim", "source", "basis"):
            if not _cd_str(e.get(f)):
                bad.append(f"code_done.derived[{i}].{f} missing/empty "
                           f"(got {e.get(f)!r})")
        cwd = e.get("cwd")
        if not isinstance(cwd, str) or cwd not in CODE_DONE_ROOTS:
            bad.append(f"code_done.derived[{i}].cwd must name the working "
                       f"folder OPS or PROJ (got {cwd!r}; no marker means "
                       f"the command runs in the wrong folder)")
        cmd = e.get("command")
        if not _cd_str(cmd):
            bad.append(f"code_done.derived[{i}].command missing/empty "
                       f"(got {cmd!r})")
        else:
            import re as _re
            if not _re.match(r"^(python3|bash|AUD) \S", cmd.strip()):
                bad.append(f"code_done.derived[{i}].command must start "
                           f"python3, bash or AUD plus a real path "
                           f"(got {cmd!r})")
            if ("..." in cmd or "…" in cmd or "<" in cmd or ">" in cmd
                    or "`" in cmd or "TODO" in cmd):
                bad.append(f"code_done.derived[{i}].command carries a "
                           f"placeholder or elision (got {cmd!r}); write "
                           f"the exact command that prints the value")
        log = e.get("log")
        if not _cd_str(log):
            bad.append(f"code_done.derived[{i}].log missing/empty "
                       f"(got {log!r}); store the command output beside "
                       f"the work")
        else:
            p = _log_path(e)
            if not os.path.isfile(p):
                bad.append(f"code_done.derived[{i}].log {log!r} is not an "
                           f"existing file")
            elif bind_numbers and _cd_str(e.get("claim")):
                bad.extend(_derived_number_problems(i, e, p))
    hostile = rec.get("hostile")
    if not isinstance(hostile, list):
        bad.append(f"code_done.hostile must be a list, got "
                   f"{type(hostile).__name__}")
        hostile = []
    if not hostile and not _cd_str(rec.get("hostile_na")):
        bad.append("code_done.hostile is empty and hostile_na gives no "
                   "reason (probe missing/empty/NaN/wrong-type shapes, "
                   "or say why none apply)")
    for i, e in enumerate(hostile):
        if not isinstance(e, dict):
            bad.append(f"code_done.hostile[{i}] must be an object, got "
                       f"{type(e).__name__}")
            continue
        if not _cd_str(e.get("shape")):
            bad.append(f"code_done.hostile[{i}].shape missing/empty "
                       f"(got {e.get('shape')!r})")
        r = e.get("result")
        if not _cd_str(r):
            bad.append(f"code_done.hostile[{i}].result missing/empty "
                       f"(got {r!r})")
        elif not r.strip().lower().startswith(HOSTILE_REFUSAL_PREFIXES):
            bad.append(f"code_done.hostile[{i}] ({e.get('shape')!r}) "
                       f"result {r!r} is not a refusal by name; a check "
                       f"that silently passes hostile input is not done")
    return bad


def _is_build(job):
    types = job.get("type") if isinstance(job, dict) else None
    return isinstance(types, str) and "build" in types.split("+")


def _entries(rec, key):
    v = rec.get(key) if isinstance(rec, dict) else None
    return v if isinstance(v, list) else []


def _removed_entries(before, after):
    """Entries of `before` not present (with multiplicity) in `after`."""
    rest = list(after)
    gone = []
    for e in before:
        for i, a in enumerate(rest):
            if a == e:
                del rest[i]
                break
        else:
            gone.append(e)
    return gone


def _new_entries(before, after):
    """(index, entry) of `after` not present (with multiplicity) in
    `before` -- the entries first recorded by this edit."""
    rest = list(before)
    out = []
    for i, e in enumerate(after):
        for k, b in enumerate(rest):
            if b == e:
                del rest[k]
                break
        else:
            out.append((i, e))
    return out


def _own_evidence(job_id, rec, before_jobs, after_jobs=()):
    """True when `rec` carries an entry present in no other job's
    record, before or after this edit: a bound derived entry or a
    valid hostile entry of this job's own. A record copied whole
    from another job carries none; neither does a duplicate of a
    copied entry or an entry copied from a third job, whenever it
    was appended."""
    others = []
    for pool in (before_jobs, after_jobs):
        for j in pool:
            if isinstance(j, dict) and j.get("id") != job_id:
                others.extend(_entries(j.get("code_done"), "derived"))
                others.extend(_entries(j.get("code_done"), "hostile"))
    for i, e in enumerate(_entries(rec, "derived")):
        if e not in others and isinstance(e, dict) \
                and _cd_str(e.get("claim")) \
                and not _entry_bind_problems(i, e) \
                and _log_path(e) is not None \
                and os.path.isfile(_log_path(e)):
            return True
    for e in _entries(rec, "hostile"):
        if e not in others and isinstance(e, dict) \
                and _cd_str(e.get("shape")) \
                and _cd_str(e.get("result")) \
                and e["result"].strip().lower().startswith(
                    HOSTILE_REFUSAL_PREFIXES):
            return True
    return False


def code_done_problems(before_jobs, d):
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    out = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict):
            continue
        p = prev.get(j.get("id"))
        if not (_is_build(j) or _is_build(p)):
            continue
        st = j.get("status")
        pst = p.get("status") if p is not None else None
        # Transition gate: entering code-done, or entering done from any
        # status except code-done (Ravi's close of a reviewed build) and
        # done itself (history). Every other from-status skips review.
        entering = (st == "code-done" and pst != "code-done") or \
            (st == "done" and pst not in ("code-done", "done"))
        before_rec = p.get("code_done") if p is not None else None
        if entering:
            # Structural validity of the whole record, binding only
            # for entries first recorded in this edit: recorded
            # entries are history, never re-judged (the copied-record
            # deadlock). The own-evidence floor is judged on the
            # whole after-record at entering, bound or unbound
            # history alike (SYS-CODEDONE-COPIED-RECORD-BIND-2: a
            # bound pure copy, a duplicated copied hostile and a
            # third-job hostile all entered with zero own evidence
            # when the floor ran only on zero-new-over-unbound): a
            # record carrying any entry must carry at least one
            # bound derived / valid hostile entry present in no
            # other job's record. Reasons-only records carry no
            # entry to copy; review judges the reasons.
            rec = j.get("code_done")
            bad = code_done_record_problems(rec)
            new_derived = _new_entries(_entries(before_rec, "derived"),
                                       _entries(rec, "derived"))
            new_hostile = _new_entries(_entries(before_rec, "hostile"),
                                       _entries(rec, "hostile"))
            for i, e in new_derived:
                bad.extend(_entry_bind_problems(i, e))
            entries = _entries(rec, "derived") + \
                _entries(rec, "hostile")
            if entries and not _own_evidence(j.get("id"), rec,
                                             before_jobs,
                                             d.get("jobs", [])):
                if not new_derived and not new_hostile:
                    # Zero new over unbound history: name the
                    # unbound recorded entries too (they are history
                    # and may not be edited; the fix is appending
                    # own evidence, below).
                    bad.extend(prob for i, e in
                               enumerate(_entries(rec, "derived"))
                               for prob in _entry_bind_problems(i, e))
                bad.append(
                    "the record carries no entry of this job's own: "
                    "at entering, at least one bound derived or "
                    "valid hostile entry must be present in no other "
                    "job's record -- a copied record alone, a "
                    "duplicate of a copied entry, or an entry copied "
                    "from another job is not own evidence; append "
                    "this job's own bound derived/hostile entry "
                    "(recorded entries are history and may not be "
                    "edited or removed)")
            if bad:
                out.append(f"{j['id']}: cannot enter {st} without valid "
                           f"code-done evidence: {'; '.join(bad)}. "
                           f"Template: {CODE_DONE_TEMPLATE}")
        elif (p is None or "code_done" not in p) and "code_done" in j:
            # First recording: a new job carrying a record, or the
            # first record added to an existing job, validates and
            # binds in this edit whatever its status -- a recorded
            # record is monotonic, so an unbound copied record must
            # refuse here, not deadlock at code-done.
            bad = code_done_record_problems(j.get("code_done"),
                                            bind_numbers=True)
            if bad:
                out.append(f"{j['id']}: code-done evidence refused at "
                           f"recording: {'; '.join(bad)}. A recorded "
                           f"record is monotonic and cannot be edited "
                           f"later, so it must validate and bind when "
                           f"first recorded. "
                           f"Template: {CODE_DONE_TEMPLATE}")
        # Monotonicity: a recorded record never loses the record itself,
        # a derived/hostile entry, or its validity, in any edit.
        if p is None or "code_done" not in p:
            continue
        before, after = p.get("code_done"), j.get("code_done")
        if "code_done" not in j or after is None:
            out.append(f"{j['id']}: recorded code_done evidence may not "
                       f"be deleted (strengthen it, never remove it)")
            continue
        for key in ("derived", "hostile"):
            gone = _removed_entries(_entries(before, key),
                                    _entries(after, key))
            if gone:
                out.append(f"{j['id']}: code_done.{key} entries may not "
                           f"be removed once recorded ({len(gone)} "
                           f"removed; add entries to strengthen, never "
                           f"delete evidence)")
        if after != before and not code_done_record_problems(before):
            bad = code_done_record_problems(after)
            if bad:
                out.append(f"{j['id']}: recorded code_done evidence may "
                           f"not be weakened into an invalid record: "
                           f"{'; '.join(bad)}")
        # New entries of EVERY kind added to a recorded record
        # validate and bind like entries entering code-done (on an
        # entering edit the transition gate above already judged
        # them, so this runs only on non-entering edits), whatever
        # state the recorded record is in (SYS-RULE1-GAP-REFIRE-2: the
        # old isfile guard silently skipped a missing-log new derived
        # entry on an already-invalid record; -3: new hostile entries
        # were not validated at all, so a silent-PASS or wrong-shape
        # hostile entry appended to an invalid record was accepted).
        # A changed record/container that is not an object/list
        # refuses by name too. Recorded entries themselves are
        # history, never re-judged; a bound/valid new entry on an
        # invalid record still passes (repair path).
        if after != before and not entering:
            bad = []
            if not isinstance(after, dict):
                bad.append(f"code_done must be an object, got "
                           f"{type(after).__name__}")
            else:
                for key in ("derived", "hostile"):
                    was = before.get(key) if isinstance(before, dict) \
                        else None
                    if key in after and after[key] != was and \
                            not isinstance(after[key], list):
                        bad.append(f"code_done.{key} must be a list, "
                                   f"got {type(after[key]).__name__}")
                new = {key: _removed_entries(_entries(after, key),
                                             _entries(before, key))
                       for key in ("derived", "hostile")}
                if new["derived"] or new["hostile"]:
                    rec = {}
                    for key, reason in (
                            ("derived", "derived_none"),
                            ("hostile", "hostile_na")):
                        rec[key] = new[key]
                        if not new[key]:
                            rec[reason] = ("strengthening the other "
                                           "entry kind only")
                    bad.extend(code_done_record_problems(
                        rec, bind_numbers=True))
            if bad:
                out.append(f"{j['id']}: new code-done evidence "
                           f"refused: {'; '.join(bad)}. "
                           f"Template: {CODE_DONE_TEMPLATE}")
    return out


# Started/kind-at-launch gate (SYS-STARTED-KIND-AT-LAUNCH, Dec 26 2026).
# Cause (process review window 01:39-03:39 Dec 26): 26/55 done jobs had
# no started_at and 42/55 no kind, all 5 running jobs had neither, so
# throughput lead_med_min rested on a partial sample, system_job_min
# collapsed 271.5 -> 26.9, and drift r_overrun read 0 beside a 42.5 min
# job at est 20 (it skips jobs with no parseable start). Consumers:
# throughput.t_start and drift r_overrun read started_at|started (first
# truthy wins); throughput/focus.job_kind read kind, honouring only
# "video"/"system" and silently inferring otherwise. Fix at the write
# edge, transition-based like the entry/code-done gates: a job ENTERING
# running, code-done or done (new id, or any status change into one --
# running->code-done and code-done->done included, so a legacy unstamped
# job is stamped explicitly at its next transition, never silently
# rewritten) must carry a valid started_at and a kind in KINDS, refused
# by name otherwise. A job already in a gated status may not lose a
# valid started_at/kind it had (weakening); unrelated edits on legacy
# unstamped rows (verdict copies, notes) pass -- history is named by
# `jobsdb check` (started_kind_issues), never rewritten and never
# blocking. scheduled/held/waiting/superseded registration stays open
# without either field, so entries complete before launch. Register
# logic only: nothing here sits in front of Blender, a draft or delivery.
STARTED_KIND_STATUSES = ("running", "code-done", "done")
_START_TIME_FIELDS = ("started_at", "started")


def _start_time(j):
    """Valid start epoch, throughput.t_start's exact precedence: the
    first truthy of started_at/started is the value read (a garbage
    first field is not skipped for a valid second one). None when
    absent, bool, unparseable, non-finite or outside the sane bounds
    _finish_time uses. Never raises."""
    v = next((j.get(k) for k in _START_TIME_FIELDS if j.get(k)), None)
    if v is None:
        return None
    try:
        t = _stamp_epoch(v)
    except (ValueError, OverflowError):
        return None
    return t if _valid_verdict_epoch(t) else None


def _started_kind_missing(j):
    """['started_at', 'kind'] subset this job lacks a valid value for."""
    missing = []
    if _start_time(j) is None:
        missing.append("started_at")
    if j.get("kind") not in KINDS:
        missing.append("kind")
    return missing


def started_kind_problems(before_jobs, d):
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    out = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict):
            continue
        st = j.get("status")
        if st not in STARTED_KIND_STATUSES:
            continue
        p = prev.get(j.get("id"))
        missing = _started_kind_missing(j)
        if not missing:
            continue
        entering = p is None or p.get("status") != st
        if entering:
            detail = "; ".join(
                f"{f}={j.get(f)!r}" if f in j else f"no {f}"
                for f in missing)
            out.append(
                f"{j['id']}: cannot enter {st} without started_at and "
                f"kind ({detail}); stamp started_at (America/New_York "
                f"ISO, the actual launch time) and kind "
                f"({'|'.join(KINDS)}) in the same edit -- throughput "
                f"lead time, system minutes and the overrun check read "
                f"exactly these fields")
        else:
            # Same gated status: refuse only weakening -- losing a valid
            # value the job already had. Legacy unstamped rows keep
            # passing unrelated edits; check names them.
            had = [f for f in missing if f not in _started_kind_missing(p)]
            if had:
                out.append(
                    f"{j['id']}: {st} job may not lose its "
                    f"{' and '.join(had)} (was "
                    f"{', '.join(f'{f}={p.get(f)!r}' for f in had)}); "
                    f"started_at/kind are monotonic once recorded")
    return out


def started_kind_issues(d):
    """Pre-existing running/code-done/done rows missing a valid
    started_at or kind, named for `jobsdb check` (report only: history
    is never rewritten and check does not fail). Returns
    {status: {field: [ids]}}."""
    out = {}
    for j in d.get("jobs", []):
        if not isinstance(j, dict) or j.get("status") not in STARTED_KIND_STATUSES:
            continue
        for f in _started_kind_missing(j):
            out.setdefault(j["status"], {}).setdefault(f, []).append(j.get("id"))
    return out


# Finished-at-on-done gate (SYS-FINISHED-AT-ON-DONE, Dec 26 2026).
# Cause (process review window 03:39-05:39 Dec 26): 20/50 done jobs
# started in-window carried no finished_at (10 video incl.
# DAILY-U3-C4/C5), so throughput video_done counted timestamped
# reviews and missed the builds, video_per_h read 8.5 vs 13.0 and the
# flat-2 order aimed at review lead time. Consumers: throughput.t_finish
# reads finished_at|finished|closed_at, first truthy wins; a missing
# or garbage finish windows the job nowhere, unnamed. Fix at the write
# edge, transition-based like the started/kind gate: a job ENTERING
# done from an existing open status (any status change into done,
# normalize()'s applied->done included) with no finish instant is
# auto-stamped
# finished_at = the write instant (America/New_York ISO) and the stamp
# is named in the write by finished_at_source, so an auto-stamp never
# masquerades as a recorded finish; a closed_at-only finish is stamped
# into finished_at at the same instant (source names closed_at).
# Entering done with a garbage, disagreeing-spellings or future
# (> FUTURE_SKEW_S, the future-stamp gate's allowance -- a pre-existing
# future stamp is history there, but it is not a valid finish here)
# finish refuses by name: auto-overwriting a recorded-but-wrong stamp
# would falsify provenance, so the writer fixes it explicitly.
# A NEW job registered straight into done with no finish refuses by
# name instead: there is no transition instant to stamp, and stamping
# a possibly historical import with the write instant would window it
# in throughput at the wrong time (the same disease, reversed; it
# also keeps the verdict-timestamp gate's refusal for a new review
# carrying a verdict and no finish). A done job may not lose a valid
# finished_at it had (weakening), and
# an auto-stamped finished_at may not be hand-moved while its source
# marker still claims the auto-stamp. Legacy done rows without a
# valid finish pass unrelated edits and are named by `jobsdb check`
# (finished_at_issues), never rewritten. scheduled/code-done
# registration stays open without a finish. Register logic only:
# nothing here sits in front of Blender, a draft or delivery.
FINISHED_AT_AUTO_SOURCE = "auto-stamp: done transition " \
                          "(SYS-FINISHED-AT-ON-DONE)"
FINISHED_AT_CLOSED_SOURCE = "auto-stamp: closed_at " \
                            "(SYS-FINISHED-AT-ON-DONE)"


def _finish_state(j, now_epoch=None):
    """(state, detail) for job j's finish instant, read with
    throughput.t_finish's first-truthy precedence over
    finished_at/finished/closed_at. state is absent (no truthy finish
    field: consumers read no instant), closed_only (only closed_at
    carries a valid instant), valid, invalid (garbage in either
    finished spelling, disagreeing spellings, or a first-truthy value
    outside the sane bounds _finish_time enforces) or future (valid
    shape, more than FUTURE_SKEW_S ahead). Never raises."""
    import time as _time
    now = _time.time() if now_epoch is None else now_epoch
    vals, garbage = _concept_values(j, ("finished", "finished_at"))
    if garbage:
        return "invalid", ", ".join(
            f"{k}={j[k]!r} is not a timestamp" for k in sorted(garbage))
    if len(set(vals.values())) > 1:
        return "invalid", "finish spellings disagree (" + ", ".join(
            f"{k}={j[k]!r}" for k in sorted(vals)) + \
            "); consumers read different instants"
    field, value = _finish_field(j)
    if field is None:
        return "absent", "no finished_at/finished/closed_at"
    t = _finish_time(j)
    if t is None:
        return "invalid", f"{field}={value!r} is not a finite sane " \
                          f"timestamp"
    if t > now + FUTURE_SKEW_S:
        return "future", f"{field}={value!r} is " \
                         f"{(t - now) / 60:.0f} min in the future " \
                         f"(allowance {FUTURE_SKEW_S // 60} min)"
    if field == "closed_at":
        return "closed_only", f"closed_at={value!r} only"
    return "valid", f"{field}={value!r}"


def _ny_iso(epoch):
    import datetime as _dt
    from zoneinfo import ZoneInfo
    return _dt.datetime.fromtimestamp(
        epoch, ZoneInfo("America/New_York")).replace(
            microsecond=0).isoformat()


def stamp_finished_at(before_jobs, d, now_epoch=None):
    """Auto-stamp finished_at on jobs entering done with no finish
    instant (absent -> the write instant; closed_only -> the closed_at
    instant), naming the stamp in finished_at_source. Runs in update()
    after normalize() and before every gate, so the verdict, future
    and order gates judge the stamped write. Returns stamped ids."""
    import time as _time
    now = _time.time() if now_epoch is None else now_epoch
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    stamped = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict) or j.get("status") != "done":
            continue
        p = prev.get(j.get("id"))
        if p is not None and p.get("status") == "done":
            continue    # legacy done rows are named, never rewritten
        state, _detail = _finish_state(j, now)
        if state == "absent" and p is not None:
            j["finished_at"] = _ny_iso(now)
            j["finished_at_source"] = FINISHED_AT_AUTO_SOURCE
            stamped.append(j.get("id"))
        elif state == "closed_only":
            j["finished_at"] = _ny_iso(_finish_time(j))
            j["finished_at_source"] = FINISHED_AT_CLOSED_SOURCE
            stamped.append(j.get("id"))
    return stamped


def finished_at_problems(before_jobs, d, now_epoch=None):
    """Write-edge gate: entering done without a valid finished_at
    (absent reaches here only when stamp_finished_at did not run --
    update() stamps first, so in the write path only invalid/future
    refuse), weakening a done job's valid finish away, or hand-moving
    an auto-stamped finish under its source marker, refuses by name.
    Legacy done rows without a valid finish pass unrelated edits;
    check names them."""
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    out = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict) or j.get("status") != "done":
            continue
        p = prev.get(j.get("id"))
        state, detail = _finish_state(j, now_epoch)
        entering = p is None or p.get("status") != "done"
        if entering:
            if state != "valid":
                out.append(
                    f"{j.get('id')}: cannot enter done without a valid "
                    f"finished_at ({detail}); stamp finished_at "
                    f"(America/New_York ISO, the actual finish time) "
                    f"in the same edit (an existing job transitioning "
                    f"to done may instead leave every finish field "
                    f"absent: the transition auto-stamps it and names "
                    f"the stamp in finished_at_source) -- "
                    f"throughput windows done jobs by exactly this "
                    f"field")
            continue
        prev_state, _ = _finish_state(p, now_epoch)
        if prev_state == "valid" and state != "valid":
            out.append(
                f"{j.get('id')}: done job may not lose its valid "
                f"finished_at (was {p.get('finished_at')!r}, now "
                f"{detail}); finished_at is monotonic once recorded")
        elif prev_state == "valid" and state == "valid" \
                and isinstance(p.get("finished_at_source"), str) \
                and p["finished_at_source"].startswith("auto-stamp") \
                and j.get("finished_at_source") \
                == p.get("finished_at_source") \
                and abs((_finish_time(j) or 0)
                        - (_finish_time(p) or 0)) >= 1:
            out.append(
                f"{j.get('id')}: finished_at was auto-stamped "
                f"({p.get('finished_at')!r}, "
                f"{p.get('finished_at_source')!r}) and may not be "
                f"hand-moved to {j.get('finished_at')!r} while the "
                f"source marker still claims the auto-stamp; update "
                f"or remove finished_at_source in the same edit")
    return out


def finished_at_issues(d, now_epoch=None):
    """Pre-existing done rows without a valid finished_at, named for
    `jobsdb check` (report only: history is never rewritten and check
    does not fail; the write gate stops new ones)."""
    out = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict) or j.get("status") != "done":
            continue
        state, detail = _finish_state(j, now_epoch)
        if state != "valid":
            out.append(f"{j.get('id')}: done without a valid "
                       f"finished_at ({detail})")
    return out


# Long-job split-reason gate (SYS-LONG-JOB-SPLIT-REASON, Dec 26 2026).
# Cause: the atomic-job rule (Hadi Dec 24 15:24: one aspect, edit <=5 min;
# a longer job is split or marked LONG with a measured reason) lived only
# in prose -- scheduled KIT-PREFLIGHT-ARROW-GRAPH est 60 and
# SYS-DAILY-PICTURES-FROM-REGISTER est 30 sat in the register with no
# long_reason/split_into and nothing named them, while lead_med_min
# doubled in the Dec 25 21:39-23:39 window on long jobs overrunning.
# Fix at the write edge, transition-based like the entry/started-kind
# gates: a job with est_min over LONG_JOB_EST_MIN (25) must carry a
# long_reason (non-empty measured reason it cannot split) or a split_into
# list naming the atomic jobs it was split into (entries must exist in
# the register -- declared-but-missing is not a split). A write that
# REGISTERS such a job (new id, any open status), LAUNCHES it (entering
# scheduled/running/waiting_blender_admission), or WEAKENS a justified
# job into an unjustified one (est raised over the threshold, reason
# removed/emptied, split child deleted, est made unreadable) without a
# justification is refused by name. A non-numeric/missing/bool/non-finite
# est_min on such a write refuses by name too -- the rule cannot tell
# whether it splits, and an unreadable estimate is never a pass.
# History-safe: done/superseded are never refused or rewritten, and a
# pre-existing unjustified scheduled/running job (grandfathered) keeps
# passing unrelated edits; `jobsdb check` NAMES every scheduled/running
# offender (long_job_issues, report only, like future stamps) until its
# owner splits it or records the reason. Held/code-done rows are not
# named (parked/awaiting review), but releasing one into
# scheduled/running is gated. Register logic only: nothing here sits in
# front of Blender, a draft or delivery (pipeline freeze).
LONG_JOB_EST_MIN = 25
LONG_JOB_NAMED_STATUSES = ("scheduled", "running")
LONG_JOB_LAUNCH_STATUSES = ("scheduled", "running",
                            "waiting_blender_admission")


def _est_value(j):
    """Finite positive est_min as a number, else None. Bool is not a
    number here (True is not a 1-minute estimate); NaN/inf/huge-float
    refuse. A huge int (10**400) is a real, very long estimate."""
    v = j.get("est_min") if isinstance(j, dict) else None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if isinstance(v, float):
        import math as _math
        if not _math.isfinite(v):
            return None
    return v if v > 0 else None


def _justified(j, ids):
    """True when a long job carries its split justification: a
    long_reason of at least 12 stripped chars (the claim_proof field
    floor; 'x' is filling a field to quiet a finding, not a measured
    reason), or split_into naming >=1 existing other job, no dupes."""
    r = j.get("long_reason")
    if isinstance(r, str) and len(r.strip()) >= 12:
        return True
    s = j.get("split_into")
    if not isinstance(s, list) or not s:
        return False
    if any(not isinstance(x, str) or not x.strip() for x in s):
        return False
    names = [x.strip() for x in s]
    return len(set(names)) == len(names) \
        and j.get("id") not in names \
        and all(x in ids for x in names)


def long_job_problem(j, ids):
    """One named problem string when job j is a long job without a
    justification (or its est_min is unreadable), else None. Status is
    the caller's call; never raises."""
    if not isinstance(j, dict):
        return None
    est = _est_value(j)
    if est is None:
        return (f"{j.get('id')}: est_min {j.get('est_min')!r} is not a "
                f"positive finite number, so the atomic-job rule cannot "
                f"tell whether it splits; set est_min from the brief")
    if est <= LONG_JOB_EST_MIN or _justified(j, ids):
        return None
    return (f"{j.get('id')}: est_min {est} is over "
            f"{LONG_JOB_EST_MIN} with no long_reason (measured reason "
            f"it cannot split) or split_into list naming existing jobs "
            f"(got long_reason={j.get('long_reason')!r}, "
            f"split_into={j.get('split_into')!r}); split it into atomic "
            f"jobs or record why it cannot split")


def long_job_issues(d):
    """Scheduled/running long jobs without justification, named for
    `jobsdb check` (report only: pre-existing rows are never rewritten
    and check does not fail; the write gate stops new ones)."""
    ids = {j.get("id") for j in d.get("jobs", []) if isinstance(j, dict)}
    out = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict) \
                or j.get("status") not in LONG_JOB_NAMED_STATUSES:
            continue
        p = long_job_problem(j, ids)
        if p:
            out.append(p)
    return out


def long_job_problems(before_jobs, d):
    """Write-edge gate: registering, launching or weakening into an
    unjustified long job refuses by name. Grandfathered offenders pass
    unrelated edits (check names them); done/superseded never refused."""
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    before_ids = set(prev)
    after_ids = {j.get("id") for j in d.get("jobs", [])
                 if isinstance(j, dict)}
    out = []
    for j in d.get("jobs", []):
        if not isinstance(j, dict) or j.get("status") in ("done",
                                                          "superseded"):
            continue
        problem = long_job_problem(j, after_ids)
        if problem is None:
            continue
        p = prev.get(j.get("id"))
        if p is None:
            out.append(f"cannot register: {problem}")
        elif j.get("status") in LONG_JOB_LAUNCH_STATUSES \
                and p.get("status") != j.get("status"):
            out.append(f"cannot enter {j.get('status')}: {problem}")
        elif long_job_problem(p, before_ids) is None:
            out.append(f"edit would make it an unjustified long job: "
                       f"{problem}")
        else:
            # Grandfathered offender: unrelated edits pass, but raising
            # the estimate further while unjustified is worsening.
            before_est, after_est = _est_value(p), _est_value(j)
            if before_est is not None and (after_est is None
                                           or after_est > before_est):
                out.append(f"est_min raised on an unjustified long "
                           f"job: {problem}")
    return out


# Estimate-rebase gate (SYS-ESTIMATE-REBASE-REPEAT, Dec 26 2026).
# Cause (process review 07:44): repeat-task estimates never learned from
# the first actual -- U3-REBIND-C01..C05-BEAD est 15/15/30/30/30, actual
# 37.4/33.2/57.1/52.0/51.7 min (111.4 excess video min, same task five
# times); 18 overruns / 234.1 excess min in the 05:39-07:39 window.
# Fix at the write edge, transition-based like the long-job gate: when
# the last measurable done sibling in a job's id family finished over
# ESTIMATE_REBASE_RATIO (1.5) x its own est_min, a sibling whose est_min
# is under that measured actual is STALE. Registering a stale sibling
# (new id, any open status), launching one (entering scheduled/running/
# waiting_blender_admission), or weakening one into staleness by its own
# edit (est lowered, est_rebase_reason removed) refuses by name until
# est_min is rebased to at least the measured actual or an
# est_rebase_reason (>= 12 stripped chars, why this sibling measurably
# differs) is recorded. A sibling finishing in the same edit never
# blocks that edit's other jobs: pre-existing stale siblings pass
# unrelated edits and are NAMED by `jobsdb check`
# (estimate_rebase_issues, report only) until rebased. Done/superseded
# history is never refused or rewritten.
# Family (finite boundary): the id with a chunk token -C<1-2 digits>
# (followed by '-' or end) replaced by -C#, then a trailing round
# suffix -<1-99, no leading zero> replaced by -# (redo_chain.split_id's
# round rule; OPS-RULES-0155 / U1-ARC-123 keep their number), and -#
# appended when not already trailing, so bare, chunk and chunk+round
# spellings all key together (U3-REBIND-C05-BEAD =
# U3-REBIND-C01-BEAD-2; REV-SYS-ESTIMATE-REBASE-REPEAT must-fix: the
# combined spelling keyed apart and a stale redo launched unrefused).
# Unit and REV- prefixes stay in the family key, so U3/U4 and
# build/review never share actuals. Renaming to a new family evades
# by definition (same boundary as the redo-chain cap).
# Last actual: the most recently finished done sibling (finish-time
# precedence finished_at/finished/closed_at, start started_at/started,
# the throughput reads) whose actual and est_min are both readable; if
# that sibling finished within 1.5x its estimate the family has
# learned and nothing is stale. An unreadable candidate est_min is the
# long-job gate's refusal, not this one's. Register logic only:
# nothing here sits in front of Blender, a draft or delivery.
ESTIMATE_REBASE_RATIO = 1.5
ESTIMATE_REBASE_NAMED_STATUSES = ("scheduled", "held")
ESTIMATE_REBASE_LAUNCH_STATUSES = ("scheduled", "running",
                                   "waiting_blender_admission")


def estimate_family(job_id):
    """Id family key: chunk token and round suffix stripped (above).
    A bare base is round 1 of its family (redo_chain.split_id), so it
    keys with its -2/-3 rounds."""
    import re as _re
    x = _re.sub(r"-C\d{1,2}(?=-|$)", "-C#", str(job_id or ""))
    m = _re.match(r"^(.+)-([1-9]\d?)$", x)
    if m:
        return m.group(1) + "-#"
    return x if x.endswith("-#") else x + "-#"


def _start_time(j):
    """Valid start epoch, throughput.t_start precedence (first truthy
    of started_at/started), same sane bounds as _finish_time."""
    v = next((j.get(k) for k in ("started_at", "started") if j.get(k)),
             None)
    if v is None or isinstance(v, bool):
        return None
    return _finish_time({"finished_at": v})


def _job_actual_min(j):
    """(actual_min, finish_epoch) for a done job, else (None, None).
    Actual is finish minus start; a non-positive span is no evidence."""
    if not isinstance(j, dict) or j.get("status") != "done":
        return None, None
    start, finish = _start_time(j), _finish_time(j)
    if start is None or finish is None or finish <= start:
        return None, None
    return (finish - start) / 60.0, finish


def _last_sibling_actual(jobs, candidate):
    """(sibling, actual_min) of the last measurable done sibling in
    candidate's family when it overran past the ratio, else None."""
    fam = estimate_family(candidate.get("id"))
    best = None
    for j in jobs:
        if not isinstance(j, dict) or j.get("id") == candidate.get("id") \
                or estimate_family(j.get("id")) != fam:
            continue
        actual, finish = _job_actual_min(j)
        est = _est_value(j)
        if actual is None or est is None:
            continue
        key = (finish, actual, str(j.get("id")))
        if best is None or key > best[0]:
            best = (key, j, actual, est)
    if best is None or best[2] <= ESTIMATE_REBASE_RATIO * best[3]:
        return None
    return best[1], best[2]


def _rebase_reason_ok(j):
    r = j.get("est_rebase_reason") if isinstance(j, dict) else None
    return isinstance(r, str) and len(r.strip()) >= 12


def estimate_rebase_problem(j, jobs):
    """One named problem string when job j is a stale sibling (above),
    else None. Status is the caller's call; never raises."""
    if not isinstance(j, dict) or not j.get("id"):
        return None
    est = _est_value(j)
    if est is None or _rebase_reason_ok(j):
        return None
    found = _last_sibling_actual(jobs, j)
    if found is None:
        return None
    sibling, actual = found
    if est >= actual:
        return None
    return (f"{j.get('id')}: est_min {est} is stale -- last sibling "
            f"{sibling.get('id')} took {actual:.1f} min against est_min "
            f"{_est_value(sibling)} (over {ESTIMATE_REBASE_RATIO}x), so "
            f"the estimate never learned from the measured actual; "
            f"rebase est_min to at least {actual:.1f} (over "
            f"{LONG_JOB_EST_MIN} also needs long_reason/split_into) or "
            f"record est_rebase_reason saying why this sibling "
            f"measurably differs")


def estimate_rebase_issues(d):
    """Scheduled/held stale siblings, named for `jobsdb check`
    (report only: pre-existing rows are never rewritten and check
    does not fail; the write gate stops new ones)."""
    jobs = [j for j in d.get("jobs", []) if isinstance(j, dict)]
    out = []
    for j in jobs:
        if j.get("status") not in ESTIMATE_REBASE_NAMED_STATUSES:
            continue
        p = estimate_rebase_problem(j, jobs)
        if p:
            out.append(p)
    return out


def estimate_rebase_problems(before_jobs, d):
    """Write-edge gate: registering, launching or weakening into a
    stale sibling estimate refuses by name. A sibling finishing in
    this edit makes pre-existing siblings stale only for naming, never
    a refusal of that edit; grandfathered stale siblings pass
    unrelated edits, but lowering est_min further while stale is
    worsening. Done/superseded never refused."""
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    after = [j for j in d.get("jobs", []) if isinstance(j, dict)]
    out = []
    for j in after:
        if j.get("status") in ("done", "superseded"):
            continue
        problem = estimate_rebase_problem(j, after)
        if problem is None:
            continue
        p = prev.get(j.get("id"))
        if p is None:
            out.append(f"cannot register: {problem}")
        elif j.get("status") in ESTIMATE_REBASE_LAUNCH_STATUSES \
                and p.get("status") != j.get("status"):
            out.append(f"cannot enter {j.get('status')}: {problem}")
        elif estimate_rebase_problem(p, before_jobs) is None:
            # Weakening only by the candidate's own edit: a sibling
            # finishing in this same write is new evidence, not an
            # edit to this job, and must not block closing that
            # sibling. est/reason/status are the fields that can
            # weaken; anything else is an unrelated edit.
            if _est_value(p) != _est_value(j) \
                    or _rebase_reason_ok(p) != _rebase_reason_ok(j):
                out.append(f"edit would make it a stale sibling "
                           f"estimate: {problem}")
        else:
            before_est, after_est = _est_value(p), _est_value(j)
            if before_est is not None and after_est is not None \
                    and after_est < before_est:
                out.append(f"est_min lowered on a stale sibling "
                           f"estimate: {problem}")
    return out


# Code-done review-entry gate (SYS-CODEDONE-REVIEW-ENTRY, Dec 26 2026).
# Cause: Dec 25 21:39 scan found U3-SCREEN-FLOORS code-done since 21:03
# and SYS-CPULOCK-MIGRATE-CALLERS code-done since 21:09, neither with a
# scheduled/running review naming it -- awaiting-review WIP with no
# reviewer registered, discovered only by a later scan. Fix at the write
# edge, transition-based like the entry/code-done-evidence gates: a
# build/research job (research+build composite included; read from the
# before OR after job, so re-typing in the same edit cannot evade)
# ENTERING code-done -- new id, or any status change into it -- is
# refused by name unless a scheduled/running review job lists it in
# `reviews` or a method_verdict is already recorded on it. Registering
# that review in the same update/add-json batch passes, because the
# gate judges the after state of the whole register. Coverage is the
# canonical shape only (worker_ops: a review lists the jobs it reviews
# in `reviews`): exact type "review", status scheduled/running, and
# `reviews` a list of exact non-empty strings naming the job. A string
# `reviews`, a malformed/padded entry beside the name, review_of, a
# REV-<id> id with no list, a done/held review, or a non-review job
# listing it is a near miss, named in the refusal, never coverage --
# verdict copying still parses the legacy string shape, so a done
# review's verdict lands on the target and covers it that way.
# History-safe: a pre-existing code-done job without coverage passes
# unrelated edits and is named by `jobsdb check`
# (code_done_review_issues, report only), never rewritten. But coverage
# once present is monotonic while the job stays code-done: deleting
# the review, finishing/superseding it without a verdict, dropping the
# name from its list, or removing the verdict in an edit that leaves
# the job code-done refuses by name (the same bad state by a second
# write). Review/ops/publish/typeless jobs need no coverage of their
# own. Register-status rule only: nothing here sits in front of
# Blender, a draft or a film check (pipeline freeze).
CODE_DONE_REVIEW_TYPES = ("build", "research")
CODE_DONE_REVIEW_STATUSES = ("scheduled", "running")


def _needs_review_coverage(job):
    t = job.get("type") if isinstance(job, dict) else None
    return isinstance(t, str) and any(
        x in t.split("+") for x in CODE_DONE_REVIEW_TYPES)


def _verdict_recorded(job):
    v = job.get("method_verdict") if isinstance(job, dict) else None
    return isinstance(v, str) and bool(v.strip())


def _review_covers(review, target_id):
    """True only for the canonical coverage shape: exact type review,
    scheduled/running, `reviews` a list of exact non-empty strings
    naming target_id, and not the target itself. Never raises."""
    if not isinstance(review, dict) or review.get("type") != "review" \
            or review.get("status") not in CODE_DONE_REVIEW_STATUSES \
            or review.get("id") == target_id:
        return False
    r = review.get("reviews")
    return isinstance(r, list) and bool(r) and all(
        isinstance(x, str) and x and x == x.strip() for x in r) \
        and target_id in r


def _has_review_coverage(jobs, target):
    return _verdict_recorded(target) or any(
        _review_covers(j, target.get("id")) for j in jobs)


def _coverage_near_misses(jobs, target_id):
    """Review-shaped records that name target_id but do not cover it,
    named so the refusal says exactly what to fix. Never raises."""
    out = []
    for j in jobs:
        if not isinstance(j, dict) or j.get("id") == target_id:
            continue
        r = j.get("reviews")
        named_list = isinstance(r, list) and target_id in r
        padded_list = isinstance(r, list) and any(
            isinstance(x, str) and x.strip() == target_id and x != target_id
            for x in r)
        named_string = isinstance(r, str) and target_id in [
            x.strip() for x in r.split(",")]
        ro = j.get("review_of")
        named_review_of = ro == target_id or (
            isinstance(ro, str) and target_id in [
                x.strip() for x in ro.split(",")])
        if j.get("type") != "review":
            if named_list or named_string:
                out.append(f"{j.get('id')} lists it but is type "
                           f"{j.get('type')!r}, not review")
            continue
        if named_string:
            out.append(f"{j.get('id')} reviews={r!r} is a string, not a "
                       f"list")
        elif named_list and j.get("status") \
                not in CODE_DONE_REVIEW_STATUSES:
            out.append(f"{j.get('id')} lists it but is "
                       f"{j.get('status')}, not scheduled/running")
        elif named_list or padded_list:
            out.append(f"{j.get('id')} reviews={r!r} carries a "
                       f"malformed/padded entry")
        elif named_review_of:
            out.append(f"{j.get('id')} names it in review_of, not "
                       f"reviews")
        elif j.get("id") == f"REV-{target_id}":
            out.append(f"{j.get('id')} is named for it but does not "
                       f"list it in reviews")
    return out


def _coverage_problem(target, jobs, verb):
    near = _coverage_near_misses(jobs, target.get("id"))
    return (f"{target.get('id')}: {verb} without review coverage: no "
            f"scheduled/running review job lists it in reviews (list "
            f"form) and no method_verdict is recorded"
            + (f" (near misses: {'; '.join(near)})" if near else "")
            + f"; register REV-{target.get('id')} (type review, status "
              f"scheduled, reviews=[{target.get('id')!r}]) in the same "
              f"batch, or record the verdict first")


def code_done_review_problems(before_jobs, d):
    """Write-edge gate: entering code-done uncovered, or weakening a
    covered code-done job into an uncovered one, refuses by name.
    Legacy uncovered code-done rows pass unrelated edits (check names
    them); done/superseded history is never judged here. Malformed
    register shapes (jobs not a list, non-object entry, missing/
    non-string/duplicate id) refuse by name here too -- validate()
    refuses them on every write anyway, and this gate must never crash
    or silently skip a row it cannot read. Deleting a code-done
    build/research job outright refuses: close or supersede it, so
    awaiting-review work never vanishes from the register unnamed."""
    raw = d.get("jobs") if isinstance(d, dict) else None
    if not isinstance(raw, list):
        return [f"register jobs must be a list, got "
                f"{type(raw).__name__}; review coverage cannot be judged"]
    out = []
    seen = set()
    for i, j in enumerate(raw):
        if not isinstance(j, dict):
            out.append(f"job #{i} is not an object "
                       f"({type(j).__name__}); review coverage cannot "
                       f"be judged")
        elif not isinstance(j.get("id"), str) or not j["id"].strip():
            out.append(f"job #{i} has no usable id ({j.get('id')!r}); "
                       f"review coverage cannot be judged")
        elif j["id"] in seen:
            out.append(f"duplicate job id {j['id']!r}; review coverage "
                       f"cannot tell the copies apart")
        else:
            seen.add(j["id"])
    if out:
        return out
    jobs = raw
    prev = {j["id"]: j for j in before_jobs
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    for p in before_jobs:
        if isinstance(p, dict) and p.get("status") == "code-done" \
                and _needs_review_coverage(p) \
                and p.get("id") not in seen:
            out.append(f"{p.get('id')}: code-done {p.get('type')} job "
                       f"may not be deleted from the register; close "
                       f"it to done or supersede it so the review "
                       f"record stands")
    for j in jobs:
        if j.get("status") != "code-done":
            continue
        p = prev.get(j.get("id"))
        if not (_needs_review_coverage(j) or _needs_review_coverage(p)):
            continue
        if _has_review_coverage(jobs, j):
            continue
        entering = p is None or p.get("status") != "code-done" \
            or (_needs_review_coverage(j)
                and not _needs_review_coverage(p))
        if entering:
            out.append(_coverage_problem(j, jobs, "cannot enter code-done"))
        elif _has_review_coverage(before_jobs, p):
            out.append(_coverage_problem(
                j, jobs,
                "edit would leave this code-done job"))
    return out


def code_done_review_issues(d):
    """Pre-existing code-done build/research jobs without review
    coverage, named for `jobsdb check` (report only: history is never
    rewritten and check does not fail; the write gate stops new ones
    and stops covered ones being weakened into this state)."""
    raw = d.get("jobs") if isinstance(d, dict) else None
    if not isinstance(raw, list):
        return [f"register jobs must be a list, got "
                f"{type(raw).__name__}; review coverage cannot be judged"]
    jobs = [j for j in raw if isinstance(j, dict)]
    out = []
    for j in jobs:
        if j.get("status") != "code-done" \
                or not _needs_review_coverage(j) \
                or _has_review_coverage(jobs, j):
            continue
        near = _coverage_near_misses(jobs, j.get("id"))
        out.append(f"{j.get('id')}: code-done {j.get('type')} with no "
                   f"scheduled/running review listing it in reviews "
                   f"and no method_verdict recorded"
                   + (f" (near misses: {'; '.join(near)})" if near
                      else ""))
    return out


# Review spelling/shape evidence gate (SYS-UNSEEN-SPELLINGS-GAP-2,
# Dec 26 2026). Round 1 put the census + unseen-plant procedure in
# the worker_review critical list; the gap re-fired at 3 since the
# 08:52:19 baseline (archive rows 201/202/205: REV-SYS-RULE1-GAP-
# REFIRE-2/-3 closed with spelling/shape claims and no structured
# census/plant record), so prose alone did not stop it. Structural
# fix at the register write edge, inverted like the code_done gate:
# detecting a "spelling/shape claim" in review prose would be a
# spelling list (worker_build rule 5), so EVERY review close (and
# every verdict write) declares spelling_shape_evidence -- either
# claim "none" with a reason, or the claimed enumeration with its
# live census (command + cwd + count_outside printed in its log)
# and at least one unseen plant (spelling + outcome vocabulary +
# result). Absent or malformed refuses by name. Transition-based:
# done reviews already in the register are history and pass
# unrelated edits; a valid recorded record is monotonic (removing
# or invalidating it refuses). Review-ness is read from the before
# OR after job, so re-typing in the closing edit cannot evade.
# Register-status rule only: nothing here sits in front of Blender,
# a draft or delivery (pipeline freeze).
SPELLING_SHAPE_TEMPLATE = (
    'spelling_shape_evidence={"claim": "<claimed spelling/shape '
    'enumeration>", "census": {"command": "python3 <census script>", '
    '"cwd": "OPS", "count_outside": 0, "log": "<existing log path>"}, '
    '"unseen_plant": {"spelling": "<unseen spelling/shape>", '
    '"outcome": "refused_by_name", "result": "refused by name: '
    '<name>"}} (or {"claim": "none", "reason": "<why no spelling/'
    'shape enumeration was claimed>"})')
SPELLING_SHAPE_OUTCOMES = ("refused_by_name", "flagged",
                           "accepted_finding", "outside_boundary")


def spelling_shape_record_problems(rec):
    """Problems with one spelling_shape_evidence record; [] when
    valid. Never raises."""
    if not isinstance(rec, dict):
        return [f"spelling_shape_evidence must be an object, got "
                f"{type(rec).__name__}; record {SPELLING_SHAPE_TEMPLATE}"]
    bad = []
    claim = rec.get("claim")
    if not _cd_str(claim):
        return [f"spelling_shape_evidence.claim missing/empty "
                f"(got {claim!r}); record {SPELLING_SHAPE_TEMPLATE}"]
    if claim.strip() == "none":
        if not _cd_str(rec.get("reason")):
            bad.append("spelling_shape_evidence claim is \"none\" but "
                       "reason is missing/empty (say why no spelling/"
                       "shape enumeration was claimed in this review)")
        for k in ("census", "unseen_plant"):
            if k in rec:
                bad.append(f"spelling_shape_evidence claim is \"none\" "
                           f"but {k} is recorded; a claim with census/"
                           f"plant evidence names the claimed "
                           f"enumeration, not \"none\"")
        return bad
    census = rec.get("census")
    if not isinstance(census, dict):
        bad.append(f"spelling_shape_evidence.census must be an object "
                   f"{{command, cwd, count_outside, log}}, got "
                   f"{type(census).__name__} (a claimed spelling/shape "
                   f"set with no live census has not covered the "
                   f"unseen-spellings item)")
    else:
        cmd = census.get("command")
        if not _cd_str(cmd):
            bad.append(f"spelling_shape_evidence.census.command "
                       f"missing/empty (got {cmd!r})")
        else:
            import re as _re
            if not _re.match(r"^(python3|bash|AUD) \S", cmd.strip()):
                bad.append(f"spelling_shape_evidence.census.command "
                           f"must start python3, bash or AUD plus a "
                           f"real path (got {cmd!r})")
            if ("..." in cmd or "…" in cmd or "<" in cmd or ">" in cmd
                    or "`" in cmd or "TODO" in cmd):
                bad.append(f"spelling_shape_evidence.census.command "
                           f"carries a placeholder or elision (got "
                           f"{cmd!r}); write the exact census command")
        cwd = census.get("cwd")
        if not isinstance(cwd, str) or cwd not in CODE_DONE_ROOTS:
            bad.append(f"spelling_shape_evidence.census.cwd must name "
                       f"the working folder OPS or PROJ (got {cwd!r})")
        count = census.get("count_outside")
        if isinstance(count, bool) or not isinstance(count, int) \
                or count < 0:
            bad.append(f"spelling_shape_evidence.census.count_outside "
                       f"must be an integer >= 0 (got {count!r}); it "
                       f"is the census count of spellings/shapes "
                       f"outside the claimed set")
        log = census.get("log")
        if not _cd_str(log):
            bad.append(f"spelling_shape_evidence.census.log "
                       f"missing/empty (got {log!r}); store the census "
                       f"output beside the work")
        else:
            p = _log_path(census)
            if p is None or not os.path.isfile(p):
                bad.append(f"spelling_shape_evidence.census.log "
                           f"{log!r} is not an existing file")
            elif isinstance(count, int) \
                    and not isinstance(count, bool) and count >= 0:
                try:
                    with open(p, errors="replace") as f:
                        text = f.read()
                except OSError:
                    text = ""
                if not _token_printed(str(count), text):
                    bad.append(
                        f"spelling_shape_evidence.census.count_outside "
                        f"{count} is not printed as a token in its log "
                        f"{log!r}; a count nobody printed cannot be "
                        f"quoted (rule 1)")
    plant = rec.get("unseen_plant")
    if not isinstance(plant, dict):
        bad.append(f"spelling_shape_evidence.unseen_plant must be an "
                   f"object {{spelling, outcome, result}}, got "
                   f"{type(plant).__name__} (a review with no unseen "
                   f"plant has not covered the unseen-spellings item)")
    else:
        if not _cd_str(plant.get("spelling")):
            bad.append(f"spelling_shape_evidence.unseen_plant.spelling "
                       f"missing/empty (got {plant.get('spelling')!r}); "
                       f"name the unseen spelling/shape planted")
        outcome = plant.get("outcome")
        if outcome not in SPELLING_SHAPE_OUTCOMES:
            bad.append(f"spelling_shape_evidence.unseen_plant.outcome "
                       f"must be one of {SPELLING_SHAPE_OUTCOMES} "
                       f"(got {outcome!r})")
        result = plant.get("result")
        if not _cd_str(result):
            bad.append(f"spelling_shape_evidence.unseen_plant.result "
                       f"missing/empty (got {result!r})")
        elif outcome == "refused_by_name" and not result.strip() \
                .lower().startswith(HOSTILE_REFUSAL_PREFIXES):
            bad.append(f"spelling_shape_evidence.unseen_plant result "
                       f"{result!r} is not a refusal by name; outcome "
                       f"refused_by_name needs the refusal it printed")
    return bad


def _verdict_written(prev, job):
    """True when this write adds/changes a verdict on the job
    (method_verdict or review_verdicts, non-empty after)."""
    for k in ("method_verdict", "review_verdicts"):
        before = prev.get(k) if isinstance(prev, dict) else None
        after = job.get(k)
        if before != after and _verdict_nonempty(after):
            return True
    return False


def review_spelling_problems(before_jobs, d):
    """Write-edge gate: a review entering done, or writing a verdict,
    without a valid spelling_shape_evidence record refuses by name;
    removing/invalidating a valid recorded record refuses too.
    History (already-done reviews, unrelated edits) passes. Never
    raises on malformed register shapes."""
    raw = d.get("jobs") if isinstance(d, dict) else None
    if not isinstance(raw, list):
        return [f"register jobs must be a list, got "
                f"{type(raw).__name__}; review spelling/shape "
                f"evidence cannot be judged"]
    prev = {j["id"]: j for j in before_jobs
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    out = []
    for j in raw:
        if not isinstance(j, dict) or not isinstance(j.get("id"), str):
            continue    # code-done review-entry gate refuses these
        p = prev.get(j["id"])
        was_review = isinstance(p, dict) and p.get("type") == "review"
        if not (was_review or j.get("type") == "review"):
            continue
        closing = j.get("status") == "done" and (
            p is None or p.get("status") != "done")
        if closing or _verdict_written(p, j):
            if "spelling_shape_evidence" not in j:
                out.append(
                    f"{j['id']}: review "
                    f"{'closing' if closing else 'writing a verdict'} "
                    f"without spelling_shape_evidence; record "
                    f"{SPELLING_SHAPE_TEMPLATE}")
            else:
                out.extend(f"{j['id']}: {prob}" for prob in
                           spelling_shape_record_problems(
                               j.get("spelling_shape_evidence")))
        elif isinstance(p, dict) \
                and "spelling_shape_evidence" in p \
                and not spelling_shape_record_problems(
                    p.get("spelling_shape_evidence")) \
                and ("spelling_shape_evidence" not in j
                     or spelling_shape_record_problems(
                         j.get("spelling_shape_evidence"))):
            out.append(f"{j['id']}: recorded spelling_shape_evidence "
                       f"may not be removed or invalidated; the "
                       f"census + unseen-plant record stands")
    return out


# Prose count evidence gate (SYS-PROSE-COUNT-DRIFT, Dec 26 2026).
# SKILL GAP 'new: prose count drift' seen 6, every row dropped:
# README/report prose counts hand-written beside the evidence drift
# from the numbers the stored logs prove (row 1: report 6 vs table
# 7; row 148: README 'all other 48 rows' vs 53-7=46; rows 209/213:
# census counts drift as sibling jobs land). code_done derived
# claims already bind whole tokens to logs; evidence PROSE was the
# unbound copy. Structural fix at the register write edge, inverted
# like the gates above: detecting a 'derived count' in prose would
# be a spelling list, so EVERY build/research job entering
# code-done (or done skipping code-done) declares
# prose_count_evidence -- either claim "none" with a reason (no
# evidence prose with derived counts; a false none is an explicit
# attestation review can catch), or the evidence prose files, and
# every digit-bearing token in each file (the code_done grammar:
# _claim_numbers, hashes/identifiers/paths already exempt) must be
# printed whole in one of its stored logs or exempted by name with
# a reason (dates, standards constants); an unbound token, a stale
# or reasonless exemption, or a missing file/log refuses by name.
# Census counts bind at code-done against the log stored then;
# later register growth is drift only if the prose claims a live
# count. Transition-based: code-done/done history passes unrelated
# edits; a valid recorded record is monotonic in STRENGTH, not only
# validity (REV-SYS-PROSE-COUNT-DRIFT, Dec 26 2026: a valid bound
# files record replaced by claim none passed, and a prose file
# declared as its own log -- any spelling -- bound every token to
# itself; the gate validated shape/binding, never log-vs-prose
# identity or record strength across edits). So a declared prose
# file is never its own (or another declared prose file's) log,
# judged by file identity, and a valid files record may not be
# replaced by claim none or lose a declared prose entry in any
# edit, entering or not; none->files strengthening stays allowed.
# Strength is judged on the RECORDED shape, never on current
# validity against the mutable prose/log files
# (REV-SYS-PROSE-COUNT-DRIFT-2, Dec 26 2026: once a sibling
# rewrote the README, a log was deleted or an exemption went
# stale, the previous record stopped revalidating and
# files-to-none weakening accepted -- live on
# U4-NAMING-EMPHASIS-AUDIT). A recorded files-form record stays
# files-form and keeps its declared entries (file identity
# where resolvable, declared cwd+path otherwise) whatever the
# files now say; a recorded claim-none may strengthen to files
# or be repaired, never removed or turned bogus; an unchanged
# currently-invalid record passes unrelated edits, and repair
# of an invalid record stays allowed.
# Build/research-ness is read from the before OR after job, so
# re-typing in the entering edit cannot evade. Register-status
# rule only: nothing here sits in front of Blender, a draft or
# delivery.
PROSE_COUNT_TEMPLATE = (
    'prose_count_evidence={"files": [{"path": '
    '"work/<job>/README.md", "cwd": "PROJ", "logs": '
    '["work/<job>/run.log"], "exempt": [{"token": "2026", '
    '"reason": "date"}]}]} (or {"claim": "none", "reason": '
    '"<why no evidence prose carries derived counts>"})')


def _prose_path(entry, key):
    """Resolved path of entry[key] under entry cwd, or None."""
    return _log_path({"log": entry.get(key), "cwd": entry.get("cwd")})


def _file_identity(p):
    """(device, inode) of an existing file, or None. Identity, not
    spelling: ./, ../, absolute, symlinked and hardlinked names of
    one file are the same file."""
    try:
        st = os.stat(p)
    except (OSError, TypeError, ValueError):
        return None
    return (st.st_dev, st.st_ino)


def _prose_entry_identities(rec):
    """{file identity: declared path} for a files record's prose
    entries that resolve to existing files; {} otherwise."""
    out = {}
    files = rec.get("files") if isinstance(rec, dict) else None
    if not isinstance(files, list):
        return out
    for e in files:
        if not isinstance(e, dict):
            continue
        ident = _file_identity(_prose_path(e, "path"))
        if ident is not None:
            out.setdefault(ident, e.get("path"))
    return out


def _prose_record_shape(rec):
    """Recorded strength shape of a prose_count_evidence record:
    "files" (a files key is recorded, whatever its current
    validity), "none" (claim none, padded spelling included),
    or None (no recorded strength to protect; repair allowed).
    Judged from the record alone, never from the mutable
    prose/log files it names."""
    if not isinstance(rec, dict):
        return None
    if "files" in rec:
        return "files"
    claim = rec.get("claim")
    if isinstance(claim, str) and claim.strip() == "none":
        return "none"
    return None


def _prose_declared_entries(rec):
    """[(identity, declared_key, label)] for a files record's
    declared prose entries. Identity is (device, inode) where
    the declared path resolves to an existing file, else None
    and the declared cwd+path names the entry; a malformed
    entry is named by its whole recorded shape."""
    out = []
    files = rec.get("files") if isinstance(rec, dict) else None
    if not isinstance(files, list):
        return out
    for e in files:
        if isinstance(e, dict) and isinstance(e.get("path"), str):
            ident = _file_identity(_prose_path(e, "path"))
            out.append((ident, (repr(e.get("cwd")), e["path"]),
                        e["path"]))
        else:
            try:
                shape = json.dumps(e, sort_keys=True,
                                   default=repr)
            except (TypeError, ValueError):
                shape = repr(e)
            out.append((None, ("malformed", shape), shape))
    return out


def _prose_entries_gone(prev_rec, after_rec):
    """Labels of recorded prose entries with no counterpart in
    the after record, matched by declared cwd+path first, then
    by file identity (a renamed file keeps its entry; a
    byte-identical copy at a new path does not)."""
    pool = _prose_declared_entries(after_rec)
    unmatched = []
    for ident, declared, label in _prose_declared_entries(
            prev_rec):
        hit = next((k for k, a in enumerate(pool)
                    if a[1] == declared), None)
        if hit is None:
            unmatched.append((ident, declared, label))
        else:
            pool.pop(hit)
    gone = []
    for ident, declared, label in unmatched:
        hit = next((k for k, a in enumerate(pool)
                    if ident is not None and a[0] == ident),
                   None)
        if hit is None:
            gone.append(label)
        else:
            pool.pop(hit)
    return gone


def prose_count_record_problems(rec):
    """Problems with one prose_count_evidence record; [] when valid.
    Every digit-bearing token in each declared prose file is bound
    to a stored log or exempted by name. Never raises."""
    if not isinstance(rec, dict):
        return [f"prose_count_evidence must be an object, got "
                f"{type(rec).__name__}; record {PROSE_COUNT_TEMPLATE}"]
    claim = rec.get("claim")
    if claim is not None:
        if not _cd_str(claim) or claim.strip() != "none":
            return [f"prose_count_evidence.claim must be \"none\" "
                    f"(got {claim!r}); a job with evidence prose "
                    f"records its files, not a claim word"]
        bad = []
        if not _cd_str(rec.get("reason")):
            bad.append("prose_count_evidence claim is \"none\" but "
                       "reason is missing/empty (say why no evidence "
                       "prose carries derived counts)")
        if "files" in rec:
            bad.append("prose_count_evidence claim is \"none\" but "
                       "files is recorded; prose with counts records "
                       "its files, not \"none\"")
        return bad
    files = rec.get("files")
    if not isinstance(files, list) or not files:
        return [f"prose_count_evidence.files must be a non-empty "
                f"list, got {type(files).__name__}; record "
                f"{PROSE_COUNT_TEMPLATE}"]
    bad = []
    prose_ids = _prose_entry_identities(rec)
    for i, e in enumerate(files):
        where = f"prose_count_evidence.files[{i}]"
        if not isinstance(e, dict):
            bad.append(f"{where} must be an object, got "
                       f"{type(e).__name__}")
            continue
        if not _cd_str(e.get("path")):
            bad.append(f"{where}.path missing/empty "
                       f"(got {e.get('path')!r})")
        elif e["path"] != e["path"].strip():
            bad.append(f"{where}.path {e['path']!r} is padded; "
                       f"name the exact file")
        cwd = e.get("cwd")
        if not isinstance(cwd, str) or cwd not in CODE_DONE_ROOTS:
            bad.append(f"{where}.cwd must name the working folder "
                       f"OPS or PROJ (got {cwd!r})")
        logs = e.get("logs")
        if not isinstance(logs, list) or not logs:
            bad.append(f"{where}.logs must be a non-empty list of "
                       f"stored log paths, got "
                       f"{type(logs).__name__}; a prose count binds "
                       f"to a stored command log or is removed")
            logs = []
        exempt = e.get("exempt")
        if not isinstance(exempt, list):
            bad.append(f"{where}.exempt must be a list (possibly "
                       f"empty) of {{token, reason}}, got "
                       f"{type(exempt).__name__}")
            exempt = []
        exempt_tokens = []
        for k, x in enumerate(exempt):
            if not isinstance(x, dict):
                bad.append(f"{where}.exempt[{k}] must be an object, "
                           f"got {type(x).__name__}")
                continue
            tok = x.get("token")
            if not _cd_str(tok):
                bad.append(f"{where}.exempt[{k}].token missing/empty "
                           f"(got {tok!r})")
                continue
            if tok in exempt_tokens:
                bad.append(f"{where}.exempt token {tok!r} recorded "
                           f"twice; one named exemption per token")
            exempt_tokens.append(tok)
            if not _cd_str(x.get("reason")):
                bad.append(f"{where}.exempt[{k}] token {tok!r} has "
                           f"no reason; an exemption names why the "
                           f"token is not a derived count (date, "
                           f"standards constant)")
        p = _prose_path(e, "path")
        if p is None or not os.path.isfile(p):
            if _cd_str(e.get("path")):
                bad.append(f"{where}.path {e.get('path')!r} is not "
                           f"an existing file")
            continue
        try:
            with open(p, errors="replace") as f:
                text = f.read()
        except OSError as exc:
            bad.append(f"{where}.path cannot be read ({exc})")
            continue
        log_text = []
        for log in logs:
            if not _cd_str(log):
                bad.append(f"{where}.logs entry missing/empty "
                           f"(got {log!r})")
                continue
            if log != log.strip():
                bad.append(f"{where}.logs entry {log!r} is padded; "
                           f"name the exact file")
                continue
            lp = _log_path({"log": log, "cwd": cwd})
            if lp is None or not os.path.isfile(lp):
                bad.append(f"{where}.logs {log!r} is not an "
                           f"existing file; store the command "
                           f"output beside the work")
                continue
            ident = _file_identity(lp)
            if ident is not None and ident in prose_ids:
                bad.append(f"{where}.logs {log!r} is the declared "
                           f"prose file {prose_ids[ident]!r} itself "
                           f"(same file, whatever the spelling): "
                           f"prose is not its own stored log; a "
                           f"derived count binds to stored command "
                           f"output, never to the prose quoting it")
                continue
            try:
                with open(lp, errors="replace") as f:
                    log_text.append(f.read())
            except OSError as exc:
                bad.append(f"{where}.logs {log!r} cannot be read "
                           f"({exc})")
        joined = "\n".join(log_text)
        tokens = _claim_numbers(text)
        for tok in exempt_tokens:
            if tok not in tokens:
                bad.append(f"{where}.exempt token {tok!r} is not a "
                           f"digit-bearing token in "
                           f"{e.get('path')!r} (stale or copied "
                           f"exemption; identifiers/hashes/paths are "
                           f"already exempt by the grammar)")
        unbound = [t for t in tokens
                   if t not in exempt_tokens
                   and not _token_printed(t, joined)]
        if unbound:
            bad.append(f"{where} prose tokens {unbound} in "
                       f"{e.get('path')!r} not printed whole in "
                       f"its stored logs: a derived count in "
                       f"evidence prose binds to a stored "
                       f"command/log like a code_done derived "
                       f"entry, is exempted by name with a reason, "
                       f"or is removed")
    return bad


def _is_build_or_research(job):
    types = job.get("type") if isinstance(job, dict) else None
    return isinstance(types, str) and bool(
        {"build", "research"} & set(types.split("+")))


def prose_count_problems(before_jobs, d):
    """Write-edge gate: a build/research job entering code-done (or
    done skipping code-done) without a valid prose_count_evidence
    record refuses by name; removing/invalidating a valid recorded
    record refuses too. History passes unrelated edits. Never
    raises on malformed register shapes."""
    raw = d.get("jobs") if isinstance(d, dict) else None
    if not isinstance(raw, list):
        return [f"register jobs must be a list, got "
                f"{type(raw).__name__}; prose count evidence "
                f"cannot be judged"]
    prev = {j["id"]: j for j in before_jobs
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    out = []
    for j in raw:
        if not isinstance(j, dict) or not isinstance(j.get("id"), str):
            continue    # code-done review-entry gate refuses these
        p = prev.get(j["id"])
        if not (_is_build_or_research(j)
                or _is_build_or_research(p)):
            continue
        st = j.get("status")
        pst = p.get("status") if p is not None else None
        entering = (st == "code-done" and pst != "code-done") or \
            (st == "done" and pst not in ("code-done", "done"))
        if entering:
            if "prose_count_evidence" not in j:
                out.append(
                    f"{j['id']}: entering {st} without "
                    f"prose_count_evidence; record "
                    f"{PROSE_COUNT_TEMPLATE}")
            else:
                out.extend(f"{j['id']}: {prob}" for prob in
                           prose_count_record_problems(
                               j.get("prose_count_evidence")))
        # Strength monotonicity, in any edit (entering or not),
        # judged on the RECORDED shape: a recorded files-form
        # record stays files-form and keeps its declared
        # entries, a recorded claim-none is never removed or
        # turned bogus, whatever current validity against the
        # mutable prose/log files says (invalidate-then-weaken,
        # REV-SYS-PROSE-COUNT-DRIFT-2). An unchanged
        # currently-invalid record and repair of an invalid
        # record pass; validity monotonicity adds its refusal
        # only while the previous record actually revalidates.
        if isinstance(p, dict) and "prose_count_evidence" in p:
            prev_rec = p.get("prose_count_evidence")
            shape = _prose_record_shape(prev_rec)
            if shape is not None:
                shape_refused = False
                after_rec = j.get("prose_count_evidence")
                after_shape = (_prose_record_shape(after_rec)
                               if "prose_count_evidence" in j
                               else None)
                if shape == "files" and after_shape != "files":
                    out.append(
                        f"{j['id']}: recorded prose_count_evidence "
                        f"files record may not be replaced by "
                        f"claim \"none\", removed or turned "
                        f"bogus: bound prose entries are "
                        f"evidence and a still-valid emptier "
                        f"record is weakening, whatever the "
                        f"prose/log files now say (strengthen "
                        f"or repair it, never empty it)")
                    shape_refused = True
                elif shape == "none" and after_shape is None:
                    out.append(
                        f"{j['id']}: recorded prose_count_evidence "
                        f"claim \"none\" may not be removed or "
                        f"turned bogus; strengthen it to files "
                        f"or repair it, never empty it")
                    shape_refused = True
                elif shape == "files":
                    gone = _prose_entries_gone(prev_rec,
                                               after_rec)
                    if gone:
                        out.append(
                            f"{j['id']}: recorded "
                            f"prose_count_evidence prose entries "
                            f"may not be removed once recorded "
                            f"({gone} gone; add entries to "
                            f"strengthen, never delete bound "
                            f"prose)")
                        shape_refused = True
                if not entering and not shape_refused \
                        and not prose_count_record_problems(
                            prev_rec) \
                        and ("prose_count_evidence" not in j
                             or prose_count_record_problems(
                                 after_rec)):
                    out.append(
                        f"{j['id']}: recorded prose_count_evidence "
                        f"may not be removed or invalidated; the "
                        f"bound prose record stands")
    return out


# Census evidence gate (SYS-CENSUS-NEARMISS-UNNAMED, Dec 26 2026).
# SKILL GAP 'new: census near-miss objects unnamed' seen 3 (archive
# rows 203/210/211): a census whose universe is keyword-bound
# leaves assembly members with no keyword neither classified nor
# named near-miss (card audit Rim/Clear-plate members; grid/arrow
# audit Scale notch, rig empties, Focus rings, Drop/Trial
# segments: 139 classified + 24 named of 1356 drawn). The skill
# line alone re-fired, so the form is structural at the register
# write edge, inverted like the gates above: detecting a census in
# prose would be a spelling list, so EVERY build/research job
# entering code-done (or done skipping code-done) declares
# census_evidence -- either claim "none" with a reason (no census
# universe claimed; a false none is an explicit attestation review
# can catch), or its censuses, each naming the FULL source (every
# drawn object in the dump, every material, ...; keyword sets only
# classify) with source_count = judged_count +
# named_unjudged_count and every count printed whole in its stored
# log. A keyword universe cannot satisfy the arithmetic against
# the full source count, and an unnamed residue refuses by name.
# Named-unjudged members carry their reasons. Transition-based:
# code-done/done history passes unrelated edits. Strength
# monotonicity is judged on the RECORDED shape, never on current
# validity against mutable logs (REV-SYS-PROSE-COUNT-DRIFT-2): a
# recorded censuses record may not become claim none or lose a
# census entry in any edit, whatever the files now say; a valid
# recorded record may not be removed or invalidated either.
# Entry identity is not strength (REV-SYS-CENSUS-NEARMISS-
# UNNAMED, Dec 26 2026): recorded counts/reasons are strength
# too -- source/judged/named counts may not shrink or turn
# bogus, unjudged_reasons may not drop, and a record validates
# when first recorded whatever the status (history job or new
# born), like code_done entries. none->censuses strengthening
# stays allowed. Build/research-ness
# is read from the before OR after job, so re-typing in the
# entering edit cannot evade. Register-status rule only: nothing
# here sits in front of Blender, a draft or delivery.
CENSUS_TEMPLATE = (
    'census_evidence={"censuses": [{"source": "<full source, e.g. '
    'every drawn object in unit4-build/dump>", "source_count": '
    '<int>, "judged_count": <int>, "named_unjudged_count": <int>, '
    '"unjudged_reasons": ["<why each named-unjudged group is out '
    'of scope>"], "command": "python3 work/<job>/audit.py", '
    '"cwd": "PROJ", "log": "work/<job>/run.log"}]} (or {"claim": '
    '"none", "reason": "<why no census universe is claimed>"})')


def _census_entry_key(e):
    """Identity of a recorded census entry for strength
    monotonicity: its declared source + log, as written."""
    if not isinstance(e, dict):
        return None
    return (e.get("source"), e.get("log"))


def _census_command_problem(cmd):
    """Why a census command is malformed, or None. Single source
    for the record validator and strength monotonicity."""
    if not _cd_str(cmd):
        return f"missing/empty (got {cmd!r})"
    if cmd != cmd.strip():
        return f"{cmd!r} is padded; write the exact command"
    import re as _re
    if not _re.match(r"^(python3|bash|AUD) \S", cmd):
        return (f"must start python3, bash or AUD plus a real "
                f"path (got {cmd!r})")
    if ("..." in cmd or "…" in cmd or "<" in cmd
            or ">" in cmd or "`" in cmd or "TODO" in cmd):
        return (f"carries a placeholder or elision (got {cmd!r}); "
                f"write the exact command that prints the counts")
    return None


def _census_strength_problems(job_id, prev_rec, after_rec):
    """Recorded counts/reasons/form are strength: a matched entry
    (same source+log) may not shrink a recorded count, turn it
    bogus, drop a recorded unjudged reason, or turn a well-formed
    cwd/command bogus. Judged on the recorded values alone,
    whatever the log files now say; a count/reason that was
    already bogus records no strength and repair stays allowed.
    Entry loss and after-state validity are judged by the caller.
    Never raises."""
    out = []
    pool = [e for e in after_rec["censuses"]
            if isinstance(e, dict)]
    for prev_e in prev_rec["censuses"]:
        if not isinstance(prev_e, dict):
            continue
        key = _census_entry_key(prev_e)
        hit = next((k for k, e in enumerate(pool)
                    if _census_entry_key(e) == key), None)
        if hit is None:
            continue    # entry loss refused by the caller
        after_e = pool.pop(hit)
        for f in ("source_count", "judged_count",
                  "named_unjudged_count"):
            pv = prev_e.get(f)
            if isinstance(pv, bool) or not isinstance(pv, int) \
                    or pv < 0:
                continue
            av = after_e.get(f)
            if isinstance(av, bool) or not isinstance(av, int) \
                    or av < pv:
                out.append(
                    f"{job_id}: recorded census_evidence entry "
                    f"{key} {f} may not shrink or turn bogus "
                    f"once recorded (was {pv}, now {av!r}); "
                    f"recorded counts are strength, not only "
                    f"entry identity")
        prev_reasons = prev_e.get("unjudged_reasons")
        if isinstance(prev_reasons, list) and prev_reasons \
                and all(isinstance(r, str) for r in prev_reasons):
            after_reasons = after_e.get("unjudged_reasons")
            missing = [r for r in prev_reasons
                       if not isinstance(after_reasons, list)
                       or r not in after_reasons]
            if missing:
                out.append(
                    f"{job_id}: recorded census_evidence entry "
                    f"{key} unjudged_reasons may not drop once "
                    f"recorded ({missing} gone); named-unjudged "
                    f"members stay named with their reasons")
        if prev_e.get("cwd") in CODE_DONE_ROOTS \
                and after_e.get("cwd") not in CODE_DONE_ROOTS:
            out.append(
                f"{job_id}: recorded census_evidence entry {key} "
                f"cwd may not turn bogus once recorded (was "
                f"{prev_e.get('cwd')!r}, now "
                f"{after_e.get('cwd')!r})")
        if _census_command_problem(prev_e.get("command")) is None \
                and _census_command_problem(
                    after_e.get("command")) is not None:
            out.append(
                f"{job_id}: recorded census_evidence entry {key} "
                f"command may not turn bogus once recorded (was "
                f"{prev_e.get('command')!r}, now "
                f"{after_e.get('command')!r})")
    return out


def census_record_problems(rec):
    """Problems with one census_evidence record; [] when valid.
    Every census accounts for its full source: judged +
    named-unjudged = source_count, counts bound to the stored log.
    Never raises."""
    if not isinstance(rec, dict):
        return [f"census_evidence must be an object, got "
                f"{type(rec).__name__}; record {CENSUS_TEMPLATE}"]
    claim = rec.get("claim")
    if claim is not None:
        if claim != "none":
            return [f"census_evidence.claim must be exactly "
                    f"\"none\" (got {claim!r}); a job claiming a "
                    f"census records its censuses, not a claim word"]
        bad = []
        if not _cd_str(rec.get("reason")):
            bad.append("census_evidence claim is \"none\" but "
                       "reason is missing/empty (say why no census "
                       "universe is claimed)")
        if "censuses" in rec:
            bad.append("census_evidence claim is \"none\" but "
                       "censuses is recorded; a claimed census "
                       "records its censuses, not \"none\"")
        return bad
    censuses = rec.get("censuses")
    if not isinstance(censuses, list) or not censuses:
        return [f"census_evidence.censuses must be a non-empty "
                f"list, got {type(censuses).__name__}; record "
                f"{CENSUS_TEMPLATE}"]
    bad = []
    seen_keys = []
    for i, e in enumerate(censuses):
        where = f"census_evidence.censuses[{i}]"
        if not isinstance(e, dict):
            bad.append(f"{where} must be an object, got "
                       f"{type(e).__name__}")
            continue
        key = _census_entry_key(e)
        if key in seen_keys:
            bad.append(f"{where} duplicates an earlier census "
                       f"entry (same source and log); one entry "
                       f"per census")
        seen_keys.append(key)
        if not _cd_str(e.get("source")):
            bad.append(f"{where}.source missing/empty "
                       f"(got {e.get('source')!r}); name the full "
                       f"source the universe is every member of "
                       f"(keyword sets only classify)")
        counts = {}
        for f in ("source_count", "judged_count",
                  "named_unjudged_count"):
            v = e.get(f)
            if isinstance(v, bool) or not isinstance(v, int) \
                    or v < 0:
                bad.append(f"{where}.{f} must be a non-negative "
                           f"integer count (got {v!r})")
            else:
                counts[f] = v
        if counts.get("source_count") == 0:
            bad.append(f"{where}.source_count is 0: an empty "
                       f"universe accounts for nothing (vacuous "
                       f"census); name the full source or claim "
                       f"none with a reason")
        if len(counts) == 3 and counts["source_count"] > 0:
            accounted = counts["judged_count"] \
                + counts["named_unjudged_count"]
            if accounted != counts["source_count"]:
                bad.append(
                    f"{where} accounts for {accounted} of "
                    f"{counts['source_count']} in its source "
                    f"(judged {counts['judged_count']} + "
                    f"named-unjudged "
                    f"{counts['named_unjudged_count']}): the "
                    f"residue is neither judged nor named "
                    f"unjudged -- the census universe is every "
                    f"member of the source, keyword sets only "
                    f"classify")
        reasons = e.get("unjudged_reasons")
        if counts.get("named_unjudged_count", 0) > 0:
            if not isinstance(reasons, list) or not reasons \
                    or not all(_cd_str(r) and r == r.strip()
                               for r in reasons):
                bad.append(f"{where}.unjudged_reasons must be a "
                           f"non-empty list of reasons (got "
                           f"{reasons!r}); named-unjudged members "
                           f"are named with why each group is out "
                           f"of scope")
        elif reasons:
            bad.append(f"{where}.unjudged_reasons recorded but "
                       f"named_unjudged_count is 0 (stale "
                       f"reasons; every member is judged or the "
                       f"count names the unjudged)")
        cwd = e.get("cwd")
        if not isinstance(cwd, str) or cwd not in CODE_DONE_ROOTS:
            bad.append(f"{where}.cwd must name the working folder "
                       f"OPS or PROJ (got {cwd!r})")
        cmd_problem = _census_command_problem(e.get("command"))
        if cmd_problem is not None:
            bad.append(f"{where}.command {cmd_problem}")
        log = e.get("log")
        if not _cd_str(log):
            bad.append(f"{where}.log missing/empty (got {log!r}); "
                       f"store the command output beside the work")
            continue
        if log != log.strip():
            bad.append(f"{where}.log {log!r} is padded; name the "
                       f"exact file")
            continue
        p = _log_path(e)
        if p is None or not os.path.isfile(p):
            bad.append(f"{where}.log {log!r} is not an existing "
                       f"file; store the command output beside "
                       f"the work")
            continue
        try:
            with open(p, errors="replace") as f:
                text = f.read()
        except OSError as exc:
            bad.append(f"{where}.log cannot be read ({exc})")
            continue
        for f, v in counts.items():
            if not _token_printed(str(v), text):
                bad.append(f"{where}.{f} {v} not printed whole "
                           f"in its stored log {log!r}: a census "
                           f"count binds to the stored command "
                           f"output that printed it")
    return bad


def census_problems(before_jobs, d):
    """Write-edge gate: a build/research job entering code-done
    (or done skipping code-done) without a valid census_evidence
    record refuses by name; a record validates when first
    recorded whatever the status; a recorded censuses record
    never weakens to claim none, loses an entry, shrinks a
    recorded count or drops a recorded reason, and a valid
    recorded record is never removed/invalidated. History with
    no record passes unrelated edits. Never raises on malformed
    register shapes."""
    raw = d.get("jobs") if isinstance(d, dict) else None
    if not isinstance(raw, list):
        return [f"register jobs must be a list, got "
                f"{type(raw).__name__}; census evidence cannot "
                f"be judged"]
    prev = {j["id"]: j for j in before_jobs
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    out = []
    for j in raw:
        if not isinstance(j, dict) or not isinstance(j.get("id"), str):
            continue    # code-done review-entry gate refuses these
        p = prev.get(j["id"])
        if not (_is_build_or_research(j)
                or _is_build_or_research(p)):
            continue
        st = j.get("status")
        pst = p.get("status") if p is not None else None
        entering = (st == "code-done" and pst != "code-done") or \
            (st == "done" and pst not in ("code-done", "done"))
        if entering:
            if "census_evidence" not in j:
                out.append(
                    f"{j['id']}: entering {st} without "
                    f"census_evidence; record {CENSUS_TEMPLATE}")
            else:
                out.extend(f"{j['id']}: {prob}" for prob in
                           census_record_problems(
                               j.get("census_evidence")))
        # A record validates when first recorded, whatever the
        # status (history job, new born scheduled): entering
        # already validated it above, so this covers every other
        # first recording (REV-SYS-CENSUS-NEARMISS-UNNAMED).
        prev_has = isinstance(p, dict) \
            and "census_evidence" in p
        if not entering and not prev_has \
                and "census_evidence" in j:
            out.extend(
                f"{j['id']}: first-recorded {prob}" for prob in
                census_record_problems(j.get("census_evidence")))
        if prev_has:
            prev_rec = p.get("census_evidence")
            after_rec = j.get("census_evidence")
            refused = False
            # Recorded-shape strength, whatever current validity
            # says: censuses never become none, lose an entry,
            # shrink a recorded count or drop a recorded reason.
            if isinstance(prev_rec, dict) \
                    and isinstance(prev_rec.get("censuses"), list) \
                    and prev_rec.get("censuses"):
                if not (isinstance(after_rec, dict)
                        and isinstance(after_rec.get("censuses"),
                                       list)
                        and after_rec.get("censuses")):
                    out.append(
                        f"{j['id']}: recorded census_evidence "
                        f"censuses record may not be removed or "
                        f"replaced by claim \"none\": the recorded "
                        f"census stands (strengthen it, never "
                        f"empty it)")
                    refused = True
                else:
                    pool = [_census_entry_key(e) for e in
                            after_rec["censuses"]]
                    gone = []
                    for e in prev_rec["censuses"]:
                        k = _census_entry_key(e)
                        if k in pool:
                            pool.remove(k)
                        else:
                            gone.append(k)
                    if gone:
                        out.append(
                            f"{j['id']}: recorded census_evidence "
                            f"census entries may not be removed "
                            f"once recorded ({gone} gone; add "
                            f"entries to strengthen, never delete "
                            f"a recorded census)")
                        refused = True
                    strength = _census_strength_problems(
                        j["id"], prev_rec, after_rec)
                    if strength:
                        out.extend(strength)
                        refused = True
                    # Entries first recorded in this edit validate
                    # as entries, whatever state the recorded
                    # record is in; a duplicate of a recorded
                    # entry refuses by name.
                    seen = [_census_entry_key(e) for e in
                            prev_rec["censuses"]]
                    matched = list(seen)
                    for e in after_rec["censuses"]:
                        k = _census_entry_key(e)
                        if k in matched:
                            matched.remove(k)
                            continue
                        if k in seen:
                            out.append(
                                f"{j['id']}: census_evidence entry "
                                f"{k} duplicates a recorded census "
                                f"entry (same source and log); one "
                                f"entry per census")
                            refused = True
                            continue
                        seen.append(k)
                        probs = census_record_problems(
                            {"censuses": [e]})
                        if probs and not entering:
                            out.extend(
                                f"{j['id']}: first-recorded {prob}"
                                for prob in probs)
                            refused = True
            elif not entering and "census_evidence" in j:
                # First record of a new form over a claim-none/
                # bogus record (none->censuses, bogus->none, ...):
                # the whole record validates now. Same-form
                # repair of an invalid record stays allowed.
                def _form(rec):
                    if isinstance(rec, dict) \
                            and isinstance(rec.get("censuses"),
                                           list) \
                            and rec.get("censuses"):
                        return "censuses"
                    if isinstance(rec, dict) \
                            and rec.get("claim") is not None:
                        return f"claim:{rec.get('claim')!r}"
                    return "other"
                if _form(prev_rec) != _form(after_rec):
                    probs = census_record_problems(after_rec)
                    if probs:
                        out.extend(
                            f"{j['id']}: first-recorded {prob}"
                            for prob in probs)
                        refused = True
            # Validity monotonicity, independent of the shape
            # branch above (the elif was unreachable for censuses
            # records): a valid recorded record's after-state
            # stays valid, whatever form it takes.
            if not entering and not refused \
                    and not census_record_problems(prev_rec) \
                    and ("census_evidence" not in j
                         or census_record_problems(after_rec)):
                out.append(
                    f"{j['id']}: recorded census_evidence "
                    f"may not be removed or invalidated; "
                    f"the recorded census stands")
    return out


# Corrective-job unblock gate (SYS-HADI-WAIT-CORRECTIVE-UNBLOCK, Dec 26
# 2026). Cause: SYS-DAILIES-HADI-WAIT and SYS-STALEHOLD-HADI-WAIT, the
# corrective jobs for the DAILIES / STALEHOLD:LOCK-U3 findings, both
# depended on LOCK-U3 -- the very Hadi wait causing the findings -- so
# the fix could not run until the lock it waited for and both findings
# repeated every dashboard (lessons.md Dec 26 09:09). A corrective job
# declares itself structurally, never by task prose:
# corrects_finding = {"rule": <drift rule>, "waiting_on_job": <id of
# the job whose Hadi wait causes the finding>}. The write edge refuses
# by name a corrective job whose dependency closure (depends_on,
# transitively, read as focus._deps reads it) reaches that waiting job
# while it is still waiting (waiting_on set, not done): the fix runs
# DURING the wait. Film-dependent and between-units jobs carry no
# declaration and keep their lock dependency (pipeline freeze); a done
# lock satisfies the dependency, so the declaration stays valid
# history. A declaration naming a job that is not waiting (or is
# superseded, so can never finish), a malformed declaration, and a
# malformed/unknown dependency inside a corrective closure all refuse
# by name -- the closure cannot be proven clear. Removing or
# retargeting a recorded declaration on an open job while its closure
# still reaches the recorded waiting job is weakening and refuses;
# repair that clears the closure stays allowed. Transition-based like
# the long-job gate: registering, launching, or an edit that creates
# the bad state refuses; a grandfathered offender passes unrelated
# edits and `jobsdb check` names it. Done/superseded history is never
# refused. Register logic only: never a Blender/draft gate, never an
# order to lock.
CORRECTIVE_LAUNCH_STATUSES = ("scheduled", "running",
                              "waiting_blender_admission")
CORRECTIVE_NAMED_STATUSES = ("scheduled", "running")


def _dep_ids(j):
    """Effective dependency ids as focus._deps reads them (depends_on,
    else the legacy depends field; comma string is the legacy
    spelling), stripped for matching, or None when malformed."""
    v = j.get("depends_on")
    if v is None:
        v = j.get("depends")
    if v is None:
        return []
    if isinstance(v, str):
        return [x.strip() for x in v.split(",") if x.strip()]
    if isinstance(v, list) and all(isinstance(x, str) for x in v):
        return [x.strip() for x in v]
    return None


def _closure_reaches(job, by_id, target_id):
    """True when job's dependency closure reaches target_id, False when
    it provably does not, None when a malformed/unknown dependency in
    the closure means it cannot be proven either way. Also returns the
    chain to the target (or the offending dependency) for naming."""
    seen = set()
    queue = [(job, [job.get("id")])]
    while queue:
        cur, chain = queue.pop(0)
        deps = _dep_ids(cur)
        if deps is None:
            return None, chain + ["<malformed depends_on>"]
        for dep in deps:
            if dep == target_id:
                return True, chain + [dep]
            if dep in seen:
                continue
            seen.add(dep)
            nxt = by_id.get(dep)
            if nxt is None:
                return None, chain + [dep]
            queue.append((nxt, chain + [dep]))
    return False, []


def _corrects_declaration(j):
    """(rule, waiting_on_job) when j carries a well-formed
    corrects_finding declaration shape, else None. Shape only: whether
    the waiting job is still waiting is corrective_wait_problem's
    read, so a recorded declaration keeps its strength whatever the
    register now says about the target."""
    if not isinstance(j, dict):
        return None
    field = j.get("corrects_finding")
    if not isinstance(field, dict) \
            or set(field) != {"rule", "waiting_on_job"}:
        return None
    rule, waiting = field["rule"], field["waiting_on_job"]
    if not isinstance(rule, str) or not rule or rule != rule.strip() \
            or any(c.isspace() for c in rule):
        return None
    if not isinstance(waiting, str) or not waiting \
            or waiting != waiting.strip() or waiting == j.get("id"):
        return None
    return rule, waiting


def corrective_wait_problem(j, jobs):
    """One named problem string when job j declares corrects_finding
    but cannot run during the wait it corrects (or the declaration is
    malformed), else None. Jobs without the declaration are not
    corrective jobs and always pass. Never raises."""
    if not isinstance(j, dict) or "corrects_finding" not in j:
        return None
    jid = j.get("id")
    field = j.get("corrects_finding")
    form = ('corrects_finding must be {"rule": <drift rule>, '
            '"waiting_on_job": <job id>}')
    if not isinstance(field, dict) \
            or set(field) != {"rule", "waiting_on_job"}:
        return f"{jid}: corrective declaration refused: {form}, got {field!r}"
    rule, waiting = field["rule"], field["waiting_on_job"]
    if not isinstance(rule, str) or not rule or rule != rule.strip() \
            or any(c.isspace() for c in rule):
        return (f"{jid}: corrective declaration refused: rule "
                f"{rule!r} is not an exact drift-rule name")
    if not isinstance(waiting, str) or not waiting \
            or waiting != waiting.strip():
        return (f"{jid}: corrective declaration refused: "
                f"waiting_on_job {waiting!r} is not an exact job id")
    if waiting == jid:
        return (f"{jid}: corrective declaration refused: "
                f"waiting_on_job names the job itself")
    by_id = {x.get("id"): x for x in jobs
             if isinstance(x, dict) and isinstance(x.get("id"), str)}
    target = by_id.get(waiting)
    if target is None:
        return (f"{jid}: corrective declaration refused: "
                f"waiting_on_job {waiting!r} names no job in the register")
    if target.get("status") == "done":
        return None  # the wait ended; the dependency is satisfied
    if target.get("status") == "superseded":
        return (f"{jid}: corrective declaration refused: waiting_on_job "
                f"{waiting} is superseded and can never finish; name "
                f"the job that replaced it")
    if not target.get("waiting_on"):
        return (f"{jid}: corrective declaration refused: waiting_on_job "
                f"{waiting} is not waiting on Hadi (status "
                f"{target.get('status')!r}, waiting_on "
                f"{target.get('waiting_on')!r}); the declaration must "
                f"name the waiting job causing the {rule} finding")
    reaches, chain = _closure_reaches(j, by_id, waiting)
    if reaches is None:
        return (f"{jid}: corrective job for {rule} has a malformed or "
                f"unknown dependency in its closure "
                f"({' -> '.join(str(c) for c in chain)}), so it cannot "
                f"be proven to run during the wait on {waiting}")
    if reaches:
        return (f"{jid}: corrective job for {rule} depends on "
                f"{waiting}, the very wait causing the finding "
                f"({' -> '.join(str(c) for c in chain)}); remove that "
                f"dependency so the fix runs during the wait, never "
                f"after the lock it waits for")
    return None


def corrective_wait_issues(d):
    """Scheduled/running corrective jobs that cannot run during their
    wait, named for `jobsdb check` (report only, like long jobs)."""
    jobs = d.get("jobs", [])
    out = []
    for j in jobs:
        if not isinstance(j, dict) \
                or j.get("status") not in CORRECTIVE_NAMED_STATUSES:
            continue
        p = corrective_wait_problem(j, jobs)
        if p:
            out.append(p)
    return out


def corrective_wait_problems(before_jobs, d):
    """Write-edge gate: registering, launching or editing into a
    corrective job blocked by its own wait refuses by name, as does
    weakening a recorded declaration while the closure still reaches
    the recorded waiting job. Grandfathered offenders pass unrelated
    edits (check names them); done/superseded never refused."""
    after_jobs = d.get("jobs", [])
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    out = []
    for j in after_jobs:
        if not isinstance(j, dict) or j.get("status") in ("done",
                                                          "superseded"):
            continue
        p = prev.get(j.get("id"))
        problem = corrective_wait_problem(j, after_jobs)
        if problem is not None:
            if p is None:
                out.append(f"cannot register: {problem}")
            elif j.get("status") in CORRECTIVE_LAUNCH_STATUSES \
                    and p.get("status") != j.get("status"):
                out.append(f"cannot enter {j.get('status')}: {problem}")
            elif corrective_wait_problem(p, before_jobs) is None:
                out.append(f"edit would block the corrective job: "
                           f"{problem}")
            # else grandfathered offender: unrelated edits pass
        # Weakening: a recorded well-formed declaration removed or
        # retargeted while the closure still reaches the recorded
        # waiting job. Strength is the recorded shape, never current
        # validity: a grandfathered offender removing its declaration
        # would otherwise evade the check naming it.
        if p is not None and _corrects_declaration(p) is not None \
                and j.get("corrects_finding") != p.get("corrects_finding"):
            old_waiting = _corrects_declaration(p)[1]
            by_id = {x.get("id"): x for x in after_jobs
                     if isinstance(x, dict)
                     and isinstance(x.get("id"), str)}
            reaches, _chain = _closure_reaches(j, by_id, old_waiting)
            if reaches is not False:
                out.append(
                    f"{j.get('id')}: corrective declaration for "
                    f"{p['corrects_finding']['rule']} may not be "
                    f"removed or retargeted while the job still "
                    f"depends on {old_waiting}; clear the dependency "
                    f"first, then repair the declaration")
    return out


# Structured waiting-on-Hadi blocker gate (SYS-STALEHOLD-HADI-WAIT,
# Dec 26 2026). waiting_on = {"who": "hadi", "since": ISO,
# "delivered": [done job ids]} is the mechanical blocker STALEHOLD
# accepts for a held job whose only live blocker is Hadi's watch
# (LOCK-U3: every dep done, prose "hadi" the only record, finding
# repeated every dashboard ordering the lock released unseen).
# focus.hadi_wait_problems is the one predicate. Transition-based
# like the corrective gate: registering a job with a malformed
# waiting_on, editing waiting_on into a malformed shape, or moving a
# malformed-waiting job into held/scheduled/waiting_blender_admission
# (relying on the blocker) refuses by name; entering running or
# code-done while any waiting_on is present refuses (the wait ends
# first, explicitly -- a scheduler never launches a Hadi wait).
# Grandfathered malformed values pass unrelated edits; STALEHOLD
# fires on them and `jobsdb check` names them. Done/superseded
# history carrying the blocker is never refused: closing the lock
# after Hadi's verdict keeps the record of the wait.
HADI_WAIT_RELY_STATUSES = ("held", "scheduled",
                           "waiting_blender_admission")


def hadi_wait_issues(d):
    """Open jobs whose waiting_on is malformed, named for
    `jobsdb check` (report only, like corrective jobs)."""
    import time as _time
    import focus as _focus
    jobs = d.get("jobs", [])
    byid = {j.get("id"): j for j in jobs
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    out = []
    for j in jobs:
        if not isinstance(j, dict) \
                or j.get("status") in ("done", "superseded") \
                or j.get("waiting_on") is None:
            continue
        bad = _focus.hadi_wait_problems(j, byid, _time.time())
        if bad:
            out.append(f"{j.get('id')}: {'; '.join(bad)}")
    return out


def hadi_wait_problems(before_jobs, d):
    """Write-edge gate for the structured waiting_on blocker."""
    import time as _time
    import focus as _focus
    after_jobs = d.get("jobs", [])
    byid = {j.get("id"): j for j in after_jobs
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    prev = {j.get("id"): j for j in before_jobs if isinstance(j, dict)}
    out = []
    for j in after_jobs:
        if not isinstance(j, dict) or j.get("waiting_on") is None \
                or j.get("status") in ("done", "superseded"):
            continue
        p = prev.get(j.get("id"))
        if j.get("status") in ("running", "code-done") and (
                p is None
                or p.get("status") not in ("running", "code-done")):
            out.append(
                f"{j.get('id')}: cannot enter {j.get('status')} while "
                f"waiting_on names a Hadi wait; the wait ends first "
                f"(Hadi's verdict, then remove waiting_on in the same "
                f"edit that releases the job)")
            continue
        bad = _focus.hadi_wait_problems(j, byid, _time.time())
        if not bad:
            continue
        if p is None:
            out.append(f"cannot register: {j.get('id')}: "
                       f"{'; '.join(bad)}")
        elif p.get("waiting_on") != j.get("waiting_on"):
            out.append(f"edit would malform the Hadi wait: "
                       f"{j.get('id')}: {'; '.join(bad)}")
        elif j.get("status") in HADI_WAIT_RELY_STATUSES \
                and p.get("status") != j.get("status"):
            out.append(f"cannot enter {j.get('status')} on a malformed "
                       f"Hadi wait: {j.get('id')}: {'; '.join(bad)}")
        # else grandfathered malformed value: unrelated edits pass,
        # STALEHOLD fires and check names it
    return out


def skill_problems(d):
    bad = []
    for j in d["jobs"]:
        for x in j.get("skills") or []:
            if not os.path.isfile(os.path.expanduser(x)):
                bad.append(f"{j['id']}: {x}")
    return bad


def validate(d):
    if not isinstance(d, dict):
        raise ValueError("register must be a JSON object")
    for k in ("requests", "jobs"):
        if not isinstance(d.get(k), list):
            raise ValueError(f"register missing list '{k}'")
    seen = set()
    for i, j in enumerate(d["jobs"]):
        if not isinstance(j, dict) or not j.get("id"):
            raise ValueError(f"job #{i} has no id")
        if j["id"] in seen:
            raise ValueError(f"duplicate job id {j['id']}")
        seen.add(j["id"])
        if j.get("status") not in STATUSES:
            raise ValueError(f"job {j['id']}: status {j.get('status')!r} not in {STATUSES}")
        if "estimate_min" in j:
            raise ValueError(f"job {j['id']}: use est_min, not estimate_min")
        if "type" in j and j["type"] not in TYPES:
            raise ValueError(f"job {j['id']}: type {j['type']!r} not in {TYPES}")
        if "admission_role" in j and j["admission_role"] not in ADMISSION_ROLES:
            raise ValueError(f"job {j['id']}: admission_role "
                             f"{j['admission_role']!r} not in {ADMISSION_ROLES}")
        if "kind" in j and j["kind"] not in KINDS:
            raise ValueError(f"job {j['id']}: kind {j['kind']!r} not in {KINDS}")
        # Held needs a reason naming the live blocker (SYS-DEAD-WORKER-
        # HELD-STATE, Dec 26 2026): focus.hold_reason_problems is the one
        # predicate (missing/whitespace/short/non-text/disagreeing all
        # refuse by name; a truthy list passed the old check). Live held
        # reasons all pass, so no history is refused.
        import focus as _focus_hold
        _hp = _focus_hold.hold_reason_problems(j)
        if _hp:
            raise ValueError(f"job {j['id']}: {'; '.join(_hp)}")
    # Claim-proof gate (SYS-REWORK-GATE + SYS-VIDEO-CLAIM-GATE, Dec 25
    # 2026): a system register job or video build job may be scheduled
    # with an incomplete entry, but it never reads running or code-done
    # (awaiting review) until claim_proof names its scope and finite
    # boundary and, for a class claim, reference, known-bad, live-data
    # shape test and the mechanical enumeration test.
    # focus.claim_proof_problems is the one predicate; launch orders
    # filter through focus.gated_ready. Done/superseded history untouched.
    import focus as _focus
    # Machine triggers (SYS-DAILIES-TRIGGER): a trigger field is exactly
    # {job, condition} with a vocabulary condition naming a register job;
    # anything else refuses at the write edge instead of reading unmet
    # forever on the dashboard. focus.trigger_problems is the one predicate.
    for j in d["jobs"]:
        if j.get("trigger") is not None:
            bad = _focus.trigger_problems(j["trigger"], seen, j["id"])
            if bad:
                raise ValueError(f"job {j['id']}: {'; '.join(bad)}")
    for j in d["jobs"]:
        if j.get("status") in ("running", "code-done"):
            bad = _focus.claim_proof_problems(j, d)
            if bad:
                raise ValueError(f"job {j['id']}: {j['status']} job without "
                                 f"complete claim_proof: {'; '.join(bad)}")
    rvp = review_verdict_problems(d)
    if rvp:
        raise ValueError("review verdicts: " + "; ".join(rvp))
    for i, r in enumerate(d["requests"]):
        if not isinstance(r, dict) or not r.get("id"):
            raise ValueError(f"request #{i} has no id")
    json.dumps(d)  # serialisable
    return d


def read(path=PATH):
    fd = _lock(path, exclusive=False)
    try:
        with open(path) as f:
            return json.load(f)
    finally:
        _unlock(fd)


def update(fn, path=PATH):
    """Lock, read, apply fn(d) (mutate in place or return a new dict), validate, atomic write."""
    fd = _lock(path, exclusive=True)
    try:
        with open(path) as f:
            d = json.load(f)
        import copy as _copy
        before_jobs = _copy.deepcopy([j for j in d.get("jobs", []) if isinstance(j, dict)])
        out = fn(d)
        d = out if out is not None else d
        normalize(d)
        # Finished-at auto-stamp (SYS-FINISHED-AT-ON-DONE): entering
        # done with no finish instant stamps finished_at here, named
        # in finished_at_source, before every gate judges the write.
        stamp_finished_at(before_jobs, d)
        # Code-done review-entry gate first: it refuses malformed rows
        # (non-object, unusable/duplicate id) by name, so no later gate
        # can crash on a shape it cannot read.
        crp = code_done_review_problems(before_jobs, d)
        if crp:
            raise ValueError("code-done review-entry gate: "
                             + "; ".join(crp))
        # Redo-chain cap (SYS-REDO-CHAIN-CAP/-2/-3, Dec 25 2026;
        # SYS-REDO-THIRD-PATCH-REFUSE, Dec 26 2026, change 4):
        # registering a NEW job into a chain with >= 2 shortcut verdicts
        # (any round spelling, -1 and bare base included), or launching
        # a pre-registered redo into running/code-done from any other
        # status (scheduled, held, waiting_blender_admission, done,
        # superseded) into such a chain, is refused unless the entry
        # itself carries rescope_decision/redesign_decision naming the
        # removed cause. Existing running
        # jobs/chains are history and
        # never refused here; validate() stays history-safe.
        # redo_chain is the one predicate, shared with
        # drift_check.r_redo_chain.
        import redo_chain as _redo_chain
        problems = (_redo_chain.new_redo_problems(before_jobs, d.get("jobs", []))
                    + _redo_chain.launch_problems(before_jobs, d.get("jobs", [])))
        if problems:
            raise ValueError("redo chain cap: " + "; ".join(problems))
        rsp = review_spelling_problems(before_jobs, d)
        if rsp:
            raise ValueError("review spelling/shape evidence gate: "
                             + "; ".join(rsp))
        vtp = verdict_timestamp_problems(before_jobs, d.get("jobs", []))
        if vtp:
            raise ValueError("review verdict timestamp: " + "; ".join(vtp))
        fsp = future_stamp_problems(before_jobs, d.get("jobs", []))
        if fsp:
            raise ValueError("future timestamp: " + "; ".join(fsp))
        top = timestamp_order_problems(before_jobs, d.get("jobs", []))
        if top:
            raise ValueError("timestamp order: " + "; ".join(top))
        aep = entry_problems(before_jobs, d)
        if aep:
            raise ValueError("register entry gate: " + "; ".join(aep))
        cdp = code_done_problems(before_jobs, d)
        if cdp:
            raise ValueError("code-done evidence gate: " + "; ".join(cdp))
        pcp = prose_count_problems(before_jobs, d)
        if pcp:
            raise ValueError("prose count evidence gate: "
                             + "; ".join(pcp))
        cep = census_problems(before_jobs, d)
        if cep:
            raise ValueError("census evidence gate: "
                             + "; ".join(cep))
        skp = started_kind_problems(before_jobs, d)
        if skp:
            raise ValueError("started/kind gate: " + "; ".join(skp))
        fap = finished_at_problems(before_jobs, d)
        if fap:
            raise ValueError("finished-at gate: " + "; ".join(fap))
        ljp = long_job_problems(before_jobs, d)
        if ljp:
            raise ValueError("long-job split-reason gate: "
                             + "; ".join(ljp))
        erp = estimate_rebase_problems(before_jobs, d)
        if erp:
            raise ValueError("estimate-rebase gate: "
                             + "; ".join(erp))
        cwp = corrective_wait_problems(before_jobs, d)
        if cwp:
            raise ValueError("corrective-job unblock gate: "
                             + "; ".join(cwp))
        hwp = hadi_wait_problems(before_jobs, d)
        if hwp:
            raise ValueError("waiting-on-Hadi blocker gate: "
                             + "; ".join(hwp))
        validate(d)
        dirn = os.path.dirname(path) or "."
        tmp = tempfile.NamedTemporaryFile("w", dir=dirn, prefix=".jobs.", suffix=".tmp", delete=False)
        try:
            json.dump(d, tmp, indent=1, ensure_ascii=False)
            tmp.write("\n")
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            try:
                os.chmod(tmp.name, os.stat(path).st_mode & 0o777)
            except OSError:
                pass
            os.replace(tmp.name, path)
        except BaseException:
            tmp.close()
            if os.path.exists(tmp.name):
                os.unlink(tmp.name)
            raise
        return d
    finally:
        _unlock(fd)


def _val(s):
    try:
        return json.loads(s)
    except ValueError:
        return s


def set_fields(job_id, fields, path=PATH):
    def fn(d):
        for j in d["jobs"]:
            if j["id"] == job_id:
                j.update(fields)
                return
        raise KeyError(f"no job {job_id}")
    return update(fn, path)


def add_json(obj, path=PATH):
    if isinstance(obj, dict) and ("jobs" in obj or "requests" in obj):
        jobs, reqs = obj.get("jobs", []), obj.get("requests", [])
    elif isinstance(obj, list):
        jobs, reqs = obj, []
    else:
        jobs, reqs = [obj], []

    def merge(lst, items):
        idx = {x["id"]: x for x in lst}
        for it in items:
            if it["id"] in idx:
                idx[it["id"]].update(it)
            else:
                lst.append(it)
                idx[it["id"]] = it

    def fn(d):
        merge(d["jobs"], jobs)
        merge(d["requests"], reqs)
    return update(fn, path)


def main(argv):
    if len(argv) >= 3 and argv[1] == "set":
        fields = {}
        for kv in argv[3:]:
            k, _, v = kv.partition("=")
            fields[k] = _val(v)
        set_fields(argv[2], fields)
        print(f"jobsdb: {argv[2]} updated: {', '.join(fields)}")
    elif len(argv) == 3 and argv[1] == "add-json":
        with open(argv[2]) as f:
            add_json(json.load(f))
        print("jobsdb: merged", argv[2])
    elif len(argv) == 2 and argv[1] == "check":
        d = validate(read())
        bad = skill_problems(d)
        if bad:
            print("jobsdb: FAIL skill paths missing:\n  " + "\n  ".join(bad[:40]))
            return 1
        fut = future_stamps(d)
        if fut:
            print(f"jobsdb: {len(fut)} pre-existing future stamp(s), "
                  f"named not rewritten (SYS-FUTURE-TIMESTAMP-GATE):\n  "
                  + "\n  ".join(fut))
        bad_pairs = timestamp_order_issues(d)
        if bad_pairs:
            print(f"jobsdb: {len(bad_pairs)} pre-existing timestamp "
                  f"order/spelling problem(s), named not rewritten "
                  f"(SYS-TIMESTAMP-ORDER-GATE):\n  "
                  + "\n  ".join(bad_pairs))
        sk = started_kind_issues(d)
        if sk:
            total = sum(len(ids) for fields in sk.values()
                        for ids in fields.values())
            print(f"jobsdb: {total} pre-existing running/code-done/done "
                  f"row(s) missing started_at/kind, named not rewritten "
                  f"(SYS-STARTED-KIND-AT-LAUNCH; entering a gated status "
                  f"now requires both):")
            for st in STARTED_KIND_STATUSES:
                for f in ("started_at", "kind"):
                    ids = sk.get(st, {}).get(f)
                    if ids:
                        print(f"  {st} without {f} ({len(ids)}): "
                              + ", ".join(str(i) for i in ids))
        fa = finished_at_issues(d)
        if fa:
            print(f"jobsdb: {len(fa)} pre-existing done row(s) "
                  f"without a valid finished_at, named not rewritten "
                  f"(SYS-FINISHED-AT-ON-DONE; entering done now "
                  f"auto-stamps or refuses):\n  " + "\n  ".join(fa))
        lj = long_job_issues(d)
        if lj:
            print(f"jobsdb: {len(lj)} scheduled/running long job(s) "
                  f"without long_reason/split_into, named not rewritten "
                  f"(SYS-LONG-JOB-SPLIT-REASON; registering/launching "
                  f"one now refuses):\n  " + "\n  ".join(lj))
        cr = code_done_review_issues(d)
        if cr:
            print(f"jobsdb: {len(cr)} code-done build/research job(s) "
                  f"without review coverage, named not rewritten "
                  f"(SYS-CODEDONE-REVIEW-ENTRY; entering code-done "
                  f"uncovered now refuses):\n  " + "\n  ".join(cr))
        er = estimate_rebase_issues(d)
        if er:
            print(f"jobsdb: {len(er)} scheduled/held job(s) with a "
                  f"stale sibling estimate, named not rewritten "
                  f"(SYS-ESTIMATE-REBASE-REPEAT; registering/launching "
                  f"one now refuses):\n  " + "\n  ".join(er))
        cw = corrective_wait_issues(d)
        if cw:
            print(f"jobsdb: {len(cw)} scheduled/running corrective "
                  f"job(s) blocked by the wait they correct, named "
                  f"not rewritten (SYS-HADI-WAIT-CORRECTIVE-UNBLOCK; "
                  f"registering/launching one now refuses):\n  "
                  + "\n  ".join(cw))
        hw = hadi_wait_issues(d)
        if hw:
            print(f"jobsdb: {len(hw)} open job(s) with a malformed "
                  f"waiting_on Hadi blocker, named not rewritten "
                  f"(SYS-STALEHOLD-HADI-WAIT; registering/editing one "
                  f"now refuses, STALEHOLD fires on it):\n  "
                  + "\n  ".join(hw))
        print(f"jobsdb: OK {len(d['jobs'])} jobs, {len(d['requests'])} requests")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
