"""Current-focus check for dashboard orders (Hadi, Dec 25 2026 00:06, H121).

One unit at a time: while Unit 1 is the focus, held Unit 5/6 work must
never be ordered launched or reviewed just because its dependencies are
done (00:31 dashboard ordered FA-J3/FA-J11/FA-J13; 00:45 ordered a review
for FA-J12). Ready means dependencies done AND inside the current focus;
the minimum-three refill comes from the focus unit first.

The focus itself is data, not code: jobs.json carries
    "focus": {"unit": "U1", "since": ..., "rule": ..., "pipeline": ...}
Extra units may be named in focus["allowed_units"] (e.g. the next unit
being rebuilt while the focus unit renders, per the pipeline rule).
No focus in the register = no restriction (old behaviour).

Which unit a job/block belongs to, in order:
  1. its explicit unit/units field (an explicit empty list = unit-neutral);
  2. a U<n> segment of its id (U1-LETTER-PROOF, GATE-U2-FRESH, INV-U1;
     U34/U56 id segments are the pair convention: Units 3+4, 5+6);
  3. a unit named at the start of its task/title ("U5 ...", "U5+U6 ...",
     "U4->U5 join", "Unit 2 ...", "Units 2-4 ...");
  4. any unit named in its task/title (RD-ENC names U5/U6 mid-task).
No unit anywhere is NOT proof of unit-neutral work: GRID-BENCH (grid for
later units) and FA-J35 (Unit 2 fix script) named no unit and were ordered
launched during Unit-1-only focus at 01:35. Neutral must be positive:
explicit empty unit/units, an ops job, or a KIT/GATE/DASH id segment.
Anything else with no unit is unproven and never ready (fail closed).
A job touching any unit outside the focus is out of focus, and a held job
(status held, or a hold/held_reason) is never ready, focus unit or not.
"""
import math
import re

MAX_UNIT = 14   # the film has 14 units; bigger numbers are not unit names

# The one job-type parser (SYS-VIDEO-CLAIM-GATE-2, Dec 25 2026): live
# jobs.json carries the composite spelling "research+build" (CYCLES-U56),
# and every consumer that read `type` as one atomic string missed the
# build half -- the claim-proof gate launch-ordered it and validate
# passed it running/code-done with no claim_proof. All type reading in
# this module goes through job_types: a string splits on "+", list items
# split too, case/space normalised. Tokens outside KNOWN_TYPES are kept
# (never dropped) so the gate fails closed on an unrecognised spelling
# instead of classifying the job by the half it recognised. Missing /
# None / empty type is no spelling at all (empty set), as before.
KNOWN_TYPES = ("build", "review", "ops", "research", "publish")


def job_types(j):
    """Atomic types of a job: {"research", "build"} for "research+build"."""
    t = j.get("type") if isinstance(j, dict) else None
    out = set()
    for x in (t if isinstance(t, (list, tuple)) else [t]):
        if x is None:
            continue
        if not isinstance(x, str):
            out.add(repr(x))   # unrecognised spelling, kept to fail closed
            continue
        out.update(tok.strip().lower() for tok in x.split("+") if tok.strip())
    return out


def unrecognised_types(j):
    """Type tokens outside the known vocabulary (empty = fully recognised)."""
    return job_types(j) - set(KNOWN_TYPES)


def _u(n):
    n = int(n)
    return f"U{n}" if 1 <= n <= MAX_UNIT else None


def _expand(a, b):
    a, b = int(a), int(b)
    if 1 <= a <= b <= MAX_UNIT:
        return {f"U{n}" for n in range(a, b + 1)}
    return {x for x in (_u(a), _u(b)) if x}


def parse_units(value):
    """Unit set from a register value: 'U1', 'Unit 1', 1, ['U1', 'U2'],
    'U1,U2', 'Units 1-6', 'U3-6'. Empty set when nothing parses."""
    if value is None:
        return set()
    if isinstance(value, (list, tuple, set)):
        out = set()
        for v in value:
            out |= parse_units(v)
        return out
    if isinstance(value, (int, float)):
        u = _u(value)
        return {u} if u else set()
    s = str(value).strip()
    m = re.fullmatch(r"(?i)units?\s*(\d+)\s*[-–]\s*(\d+)", s) or \
        re.fullmatch(r"(?i)u(\d+)\s*[-–]\s*u?(\d+)", s)
    if m:
        return _expand(m.group(1), m.group(2))
    out = set()
    for tok in re.split(r"[,\s/+]+", s):
        m = re.fullmatch(r"(?i)(?:unit\s*)?u?(\d+)", tok)
        if m:
            u = _u(m.group(1))
            if u:
                out.add(u)
    return out


def focus_units(reg):
    """Allowed units from jobs.json focus (empty = unrestricted)."""
    f = (reg or {}).get("focus")
    if not f:
        return set()
    if isinstance(f, str):
        return parse_units(f)
    out = set()
    for key in ("unit", "units", "allowed_units", "also_units"):
        out |= parse_units(f.get(key))
    return out


def _id_units(jid):
    out = set()
    for seg in re.split(r"[-_]", str(jid or "")):
        m = re.fullmatch(r"(?i)u(\d{1,2})", seg) or re.fullmatch(r"(?i)rs\d+u(\d{1,2})", seg)
        if not m:
            continue
        d = m.group(1)
        if len(d) == 2 and int(d) > MAX_UNIT and d[0] < d[1]:
            out |= {f"U{d[0]}", f"U{d[1]}"}   # U34 / U56 pair convention
        else:
            u = _u(d)
            if u:
                out.add(u)
    return out


def _text_units(text, leading_only):
    s = str(text or "").strip()
    if leading_only:
        m = re.match(r"(?i)units?\s+(\d+)\s*[-–]\s*(\d+)\b", s)
        if m:
            return _expand(m.group(1), m.group(2))
        m = re.match(r"(?i)(?:unit\s+|u)(\d+)\b", s)
        if not m:
            return set()
        out = {x for x in [_u(m.group(1))] if x}
        rest = s[m.end():]
        while True:   # U5+U6, U4->U5, U5/U6 at the start of the task
            m2 = re.match(r"\s*(?:\+|/|->|→)\s*(?:unit\s+|u)?(\d+)\b", rest, re.I)
            if not m2:
                return out
            u = _u(m2.group(1))
            if u:
                out.add(u)
            rest = rest[m2.end():]
    out = set()
    for a, b in re.findall(r"(?i)\bunits?\s+(\d+)\s*[-–]\s*(\d+)\b", s):
        out |= _expand(a, b)
    for n in re.findall(r"(?i)\bunits?\s+(\d+)\b", s):
        u = _u(n)
        if u:
            out.add(u)
    for n in re.findall(r"\bU(\d{1,2})\b", s):
        u = _u(n)
        if u:
            out.add(u)
    return out


def item_units(item):
    """Units a job/block belongs to (empty = unit-neutral). See module doc."""
    for key in ("unit", "units"):
        if key in item and item[key] is not None:
            return parse_units(item[key])
    out = _id_units(item.get("id"))
    if out:
        return out
    text = " ".join(str(item.get(k) or "") for k in ("task", "title"))
    return _text_units(text, leading_only=True) or _text_units(text, leading_only=False)


_ACTIVE_OR_CLOSED = {"running", "done", "code-done", "superseded"}


def held(item):
    """Status is authoritative. A leftover `hold` launch condition on a job that
    is already running/done is history, not a hold (DRIFT-FOCUS-BUG, Dec 25 2026:
    RENDER-S1 running with its old hold text read as held -> "outside focus")."""
    st = item.get("status")
    if st == "held":
        return True
    if st in _ACTIVE_OR_CLOSED:
        return False
    return bool(item.get("hold")) or bool(item.get("held_reason"))


# Held/dead-worker state (SYS-DEAD-WORKER-HELD-STATE, Dec 26 2026):
# dashboard 05:09 found jobs reading running with finished workers and
# U3-GEN-C6 held with no hold reason, so the C6 chain read live while
# Blender sat idle and no diagnosis named either. One predicate each,
# read by jobsdb.validate (write edge), drift_check (auditor) and
# dashboard.jobs_diag (picture), so the three cannot disagree.
HOLD_REASON_MIN = 12   # same floor as long_reason; live held min is 12


def hold_reason_problems(job):
    """Why a held job's hold reason does not name its live blocker.

    Empty for a non-held job (a leftover hold text there is history) and
    for a held job whose one reason is text of at least HOLD_REASON_MIN
    stripped characters. Missing, whitespace, short, non-text and two
    disagreeing reasons (hold vs held_reason) are each named: a truthy
    list/number/bool passed the old validate() check."""
    if not isinstance(job, dict) or job.get("status") != "held":
        return []
    present = [(k, job[k]) for k in ("hold", "held_reason")
               if job.get(k) is not None]
    if not present:
        return ["held without a hold reason naming the live blocker"]
    out = []
    texts = []
    for k, v in present:
        if not isinstance(v, str):
            out.append(f"held {k} is not text ({type(v).__name__}); "
                       "the hold reason must name the live blocker")
        elif len(v.strip()) < HOLD_REASON_MIN:
            out.append(f"held {k} {v!r} does not name the live blocker "
                       f"(under {HOLD_REASON_MIN} characters)")
        else:
            texts.append(v.strip())
    if len(set(texts)) > 1:
        out.append("held hold and held_reason disagree; keep one reason "
                   "naming the live blocker")
    return out


def dead_worker_jobs(reg, workers):
    """[(job, worker_entry)] for running jobs whose worker is finished.

    `workers` is the workers.json entry list (dashboard rewrites it from
    the live agent list each run; ids there are the 8-character prefix of
    the full worker id in jobs.json). Only an explicit non-running status
    on a matching entry is evidence: a worker absent from the list (just
    launched, not yet recorded) and ravi-slot (judged by its Blender
    process) are never flagged, so a stale list cannot invent a death --
    a finished worker cannot un-finish. A matching running entry wins
    over a finished one. Malformed entries carry no evidence."""
    jobs = reg.get("jobs") if isinstance(reg, dict) else None
    if not isinstance(jobs, list) or not isinstance(workers, list):
        return []
    out = []
    for j in jobs:
        if not isinstance(j, dict) or j.get("status") != "running":
            continue
        wid = j.get("worker")
        if not isinstance(wid, str) or not wid or wid == "ravi-slot":
            continue
        match = [w for w in workers if isinstance(w, dict)
                 and isinstance(w.get("id"), str) and len(w["id"]) >= 8
                 and wid.startswith(w["id"])]
        if any(w.get("status") == "running" for w in match):
            continue
        dead = [w for w in match if isinstance(w.get("status"), str)
                and w["status"] and w["status"] != "running"]
        if dead:
            out.append((j, dead[0]))
    return out


# ---------- machine triggers on held jobs (SYS-DAILIES-TRIGGER, Dec 25 2026) ----------
# Kanban explicit pull policy (Kanban Guide: explicit policies for how work
# flows between states; pull criteria are the checkable condition for pulling
# a card forward): a held job that waits on an event carries
# trigger={"job": <job id>, "condition": <one of TRIGGER_CONDITIONS>} beside
# its human `hold` reason. One predicate (trigger_state) is read by every
# dashboard path -- ready buffer, launch orders, DAILIES finding -- so the
# paths cannot disagree (REV-SYS-REWORK-GATE lesson). Prose-only holds stay
# held forever; a malformed trigger never reads met (fail closed).
TRIGGER_CONDITIONS = ("job_running", "job_code_done", "job_done",
                      "pass_a_complete", "pass_b_complete", "render_complete")


def trigger_problems(trigger, job_ids=None, self_id=None):
    """[] when `trigger` is exactly {"job": id, "condition": vocabulary};
    named problems otherwise. Extra keys refuse: an unconsumed field is a
    declaration nobody checks."""
    if not isinstance(trigger, dict):
        return [f"trigger is {type(trigger).__name__}, not an object"]
    bad = []
    extra = sorted(str(k) for k in trigger if k not in ("job", "condition"))
    if extra:
        bad.append(f"trigger has unconsumed keys {extra}")
    job = trigger.get("job")
    if not isinstance(job, str) or not job or job != job.strip():
        bad.append(f"trigger job {job!r} is not a job id")
    elif job_ids is not None and job not in job_ids:
        bad.append(f"trigger job {job} is not in the register")
    elif self_id is not None and job == self_id:
        bad.append(f"trigger job {job} is the job itself")
    cond = trigger.get("condition")
    if cond not in TRIGGER_CONDITIONS:
        bad.append(f"trigger condition {cond!r} not in {list(TRIGGER_CONDITIONS)}")
    return bad


def _finite_num(v):
    """v as a float when it is a finite non-bool number, else None.
    Every numeric the trigger predicate consumes goes through here:
    inf odd_done read met and inf/nan total/rate crashed preview_state
    unnamed (REV-SYS-DAILIES-TRIGGER) -- non-finite is unproven, never met."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        f = float(v)
    except (OverflowError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _count(v, hi):
    """v as an int frame count in [0, hi], else None. Bool, non-finite,
    fractional, negative and over-range counts are invalid evidence
    (stale extras past the pass total prove a mismatched folder/total,
    not completion), never clamped into range."""
    f = _finite_num(v)
    if f is None or f != int(f) or f < 0 or f > hi:
        return None
    return int(f)


def _render_numbers(render):
    """(total, odd, even, done) validated from a renderstat dict, each
    None when missing/invalid. Counts are distinct in-range frame
    numbers (renderstat.parity_counts); here they are range-checked
    against the pass totals so a count past its pass cannot read met."""
    if not isinstance(render, dict):
        return None, None, None, None
    tf = _finite_num(render.get("total"))
    if tf is None or tf != int(tf) or tf <= 0:
        return None, None, None, None
    total = int(tf)
    odd = _count(render.get("odd_done"), (total + 1) // 2)
    even = _count(render.get("even_done"), total // 2)
    done = _count(render.get("done"), total)
    return total, odd, even, done


def _trigger_eta(cond, render, now):
    """Epoch ETA for a render-pass condition from renderstat numbers, or None.
    Pass A = odd frames, pass B = even frames (two-pass preview standard).
    Any non-finite total/rate/count/time is ETA unknown, never a crash
    and never an infinite ETA handed to the clock formatter."""
    total, odd, even, done = _render_numbers(render)
    if total is None:
        return None
    rate = _finite_num(render.get("s_per_frame"))
    if rate is None or rate <= 0:
        return None
    if cond == "pass_a_complete":
        want, have = (total + 1) // 2, odd
    elif cond == "pass_b_complete":
        want, have = total // 2, even
    else:
        want, have = total, done
    if have is None:
        return None
    base = _finite_num(render.get("last_frame_t"))
    if base is None:
        base = _finite_num(now)
    if base is None:
        return None
    eta = base + rate * max(0, want - have)
    return eta if math.isfinite(eta) else None


def trigger_state(job, reg, render=None, now=None):
    """{'state': absent|malformed|unmet|met, 'job', 'condition',
    'target_status', 'eta', 'detail', 'problems'} for one job's trigger.
    `render` is a renderstat.progress() dict (pass conditions read its
    odd_done/even_done distinct in-range frame counts; parity evidence
    requires render["job"] == the trigger job -- a missing/None/other
    job proves nothing -- and every consumed number is finite-checked,
    so inf/nan/bool/fractional/over-range counts read unmet by name)."""
    jobs = (reg or {}).get("jobs", []) if isinstance(reg, dict) else []
    byid = {j.get("id"): j for j in jobs if isinstance(j, dict)}
    trig = job.get("trigger") if isinstance(job, dict) else None
    if trig is None:
        return dict(state="absent", job=None, condition=None, target_status=None,
                    eta=None, detail="no structured trigger", problems=[])
    bad = trigger_problems(trig, set(byid), job.get("id"))
    if bad:
        return dict(state="malformed", job=trig.get("job") if isinstance(trig, dict) else None,
                    condition=trig.get("condition") if isinstance(trig, dict) else None,
                    target_status=None, eta=None,
                    detail="unmachine-readable trigger: " + "; ".join(bad), problems=bad)
    target, cond = trig["job"], trig["condition"]
    tstatus = byid[target].get("status")
    if _finish_in_future(byid[target], now):
        return dict(state="unmet", job=target, condition=cond,
                    target_status=tstatus, eta=None,
                    detail=f"{target} finish stamp is in the future; "
                           "not finished yet",
                    problems=[])
    met, detail = False, f"{target} is {tstatus}"
    if cond == "job_running":
        met = tstatus in ("running", "code-done", "done")
    elif cond == "job_code_done":
        met = tstatus in ("code-done", "done")
    elif cond == "job_done":
        met = tstatus == "done"
    total_bound = False
    if cond in ("job_running", "job_code_done", "job_done"):
        pass
    else:   # render-pass conditions: distinct-frame parity is the evidence
        r = render if isinstance(render, dict) else {}
        if tstatus == "done":
            met, detail = True, f"{target} is done"
        elif r.get("job") != target:
            detail = (f"{target} is {tstatus}; render evidence job is "
                      f"{r.get('job')!r}, not {target}: parity unproven")
        else:
            total, odd, even, done = _render_numbers(r)
            # Total bound to the target render's declared render_total:
            # total=2/odd_done=1 read pass A met for a 2748-frame render
            # (REV-SYS-DAILIES-TRIGGER-2 flag). Missing/malformed
            # declaration or a mismatched total is unproven by name.
            ev = _finite_num(byid[target].get("render_total"))
            expected = int(ev) if ev is not None and ev == int(ev) and ev > 0 else None
            if total is None:
                detail = (f"{target} is {tstatus}; render total "
                          f"{r.get('total')!r} is not a finite positive frame count")
            elif expected is None or total != expected:
                detail = (f"{target} is {tstatus}; render total {total} is not "
                          f"bound to {target} render_total "
                          f"{byid[target].get('render_total')!r}: parity unproven")
            else:
                total_bound = True
                odd_want, even_want = (total + 1) // 2, total // 2
                if cond == "pass_a_complete":
                    met = odd is not None and odd >= odd_want
                    detail = (f"{target} pass A (odd frames) "
                              f"{odd if odd is not None else 'invalid'} of {odd_want} done")
                elif cond == "pass_b_complete":
                    met = even is not None and even >= even_want
                    detail = (f"{target} pass B (even frames) "
                              f"{even if even is not None else 'invalid'} of {even_want} done")
                else:
                    met = (odd is not None and even is not None
                           and odd >= odd_want and even >= even_want)
                    detail = (f"{target} render odd {odd if odd is not None else 'invalid'}"
                              f"/{odd_want} + even {even if even is not None else 'invalid'}"
                              f"/{even_want} frames done")
                # A count field PRESENT but impossible (non-finite, bool,
                # fractional, negative, over-range) makes the whole
                # evidence dict unproven, whichever pass it names.
                invalid = [f for f, v in (("odd_done", odd), ("even_done", even),
                                          ("done", done))
                           if f in r and v is None]
                if invalid:
                    met = False
                    detail += ("; parity evidence invalid ("
                               + " ".join(f"{f}={r.get(f)!r}" for f in invalid)
                               + ": finite in-range counts required)")
    # ETA only from evidence for THIS job: a render dict naming another
    # (or no) job gives no ETA either, not only no parity proof.
    eta = None
    if not met and total_bound and isinstance(render, dict) \
            and render.get("job") == target:
        eta = _trigger_eta(cond, render, now)
    return dict(state="met" if met else "unmet", job=target, condition=cond,
                target_status=tstatus, eta=eta,
                detail=detail, problems=[])


# ---------- structured waiting-on-Hadi blocker (SYS-STALEHOLD-HADI-WAIT) --
# A held job whose only live blocker is Hadi watching/deciding carries
# waiting_on = {"who": "hadi", "since": <ISO with offset>,
# "delivered": [<job ids already delivered to Hadi>]} beside its human
# hold reason. Before this the field was the prose string "hadi"
# (LOCK-U3, Dec 26): STALEHOLD could not name that blocker, so it fired
# every dashboard ordering the lock released unseen or re-held behind a
# fake job. The delivered list is the evidence the wait is real: at
# least one register job, already done/superseded, that put the thing
# in front of Hadi -- an empty or undelivered list would quiet the
# finding with no delivery behind it. One predicate
# (hadi_wait_problems / waiting_on_hadi) is read by jobsdb.validate
# (write edge), drift_check STALEHOLD (auditor) and dashboard counting
# (picture), so the three cannot disagree. A malformed blocker never
# reads as a wait: STALEHOLD fires naming it, jobsdb refuses it.
HADI_WAIT_KEYS = ("who", "since", "delivered")


def hadi_wait_problems(job, byid=None, now=None):
    """[] when job carries a well-formed waiting_on blocker, else the
    named problems. A job without waiting_on has no problems here
    (absence is not a wait and not malformed). byid (id -> job), when
    given, proves every delivered id exists and already finished;
    now (epoch), when given, proves since is not in the future."""
    if not isinstance(job, dict) or job.get("waiting_on") is None:
        return []
    w = job["waiting_on"]
    form = ('waiting_on must be {"who": "hadi", "since": <ISO time '
            'with offset>, "delivered": [<delivered job ids>]}')
    if not isinstance(w, dict):
        return [f"{form}, got {w!r}"]
    out = []
    extra = sorted(str(k) for k in w if k not in HADI_WAIT_KEYS)
    missing = [k for k in HADI_WAIT_KEYS if k not in w]
    if extra:
        out.append(f"waiting_on has unconsumed keys {extra}")
    if missing:
        out.append(f"waiting_on is missing {missing}")
    if "who" in w and w["who"] != "hadi":
        out.append(f"waiting_on who {w['who']!r} is not \"hadi\"")
    if "since" in w:
        since = w["since"]
        parsed = None
        if isinstance(since, str):
            import datetime as _dt
            try:
                parsed = _dt.datetime.fromisoformat(since)
            except ValueError:
                parsed = None
        if parsed is None or parsed.tzinfo is None:
            out.append(f"waiting_on since {since!r} is not an ISO time "
                       f"with offset")
        elif now is not None:
            try:
                if parsed.timestamp() > now:
                    out.append(f"waiting_on since {since!r} is in the "
                               f"future")
            except (OverflowError, OSError, ValueError):
                out.append(f"waiting_on since {since!r} is not a "
                           f"representable time")
    if "delivered" in w:
        delivered = w["delivered"]
        if not isinstance(delivered, list) or not delivered:
            out.append("waiting_on delivered must name at least one "
                       "job already delivered to Hadi")
        else:
            seen = set()
            for d in delivered:
                if not isinstance(d, str) or not d or d != d.strip():
                    out.append(f"waiting_on delivered entry {d!r} is "
                               f"not an exact job id")
                elif d in seen:
                    out.append(f"waiting_on delivered names {d} twice")
                elif d == job.get("id"):
                    out.append("waiting_on delivered names the job itself")
                elif byid is not None and d not in byid:
                    out.append(f"waiting_on delivered {d} is not in "
                               f"the register")
                elif byid is not None and isinstance(byid.get(d), dict) \
                        and byid[d].get("status") not in ("done",
                                                          "superseded"):
                    out.append(f"waiting_on delivered {d} is "
                               f"{byid[d].get('status')!r}, not delivered "
                               f"yet")
                if isinstance(d, str):
                    seen.add(d)
    return out


def waiting_on_hadi(job, byid=None, now=None):
    """True only for a well-formed structured Hadi wait. Prose or
    malformed waiting_on values are not a wait any consumer may count
    or stay silent for (readiness stays fail-closed separately:
    is_ready_job blocks on any truthy waiting_on)."""
    return isinstance(job, dict) and job.get("waiting_on") is not None \
        and not hadi_wait_problems(job, byid, now)


def _clock(t):
    import datetime as _dt
    from zoneinfo import ZoneInfo
    return _dt.datetime.fromtimestamp(t, ZoneInfo("America/New_York")).strftime("%H:%M")


def preview_job(reg):
    """The live preview/daily delivery job, or None. Identified ONLY by
    the explicit marker preview_delivery: true on the job (set through
    jobsdb when the delivery job is registered): substring matching over
    id+task let any held job merely mentioning "preview" shadow the real
    delivery job (REV-SYS-DAILIES-TRIGGER). No marked live job = None,
    and preview_state orders the generic send -- visible, never a
    silently wrong job named. Several marked: the one actually
    delivering wins (running, then code-done), then held (waiting its
    trigger), scheduled, waiting_blender_admission; register order
    breaks ties. A stale marked held job must not shadow a running
    delivery (REV-SYS-DAILIES-TRIGGER-2 flag)."""
    cands = []
    for i, j in enumerate((reg or {}).get("jobs", []) if isinstance(reg, dict) else []):
        if not isinstance(j, dict) or j.get("preview_delivery") is not True:
            continue
        if not isinstance(j.get("id"), str) or not j["id"]:
            continue   # unnameable candidate: never crash the finding
        if j.get("status") not in ("held", "scheduled", "running",
                                   "code-done", "waiting_blender_admission"):
            continue
        rank = ({"running": 0, "code-done": 1, "held": 2, "scheduled": 3}
                .get(j.get("status"), 4), i)
        cands.append((rank, j))
    return min(cands, key=lambda x: x[0])[1] if cands else None


_CHAIN_LIVE = ("scheduled", "running", "code-done",
               "waiting_blender_admission")


def _stall_note(job, now):
    """(stalled_detail|None, unproven_detail|None) for one running job:
    stalled only when elapsed is proven past 2x a finite positive
    est_min; a missing/invalid estimate or start time is named
    unproven, never silently read as not stalled."""
    est = _finite_num(job.get("est_min"))
    raw_start = job.get("started_at") or job.get("started")
    start = None
    if isinstance(raw_start, (int, float)) and not isinstance(raw_start, bool):
        start = _finite_num(raw_start)
    elif isinstance(raw_start, str) and raw_start.strip():
        from drift_check import parse_t
        start = _finite_num(parse_t(raw_start))
    now_f = _finite_num(now)
    if est is None or est <= 0 or start is None or now_f is None \
            or start > now_f:
        return None, (f"{job.get('id')} stall unproven "
                      f"(est_min {job.get('est_min')!r}, "
                      f"started {raw_start!r})")
    elapsed_min = (now_f - start) / 60
    if elapsed_min > 2 * est:
        return (f"{job.get('id')} running {elapsed_min:.0f} min, past 2x "
                f"its {est:g} min estimate"), None
    return None, None


def daily_chain(job, reg, now=None):
    """Dependency-chain state of a preview/daily job
    (SYS-AUDITOR-DAILIES-RULE): {'state': live|ready|stalled|broken,
    'waiting': [ids], 'detail': str}. Live = at least one unfinished
    dependency, every unfinished dependency in a live status
    (scheduled/running/code-done/waiting_blender_admission), none
    proven past 2x its estimate. Ready = no unfinished dependency.
    Broken = a dependency missing, superseded, held, unknown-status,
    cyclic, or a malformed depends_on -- the daily can never release
    on that chain. The preview job itself running past 2x is stalled."""
    jobs = (reg or {}).get("jobs", []) if isinstance(reg, dict) else []
    byid = {j.get("id"): j for j in jobs if isinstance(j, dict)}
    waiting, stalled, broken, unproven = [], [], [], []
    if job.get("status") == "running":
        s, u = _stall_note(job, now)
        if s:
            stalled.append(s)
        elif u:
            unproven.append(u)

    def walk(owner, seen):
        deps = owner.get("depends_on")
        if deps is None:
            return
        if not isinstance(deps, list):
            broken.append(f"{owner.get('id')} depends_on is "
                          f"{type(deps).__name__}, not a list")
            return
        for dep_id in deps:
            if not isinstance(dep_id, str) or not dep_id:
                broken.append(f"{owner.get('id')} dependency {dep_id!r} "
                              f"is not a job id")
                continue
            if dep_id in seen:
                broken.append(f"dependency cycle through {dep_id}")
                continue
            dep = byid.get(dep_id)
            if dep is None:
                broken.append(f"dependency {dep_id} is not in the register")
                continue
            status = dep.get("status")
            if status == "done" and not _finish_in_future(dep, now):
                continue
            if status == "done":
                if dep_id not in waiting:
                    waiting.append(dep_id)
                continue
            if status not in _CHAIN_LIVE:
                broken.append(f"dependency {dep_id} is {status}")
                continue
            if dep_id not in waiting:
                waiting.append(dep_id)
            if status == "running":
                s, u = _stall_note(dep, now)
                if s:
                    stalled.append(s)
                elif u:
                    unproven.append(u)
            walk(dep, seen | {dep_id})

    walk(job, {job.get("id")})
    notes = stalled + broken + unproven
    if stalled:
        state = "stalled"
    elif broken:
        state = "broken"
    elif waiting:
        state = "live"
    else:
        state = "ready"
    return dict(state=state, waiting=waiting,
                detail="; ".join(notes))


def preview_state(reg, render=None, now=None):
    """DAILIES wording from evidence: the live preview job, its trigger
    state and ETA, and the order that state earns. One source for the drift
    DAILIES finding and the constraint-panel diagnosis, so the two panels
    cannot order different things (DASH-PROBLEM-STALE).

    SYS-AUDITOR-DAILIES-RULE: a scheduled daily waiting on a live
    dependency chain is accepted -- the age of the last watchable
    thing is information beside it, not a repeated binding order that
    cannot be carried out. Escalation is only: no daily job at all, a
    broken chain, a chain (or the daily itself) proven past 2x its
    estimate, a met trigger not yet sent, a held daily with no
    structured trigger (a prose hold never releases itself), a
    malformed trigger, or a scheduled daily whose dependencies are
    done and which nobody launched."""
    job = preview_job(reg)
    if job is None:
        return dict(job=None, state="absent", eta=None,
                    evidence="no live preview/daily job in the register",
                    order="DO NOW: Ravi send Hadi a preview of the latest changed stretch and log it in dailies.json. Done when the newest dailies entry is under 60 min old.")
    jid = job["id"]
    chain = daily_chain(job, reg, now)
    if chain["state"] in ("stalled", "broken"):
        return dict(job=jid, state=chain["state"], eta=None,
                    evidence=(f"preview job {jid} dependency chain "
                              f"{chain['state']}: {chain['detail']}"),
                    order=(f"DO NOW: Ravi fix the {chain['state']} chain "
                           f"behind {jid} ({chain['detail']}). Done when "
                           f"the chain is live again or the daily is sent "
                           f"and logged in dailies.json."))
    if job.get("status") == "running":
        extra = f"; {chain['detail']}" if chain["detail"] else ""
        return dict(job=jid, state="running", eta=None,
                    evidence=f"preview job {jid} is running{extra}",
                    order=f"No action required: preview job {jid} is running; the daily lands when it sends.")
    st = trigger_state(job, reg, render, now)
    if st["state"] == "unmet":
        eta = f"ETA ~{_clock(st['eta'])} (estimate)" if st["eta"] else "ETA unknown"
        return dict(job=jid, state="unmet", eta=st["eta"],
                    evidence=f"preview job {jid} trigger {st['condition']} on {st['job']} unmet ({st['detail']}), {eta}",
                    order=f"No action required: preview job {jid} trigger is unmet, {eta}; its launch order fires the dashboard cycle the trigger is met.")
    if st["state"] == "met":
        return dict(job=jid, state="met", eta=None,
                    evidence=f"preview job {jid} trigger {st['condition']} on {st['job']} met ({st['detail']})",
                    order="DO NOW: Ravi send Hadi a preview of the latest changed stretch and log it in dailies.json. Done when the newest dailies entry is under 60 min old.")
    if st["state"] == "malformed":
        return dict(job=jid, state="malformed", eta=None,
                    evidence=f"preview job {jid} has an unmachine-readable trigger ({st['detail']})",
                    order=f"DO NOW: Ravi write {jid}'s structured trigger (job and condition) through jobsdb. Done when {jid} carries a trigger the dashboard can check and DAILIES names its state and ETA.")
    # No structured trigger at all: name that, never "prose-only hold ''".
    if job.get("status") in ("scheduled", "code-done",
                             "waiting_blender_admission") \
            and chain["state"] == "live":
        extra = f"; {chain['detail']}" if chain["detail"] else ""
        return dict(job=jid, state="waiting_deps", eta=None,
                    evidence=(f"preview job {jid} is {job.get('status')} "
                              f"behind live dependencies "
                              f"{', '.join(chain['waiting'])}; no structured "
                              f"trigger (trigger field missing), "
                              f"dependencies are the release condition{extra}"),
                    order=(f"No action required: preview job {jid} waits on "
                           f"its live dependency chain; it launches when "
                           f"the chain finishes and the daily lands when "
                           f"it sends."))
    if job.get("status") in ("scheduled", "code-done",
                             "waiting_blender_admission"):
        # SYS-ROLES-FIX-LIVE5-TEMPLATES: the launch order passes the same
        # launch permission as every other launch path (gated_ready:
        # review column + claim-proof + type vocabulary), so its LIVE-5
        # classification 'gated' is true at emission, not asserted. At a
        # full review column the order is reviews first; a claim-blocked
        # daily earns the claim_proof order, never a launch.
        n_rev = awaiting_review_count(reg)
        if not gated_ready([job], n_rev, reg):
            if review_gate_binds(n_rev) and not _is_review(job):
                return dict(
                    job=jid, state="ready", eta=None,
                    evidence=(f"preview job {jid} is ready, not launched; "
                              f"review column full ({n_rev} awaiting "
                              f"review), so reviews launch before it"),
                    order=(f"DO NOW: Ravi launch reviews for the "
                           f"code-done jobs before launching {jid} and "
                           f"sending the daily; reviews launch before any "
                           f"new build while the review column is full. "
                           f"Done when awaiting review is under "
                           f"{REVIEW_CAP} and {jid} is running or the "
                           f"newest dailies entry is under 60 min old."))
            return dict(
                job=jid, state="ready", eta=None,
                evidence=(f"preview job {jid} is ready, not launched; "
                          f"gated_ready excludes it: "
                          f"{'; '.join(claim_proof_problems(job, reg))}"),
                order=(f"DO NOW: Ravi complete {jid}'s claim_proof in "
                       f"jobs.json (scope class/single, finite boundary "
                       f"with out of scope, reference, known_bad, "
                       f"live_shape, and enumeration test for a class "
                       f"claim) before launching it. Done when "
                       f"gated_ready includes {jid} and jobsdb check "
                       f"passes."))
        return dict(job=jid, state="ready", eta=None,
                    evidence=(f"preview job {jid} has no structured trigger "
                              f"(trigger field missing) and no unfinished "
                              f"dependencies: ready, not launched"),
                    order=(f"DO NOW: Ravi launch {jid} and send the daily. "
                           f"Done when {jid} is running or the newest "
                           f"dailies entry is under 60 min old."))
    hold = str(job.get("hold") or job.get("held_reason") or "").strip()
    why = f"prose-only hold {hold!r}" if hold else \
        "no structured trigger (trigger field missing) and no hold reason"
    return dict(job=jid, state="absent", eta=None,
                evidence=f"preview job {jid} has an unmachine-readable trigger ({why})",
                order=f"DO NOW: Ravi write {jid}'s structured trigger (job and condition) through jobsdb. Done when {jid} carries a trigger the dashboard can check and DAILIES names its state and ETA.")



def _positive_neutral(item):
    """Unit-neutral only when positively declared/shared infrastructure."""
    for key in ("unit", "units"):
        if key in item and item[key] is not None:
            return not parse_units(item[key])
    if job_types(item) == {"ops"}:
        return True
    segs = {x.upper() for x in re.split(r"[-_]", str(item.get("id") or ""))}
    return bool(segs & {"KIT", "GATE", "DASH"})


def rank(item, allowed, reg=None, render=None):
    """0 = focus-unit work, 1 = positively unit-neutral, None = out of
    focus, held, or unit unproven. Refill orders 0, then 1, never None.
    A held job whose machine trigger is met ranks by its unit again: the
    hold was the trigger, and the trigger fired (SYS-DAILIES-TRIGGER)."""
    if held(item) and not (reg is not None
                           and trigger_state(item, reg, render)["state"] == "met"):
        return None
    if not allowed:
        return 0
    units = item_units(item)
    if not units:
        return 1 if _positive_neutral(item) else None
    return 0 if units <= allowed else None


def in_focus(item, allowed, reg=None, render=None):
    return rank(item, allowed, reg, render) is not None


def ready_first(items, allowed, reg=None, render=None):
    """In-focus items only, focus-unit work before unit-neutral work;
    inside each rank, constraint-chain jobs first (feeds_constraint on
    the register, SYS-DAILY-FEEDS-CONSTRAINT), then register order.
    Without a register there is no chain to read, so register order
    stands."""
    feeding = feeds_constraint(reg.get("jobs", [])) \
        if isinstance(reg, dict) else set()
    ranked = [(rank(it, allowed, reg, render), i, it) for i, it in enumerate(items)]
    return [it for r, _, it in sorted(
        (x for x in ranked if x[0] is not None),
        key=lambda x: (x[0], x[2].get("id") not in feeding, x[1]))]


# Workers / WIP rule (Hadi's yes, Dec 25 2026 01:55): the minimum of three
# workers applies only when at least 3 independent current-unit jobs exist
# (running + ready, in focus); open in-focus jobs are capped at WIP_CAP;
# jobs feeding the constraint go first; out-of-focus/held work is never
# launched to reach three.
WIP_CAP = 6
MIN_WORKERS = 3

# Constraint chain (SYS-DAILY-FEEDS-CONSTRAINT, Dec 26 2026): the chain
# is every open render/draft/daily delivery job plus the unfinished
# scheduled inputs it waits on, transitively. Before this, only open
# RENDER* chains ranked first, so a ready chunk input (U3-CHUNKS-JSON,
# dep of DAILY-U3-C1, ready 4h20m) sat behind non-chain ready video in
# drift MIX at 23:28 Dec 25 while dailies aged. Identity is structural:
# preview_delivery: true (the delivery marker preview_job reads),
# render_kind "draft", the existing RENDER* id convention, or the
# DAILY-/DRAFT- id convention with no contradicting render_kind (an
# explicit render_kind final/final_queue wins over the id convention
# and never seeds as a daily). A task merely mentioning a daily and a
# preview_delivery spelling other than true never seed. Boundary:
# register/order logic only -- this ranks ready jobs in launch orders,
# it never blocks Blender, a draft, or a film check (pipeline freeze).
_CONSTRAINT_SEED_STATUSES = ("scheduled", "running", "code-done",
                             "waiting_blender_admission")
_CHAIN_MEMBER_STATUSES = ("scheduled", "waiting_blender_admission")


def _is_constraint_seed(j):
    if not isinstance(j, dict):
        return False
    jid = j.get("id")
    if not isinstance(jid, str) or not jid:
        return False
    if j.get("status") not in _CONSTRAINT_SEED_STATUSES or held(j):
        return False
    if j.get("preview_delivery") is True:
        return True
    if j.get("render_kind") == "draft":
        return True
    upper = jid.upper()
    if upper.startswith("RENDER"):
        return True
    return upper.startswith(("DAILY-", "DRAFT-")) \
        and j.get("render_kind") is None


def feeds_constraint(jobs):
    """Ids on the constraint chain: every open render/draft/daily
    delivery job (see _is_constraint_seed) and, transitively, the
    scheduled/waiting inputs it depends on. Traversal stops at a
    running/code-done/held/done/superseded/unknown dependency -- that
    input is already started or can never release the chain, so its
    own inputs no longer feed the delivery and a done chain dep is
    never ordered. Malformed depends_on (see _deps) reads as no deps:
    fail closed, never crash, never invent chain members."""
    if not isinstance(jobs, (list, tuple)):
        return set()
    byid = {j["id"]: j for j in jobs
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    seen = set()
    todo = []
    for j in jobs:
        if _is_constraint_seed(j) and j["id"] not in seen:
            seen.add(j["id"])
            todo.append(j)
    while todo:
        deps = _deps(todo.pop())
        if not deps:
            continue
        for dep in deps:
            if dep in seen:
                continue
            target = byid.get(dep)
            if target is None \
                    or target.get("status") not in _CHAIN_MEMBER_STATUSES:
                continue
            seen.add(dep)
            todo.append(target)
    return seen


def constraint_first(ready, jobs):
    """`ready` with constraint-chain jobs first, stable inside each
    group: the one ordering every launch-order path applies to its
    ready list (drift MIX/MIN3, dashboard ready lists; launch_plan
    and ready_first apply the same feeds_constraint set)."""
    feeding = feeds_constraint(jobs)
    return sorted(ready,
                  key=lambda j: not (isinstance(j, dict)
                                     and j.get("id") in feeding))


def _is_review(j):
    return "review" in job_types(j) or str(j.get("id", "")).upper().startswith("REV-")


def review_gate_binds(n_awaiting_review):
    """True when the review column is full: per-stage limits approved and
    REVIEW_CAP or more jobs awaiting review. None = unknown, no gate."""
    return bool(STAGE_LIMITS_APPROVED and n_awaiting_review is not None
                and n_awaiting_review >= REVIEW_CAP)


# ---------- system-job claim-proof gate (SYS-REWORK-GATE, Dec 25 2026) ----------
# Process review 03:54: 6 of 8 system verdicts in 01:41-03:41 were shortcut,
# 17 redo jobs; then CI freshness edges took 3 redos and the WIP gate 6, each
# review finding one more case inside a claim that outran its proof. A system
# job is READY only when its register entry names, before launch: the finite
# boundary of its claim (with what is out of scope), a reference case that
# must pass, a known-bad case that must fail, a live-data shape test, and --
# when the claim covers a class -- the mechanical enumeration/property test
# that proves the whole class, not the cases the builder happened to think
# of. Definition of Ready as an entry gate (Agile Alliance: explicit criteria
# before an item is accepted, avoiding rework from unclear completion
# criteria); class claims proven over the whole domain (property-based /
# enumeration testing, Hypothesis docs: assert what must hold for every case
# matching the specification).
# Boundary, exactly: register jobs that are system work (explicit
# kind="system", or carrying a request and inferred system by job_kind),
# and -- SYS-VIDEO-CLAIM-GATE, Dec 25 2026 -- video BUILD jobs (explicit
# kind="video", or carrying a request and inferred video by job_kind, with
# "build" among their types). Process review 07:39: all 5 first-round
# shortcuts that window were video spec/check builds, 4 already carrying a
# claim_proof whose enumeration was never named, because this gate applied
# to system jobs only. A video build must declare its claim scope before
# launch: scope="class" needs the full proof above (enumeration included);
# scope="single" (a single-instance fix making no class claim) needs only
# its finite boundary naming that instance and what is out of scope; no
# declaration at all fails closed -- an undeclared claim cannot be told
# from a class claim (U2-SPEC, "round-trip PASS every frame", carried no
# claim_proof). Out of scope: video review/research/ops/publish jobs, plan
# blocks (no request/kind; the register entry is where a brief is defined),
# scheduled registration itself (an entry may be completed before launch),
# historical done/superseded entries (validate enforces running/code-done
# only; gated_ready filters launch orders), and the truth of the named
# proof or of a "single" declaration (the review judges that; this gate
# only refuses unnamed proof). Types are read through job_types, so a
# composite spelling ("research+build", live: CYCLES-U56) counts as build
# (SYS-VIDEO-CLAIM-GATE-2: the atomic-string read launch-ordered it with
# no claim_proof); a type token outside KNOWN_TYPES fails closed for a
# gated kind -- named as the problem, no claim_proof completes it, fix
# the spelling. Enforced at launch (gated_ready, every
# launch-order path) and at running/code-done (jobsdb.validate, so review
# is never reached on an unnamed claim). claim_proof_problems is the ONE
# predicate at every enforcement point, register threaded through.
CLAIM_PROOF_FIELDS = ("boundary", "reference", "known_bad", "live_shape")
_ENUM_TOKENS = ("enumerat", "property", "ast", "discovery")


def _is_video_build(j, reg=None, register=False):
    if "build" not in job_types(j):
        return False
    if j.get("kind") == "video":
        return True
    if j.get("kind") == "system":
        return False
    if not register and not (j.get("request") or j.get("requests")):
        return False   # plan block / fixture: not a register entry
    return job_kind(j, reg) == "video"


def needs_claim_proof(j, reg=None, register=False):
    """register=True: `j` is an entry of the job register (jobsdb write
    edge, drift r_hygiene), never a dashboard plan block, so the
    no-kind/no-request plan-block exemption below does not apply
    (SYS-REGISTER-CLAIMPROOF-AT-ENTRY, Dec 25 2026: U3-GEN-BUILD and four
    SYS-* jobs had no request/kind and escaped the gate entirely)."""
    if not isinstance(j, dict):
        return False
    if j.get("kind") == "system":
        return True
    if j.get("kind") == "video":
        # Build among the parsed types, or a type spelling the gate does
        # not recognise: fail closed, never classify by the known half.
        return _is_video_build(j, reg, register) or bool(unrecognised_types(j))
    if not register and not (j.get("request") or j.get("requests")):
        return False   # plan block / fixture: not a register entry
    return job_kind(j, reg) == "system" or _is_video_build(j, reg, register) \
        or bool(unrecognised_types(j))


def claim_proof_problems(j, reg=None, register=False):
    """[] when the job needs no claim_proof or carries a complete one.
    register=True for register entries (see needs_claim_proof)."""
    if not needs_claim_proof(j, reg, register=register):
        return []
    bad = []
    unrec = unrecognised_types(j)
    if unrec:
        # An unrecognised type spelling is itself the problem, named:
        # the gate cannot tell what worker this is, so no claim_proof
        # completes it -- fix the spelling (KNOWN_TYPES, "+" composites).
        bad.append(f"unrecognised type spelling {sorted(unrec)} "
                   f"(known: {', '.join(KNOWN_TYPES)}, '+' composites)")
    cp = j.get("claim_proof")
    if not isinstance(cp, dict):
        return bad + ["no claim_proof"]
    scope = cp.get("scope")
    if scope not in ("class", "single"):
        bad.append("claim_proof.scope must be 'class' or 'single'")
    if scope == "single" and _is_video_build(j, reg, register):
        # Single-instance video fix, no class claim: the finite boundary
        # naming the instance is the whole declaration (see boundary note).
        fields = ("boundary",)
    else:
        fields = CLAIM_PROOF_FIELDS
    for f in fields:
        v = cp.get(f)
        if not isinstance(v, str) or len(v.strip()) < 12:
            bad.append(f"claim_proof.{f} missing or too short to name a case")
    b = cp.get("boundary")
    if isinstance(b, str) and "out of scope" not in b.lower():
        bad.append("claim_proof.boundary must state what is out of scope")
    if scope == "class":
        e = cp.get("enumeration")
        if not isinstance(e, str) or len(e.strip()) < 12 \
                or "test" not in e.lower() \
                or not any(t in e.lower() for t in _ENUM_TOKENS):
            bad.append("claim_proof.enumeration must name the mechanical "
                       "enumeration/property test proving the whole class")
    # SYS-CLAIM-GATE-ENUM-SOURCE: a class claim on a BUILD (check code)
    # must point to a dimensions manifest the gate checks mechanically
    # (claim_dims G1-G5, CLAIMPROOF-QUALITY-U3 round 3 as rescoped). A
    # manifest, once declared, is always checked; with none, a job that
    # launched before claim_dims.CUTOVER keeps the old gate (listed by
    # name by claim_dims.manifest_needed), anything launched after fails
    # closed. Review/research/ops class claims are outside this gate.
    if is_class_build(j):
        import claim_dims
        if cp.get("dimensions") is not None:
            bad += claim_dims.problems(j, cp, reg)
        elif not claim_dims.grandfathered(j):
            bad.append("claim_proof.dimensions manifest required for a class "
                       "build claim launched from %s (G1-G5 derived by "
                       "claim_dims; see CLAIMPROOF-QUALITY-U3.md round 3)"
                       % claim_dims.CUTOVER)
    return bad


def is_class_build(j):
    """Class claim on a job whose parsed types include build."""
    if not isinstance(j, dict):
        return False
    cp = j.get("claim_proof")
    return isinstance(cp, dict) and cp.get("scope") == "class" \
        and "build" in job_types(j)


def awaiting_review_count(reg):
    """Code-done in-focus jobs awaiting review (no running review covers
    them), or None if unmeasurable."""
    if not reg:
        return None
    try:
        return len(wip_stages(reg)["awaiting_review"])
    except Exception:
        return None


def _claim_blocked(j, reg):
    """Launch-order block for the claim-proof gate, one predicate with
    jobsdb.validate / drift r_hygiene: claim_proof_problems(j, reg).
    With no register, a request-bearing review job naming reviews targets
    cannot be classified (its system-ness may be inferred from the target),
    so it fails closed unless its claim_proof is already complete
    (REV-SYS-REWORK-GATE: gated_ready without the register launch-ordered
    review-of-system jobs validate refused)."""
    if claim_proof_problems(j, reg):
        return True
    if reg is None and isinstance(j, dict) and j.get("kind") != "video" \
            and (j.get("request") or j.get("requests")) and j.get("reviews"):
        if "review" in job_types(j):
            return bool(claim_proof_problems(dict(j, kind="system")))
    return False


def _type_outside_vocabulary(j):
    """Present `type` outside the closed register vocabulary
    (SYS-VOCAB-CLOSE; SYS-REWORK-GATE-VOCAB-FIX-2). jobsdb.TYPES is the
    ONE source, read live on every call -- no second list here to drift
    from validate's. Exact spelling only, as in jobsdb.validate: a list,
    None, "" or a case/space variant is outside. An ABSENT type is not:
    validate accepts it (history/fixtures), so gated_ready must too, or
    the two consumers disagree in the other direction."""
    if not isinstance(j, dict) or "type" not in j:
        return False
    import jobsdb
    return j["type"] not in jobsdb.TYPES


def gated_ready(ready, n_awaiting_review, reg=None):
    """`ready` after the per-stage review gate (Hadi's yes, Dec 25 2026
    03:51; REV-WIP-STAGES-LIVE): a Kanban column AT its limit is full, so
    at REVIEW_CAP or more jobs awaiting review only review jobs may launch
    — no new builds into a full column; reviews always allowed. The
    over-cap warning/order stays at > REVIEW_CAP (drift_check,
    constraint_panel). None = unknown count, no gate; flag off =
    single-cap rule, no gate.

    Paths gated through here / review_gate_binds (enumerated mechanically:
    every DO NOW order template in the live ops modules is classified in
    roles/test_roles_fix.py LIVE-5, and that test fails on any new or
    reworded template until it is classified; nothing broader is claimed):
    focus.launch_plan; dashboard jobs_diag launch orders and its
    request-debt define-and-launch order; dashboard diagnose plan-block
    launch / also-ready / idle-CPU start orders, its ledger-DEBT launch
    order, its minimum-3 parallel-work launch order, its question-block
    research-worker order and its clear-the-blocker order; drift_check
    r_wip MIN3 and r_mix video/system launch orders (incl. the
    traced-problem register-and-launch order); critpath rule 1/2/3/6
    start/run orders; focus.preview_state's ready-daily launch order
    (SYS-ROLES-FIX-LIVE5-TEMPLATES: at a full review column it orders
    reviews first, a claim-blocked daily earns the claim_proof order).
    Not gated, by design: orders to launch REVIEWS
    (dashboard, method_panel, constraint_panel, drift_check r_wip),
    launch-nothing/stop-launching orders, and Blender-slot admission
    orders (constraint_panel, drift_check r_constraint) for work already
    queued at the constraint — already pulled, not a new build.

    Claim-proof gate (SYS-REWORK-GATE + SYS-VIDEO-CLAIM-GATE): a system
    register job or video build job whose entry names no complete
    claim_proof (see claim_proof_problems) is never launch-ordered, review
    column full or not; drift r_hygiene orders the entry completed. Video
    non-build jobs and plan blocks are out of scope there.
    Callers pass reg (the register) so review-of-system inference sees the
    reviews target — the same context jobsdb.validate and r_hygiene use;
    without it a request-bearing review job fails closed.

    Vocabulary gate (SYS-REWORK-GATE-VOCAB-FIX-2): a job whose present
    `type` is outside jobsdb.TYPES is never launch-ordered, whatever its
    claim_proof -- jobsdb.validate refuses that type at every status, so
    ordering its launch would contradict validate (798 of 4872 enumerated
    cells did, before this). This applies to plan blocks too: a present
    type is a claim about the worker, and only an absent type (valid in
    validate) passes unexamined."""
    ready = [j for j in ready
             if not _type_outside_vocabulary(j) and not _claim_blocked(j, reg)]
    if review_gate_binds(n_awaiting_review):
        return [j for j in ready if _is_review(j)]
    return list(ready)


def launch_plan(ready, n_workers, n_running_focus, feeding=(), n_awaiting_review=None, reg=None):
    """Return (to_launch, minimum_applies). `ready` must already be
    in-focus (ready_first). Constraint-feeding jobs first, then ready order.
    minimum_applies = at least MIN_WORKERS independent in-focus jobs exist.
    Per-stage limits (Hadi's yes, Dec 25 2026 03:51, Kanban column limits):
    while STAGE_LIMITS_APPROVED and REVIEW_CAP or more jobs await review
    (code-done), only review jobs may launch — no new builds — and the
    in-progress cap is IN_PROGRESS_CAP. Pass n_awaiting_review (len of
    wip_stages()['awaiting_review']); None = unknown, no review gate."""
    feeding = set(feeding)
    if not feeding and isinstance(reg, dict):
        # A caller that hands over the register but no feeding set still
        # gets constraint-first ordering (SYS-DAILY-FEEDS-CONSTRAINT):
        # the chain is read from the register, never re-derived per path.
        feeding = feeds_constraint(reg.get("jobs", []))
    ready = gated_ready(ready, n_awaiting_review, reg)
    ordered = sorted(enumerate(ready), key=lambda x: (x[1].get("id") not in feeding, x[0]))
    ordered = [it for _, it in ordered]
    independent = n_running_focus + len(ordered)
    minimum_applies = independent >= MIN_WORKERS
    # Below three workers every ready in-focus job is launched (up to three);
    # minimum_applies only decides whether a shortfall is a "minimum 3" fault
    # or plain free capacity. Never above WIP_CAP running in-focus jobs.
    room_workers = max(0, MIN_WORKERS - n_workers)
    # Launching a scheduled job does not add open work (it was already open);
    # the cap bounds how many in-focus jobs run at once.
    cap = IN_PROGRESS_CAP if STAGE_LIMITS_APPROVED else WIP_CAP
    room_cap = max(0, cap - n_running_focus)
    n = min(room_workers, room_cap, len(ordered))
    return ordered[:n], minimum_applies


# Kanban WIP (REV-DASH-V2 S2, Dec 25 2026): WIP = started but not finished.
WIP_STATUSES = ("running", "code-done", "waiting_blender_admission")
_DONE = ("done", "code-done", "superseded")

# A dependency whose finish stamp is still in the future is not finished,
# whatever its status says (SYS-FUTURE-STAMP-CLEANUP, Dec 26 2026: UTC
# clock times labelled -05:00 put finished_at hours ahead, and ready
# reads trusted status alone, so dependents read ready early). Same
# 5-minute clock-skew allowance as jobsdb.FUTURE_SKEW_S. No finish stamp
# at all stays finished (380 live done jobs carry none; history).
_FUTURE_SKEW_S = 300
_FINISH_FIELDS = ("finished_at", "finished", "closed_at")


def _finish_in_future(j, now=None):
    if not isinstance(j, dict):
        return False
    import time as _time
    from drift_check import parse_t
    now = _time.time() if now is None else now
    for k in _FINISH_FIELDS:
        v = j.get(k)
        if v is None or isinstance(v, bool):
            continue
        t = parse_t(v)
        if t is not None and math.isfinite(t) and t > now + _FUTURE_SKEW_S:
            return True
    return False


def _dep_finished(j, now=None):
    return (isinstance(j, dict) and j.get("status") in _DONE
            and not _finish_in_future(j, now))


def _deps(j):
    """Dependency ids, or None when the shape is malformed (fail closed:
    SYS-READY-HELD-FIX, Dec 26 2026 -- depends_on=42 crashed ready_jobs
    with TypeError, and a dict read its keys as dependency ids). Live
    shapes are list-of-strings and absent (census Dec 26: 793 list,
    325 absent); a comma string is the legacy spelling."""
    v = j.get("depends_on")
    if v is None:
        v = j.get("depends")
    if v is None:
        return []
    if isinstance(v, str):
        return [x.strip() for x in v.split(",") if x.strip()]
    if isinstance(v, (list, tuple)) and all(isinstance(x, str) for x in v):
        return list(v)
    return None


def _started(j):
    """waiting_blender_admission counts as WIP only once started (a worker did
    its code part, or a start time is recorded); an unstarted queued step whose
    dependencies are open is backlog."""
    if j.get("status") != "waiting_blender_admission":
        return True
    return bool(j.get("worker") or j.get("started_at") or j.get("started"))


def wip_jobs(reg):
    allowed = focus_units(reg)
    return [j for j in reg.get("jobs", []) if j.get("status") in WIP_STATUSES and _started(j)
            and rank(j, allowed) is not None]


def is_ready_job(j, reg, render=None):
    """One ready predicate (SYS-DAILIES-TRIGGER): scheduled, or held with a
    met machine trigger; in focus; every dependency finished -- except the
    trigger job itself, whose dependency is satisfied by the met condition
    (pass A completes while RENDER-U2 runs on into pass B). A scheduled job
    carrying an unmet/malformed trigger is not ready either. A job with
    waiting_on set (the structured Hadi wait, LOCK-U3; any truthy
    malformed value too, fail closed) is
    never ready whatever its status -- no code read waiting_on before, so
    a scheduled job waiting on Hadi's verdict read as launchable video
    work. Malformed depends_on fails closed (see _deps)."""
    if not isinstance(j, dict) or j.get("status") not in ("scheduled", "held"):
        return False
    if j.get("waiting_on"):
        return False
    deps = _deps(j)
    if deps is None:
        return False
    st = trigger_state(j, reg, render)
    if j.get("trigger") is not None and st["state"] != "met":
        return False
    if j.get("status") == "held" and st["state"] != "met":
        return False
    if rank(j, focus_units(reg), reg, render) is None:
        return False
    byid = {x.get("id"): x for x in (reg or {}).get("jobs", [])
            if isinstance(x, dict)}
    return all(_dep_finished(byid.get(d))
               or (st["state"] == "met" and d == st["job"])
               for d in deps)


def ready_jobs(reg, render=None):
    """Ready buffer: scheduled (or held with met trigger), in focus, every
    dependency finished. `render` is renderstat.progress() for pass triggers;
    without it a pass trigger reads unmet, never guessed met."""
    return [j for j in (reg or {}).get("jobs", []) if is_ready_job(j, reg, render)]


# Job kind (Hadi, Dec 25 2026 02:11-02:13, H132): video = makes or checks film
# output; system = improves the production system (dashboard, audits, register,
# skills, kit/check tooling). Explicit `kind` wins.
SYSTEM_ID = ("DASH", "SYS", "AUDIT", "REG", "OPS", "SKILL", "CI", "JOBS", "KIT", "LEDGER", "DRIFT",
             "SELF", "RQ", "CHECK", "REV-DASH", "REV-PRO", "REV-UNSURE", "REV-KIT", "STD")


def job_kind(j, reg=None, _seen=()):
    k = j.get("kind")
    if k in ("video", "system"):
        return k
    jid = str(j.get("id", "")).upper()
    types = job_types(j)
    if any(jid == p or jid.startswith(p + "-") for p in SYSTEM_ID):
        return "system"
    if types == {"ops"}:
        return "system"
    if reg is not None and "review" in types:
        targets = j.get("reviews") or []
        byid = {x.get("id"): x for x in reg.get("jobs", [])}
        ks = {job_kind(byid[x], reg, _seen + (j.get("id"),))
              for x in targets if x in byid and x not in _seen}
        if ks == {"system"}:
            return "system"
    units = item_units(j)
    if units and any(u.startswith("U") for u in units):
        return "video"
    return "system"



# ---------- per-stage WIP limits (REV-ROLES, Dec 25 2026) ----------
# Kanban sets WIP limits per column. Hadi's approved cap (01:55) is 6 open focus
# jobs. REV-ROLES proposes reading it per stage: In progress (running) <= 6,
# Awaiting review (code-done) <= 3, Waiting for Blender shown apart (queued at
# the constraint); code-done under a running review is its own stage
# (under_review), never awaiting. This CHANGES what the number 6 means, so it needs Hadi's
# one-line OK: until STAGE_LIMITS_APPROVED is True the single cap stays the
# enforced rule and the stages are reported only.
STAGE_LIMITS_APPROVED = True   # Hadi tapped "Yes, split the cap by stage", Dec 25 2026 03:51 EST
IN_PROGRESS_CAP = 6
REVIEW_CAP = 3
# SYS-UNDER-REVIEW-CAP (Dec 26 2026): code-done under a running review
# counts in total started WIP (wip_jobs) but against neither stage cap.
# Whether it counts toward REVIEW_CAP, total WIP, or its own cap is
# Hadi's decision, not yet made -- None = no cap set, never invent one.
# Counting/reporting only (wip_stage_report, strip, drift note); no
# launch gate reads this.
UNDER_REVIEW_CAP = None
UNDER_REVIEW_DECISION = ("WAITING ON HADI: whether under-review counts "
                         "toward the review cap, total WIP, or its own cap")


def _review_targets_declared(j):
    """(targets, declared) from a review job's reviews/review_of fields.
    Live shapes: list of ids, or one comma-joined string (46 in register
    Dec 26); review_of is a plain string. Anything else declares targets
    nobody can read: declared True, targets empty -- it covers nothing."""
    out, declared = set(), False
    for key in ("reviews", "review_of"):
        v = j.get(key)
        if v is None or v == [] or v == "":
            continue
        declared = True
        if isinstance(v, str):
            out.update(x.strip() for x in v.split(",") if x.strip())
        elif isinstance(v, (list, tuple)):
            out.update(x for x in v if isinstance(x, str) and x.strip())
    return out, declared


def running_review_targets(reg):
    """Job ids a RUNNING review is reviewing now (SYS-AUDITOR-WIP-UNDER-
    REVIEW: Dec 25 20:48 WIP listed 5 awaiting review, 4 already under a
    running review). A review job is _is_review; its targets are the
    declared reviews/review_of ids, or -- only when nothing is declared --
    the REV-<base> convention. Scheduled/done reviews cover nothing, and a
    running build naming reviews is not a review."""
    out = set()
    for j in (reg or {}).get("jobs", []):
        if not isinstance(j, dict) or j.get("status") != "running" or not _is_review(j):
            continue
        targets, declared = _review_targets_declared(j)
        if not declared:
            jid = str(j.get("id") or "")
            if jid.upper().startswith("REV-") and len(jid) > 4:
                targets = {jid[4:]}
        out.update(t for t in targets if t != j.get("id"))
    return out


def wip_stages(reg, now=None):
    """{'in_progress': [...ids], 'awaiting_review': [...], 'under_review': [...],
    'waiting_blender': [...], 'oldest_waiting_min': float|None} over started
    in-focus jobs. A code-done job whose review is already running is
    under_review, not awaiting_review: the review cap and the launch gate
    count only builds no running review covers."""
    import time as _t
    now = now or _t.time()
    jobs = reg.get("jobs") if isinstance(reg, dict) else None
    if not isinstance(jobs, list) or any(not isinstance(j, dict) for j in jobs):
        raise ValueError("wip register: jobs is not a list of job objects; "
                         "refusing to count stages from it")
    covered = running_review_targets(reg)
    st = {"in_progress": [], "awaiting_review": [], "under_review": [], "waiting_blender": []}
    oldest = None
    for j in wip_jobs(reg):
        s = j.get("status")
        if s == "code-done" and j.get("id") in covered:
            key = "under_review"
        else:
            key = {"running": "in_progress", "code-done": "awaiting_review"}.get(s, "waiting_blender")
        st[key].append(j.get("id"))
        if key == "waiting_blender":
            from drift_check import parse_t
            t = parse_t(j.get("queued_at") or j.get("waiting_since") or j.get("finished_at") or j.get("started_at"))
            if t:
                age = (now - t) / 60
                oldest = age if oldest is None else max(oldest, age)
    st["oldest_waiting_min"] = round(oldest, 1) if oldest is not None else None
    return st


def wip_stage_report(reg, now=None):
    """One source for stage counts + caps (SYS-UNDER-REVIEW-CAP):
    wip_stages ids plus counts, review_column (awaiting + under),
    total_started, and caps with under_review None (no cap set --
    Hadi's decision, UNDER_REVIEW_DECISION). Reporting only: no
    launch gate, drift order or dashboard order may treat the
    review-column total or the awaiting cap as an under-review cap.
    Malformed register refuses by name via wip_stages."""
    st = wip_stages(reg, now)
    counts = {k: len(st[k]) for k in
              ("in_progress", "awaiting_review", "under_review",
               "waiting_blender")}
    return dict(stages=st, counts=counts,
                review_column=counts["awaiting_review"]
                + counts["under_review"],
                total_started=sum(counts.values()),
                caps=dict(in_progress=IN_PROGRESS_CAP,
                          awaiting_review=REVIEW_CAP,
                          under_review=UNDER_REVIEW_CAP),
                under_review_decision=UNDER_REVIEW_DECISION)


def under_review_count(reg):
    """Code-done in-focus jobs under a running review, or None if
    unmeasurable. No cap: see UNDER_REVIEW_CAP."""
    if not reg:
        return None
    try:
        return len(wip_stages(reg)["under_review"])
    except Exception:
        return None


# ---------- Blender-needing work (REV-ROLES defect 9) ----------
BLENDER_TYPES = {"render", "blender", "blender-session"}


def blender_waiting(reg):
    """In-focus jobs that actually need the Blender slot now: status
    waiting_blender_admission, or a ready (scheduled, deps finished) job typed
    render/blender-session. Code-only reviews and kit work never count."""
    allowed = focus_units(reg)
    out = [j for j in reg.get("jobs", []) if j.get("status") == "waiting_blender_admission"
           and rank(j, allowed) is not None]
    for j in ready_jobs(reg):
        from drift_check import _is_render_job  # one render identity (SYS-DRAFT-POLICY-3)
        if job_types(j) & BLENDER_TYPES or str(j.get("id", "")).upper().startswith("RENDER") \
                or _is_render_job(j):
            out.append(j)
    return out


# ---------- unit focus start (REV-ROLES defect 6) ----------
def focus_start(reg, unit):
    """Epoch when `unit` became the focus (jobs.json focus.starts[unit]), else None.
    Unit 1: 2026-12-25 00:06 EST (Hadi's one-unit-at-a-time order)."""
    from drift_check import parse_t
    return parse_t(((reg.get("focus") or {}).get("starts") or {}).get(unit))


def set_focus(d, unit, t_iso, note=""):
    """Register mutation (use inside jobsdb.update): make `unit` the focus and
    record its start once (never overwritten)."""
    f = d.setdefault("focus", {})
    f["unit"] = unit
    starts = f.setdefault("starts", {})
    starts.setdefault(unit, t_iso)
    if note:
        f["note"] = note
    return d
