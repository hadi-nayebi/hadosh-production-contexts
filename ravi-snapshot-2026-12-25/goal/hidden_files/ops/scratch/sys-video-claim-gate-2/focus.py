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
import re

MAX_UNIT = 14   # the film has 14 units; bigger numbers are not unit names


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


def _positive_neutral(item):
    """Unit-neutral only when positively declared/shared infrastructure."""
    for key in ("unit", "units"):
        if key in item and item[key] is not None:
            return not parse_units(item[key])
    if item.get("type") == "ops":
        return True
    segs = {x.upper() for x in re.split(r"[-_]", str(item.get("id") or ""))}
    return bool(segs & {"KIT", "GATE", "DASH"})


def rank(item, allowed):
    """0 = focus-unit work, 1 = positively unit-neutral, None = out of
    focus, held, or unit unproven. Refill orders 0, then 1, never None."""
    if held(item):
        return None
    if not allowed:
        return 0
    units = item_units(item)
    if not units:
        return 1 if _positive_neutral(item) else None
    return 0 if units <= allowed else None


def in_focus(item, allowed):
    return rank(item, allowed) is not None


def ready_first(items, allowed):
    """In-focus items only, focus-unit work before unit-neutral work,
    register order kept inside each rank."""
    ranked = [(rank(it, allowed), i, it) for i, it in enumerate(items)]
    return [it for r, _, it in sorted((x for x in ranked if x[0] is not None),
                                       key=lambda x: (x[0], x[1]))]


# Workers / WIP rule (Hadi's yes, Dec 25 2026 01:55): the minimum of three
# workers applies only when at least 3 independent current-unit jobs exist
# (running + ready, in focus); open in-focus jobs are capped at WIP_CAP;
# jobs feeding the constraint (the open render job's dependency chain) go
# first; out-of-focus/held work is never launched to reach three.
WIP_CAP = 6
MIN_WORKERS = 3


def feeds_constraint(jobs):
    """Ids of every job an open RENDER* job depends on, transitively."""
    byid = {j.get("id"): j for j in jobs}
    todo = [j for j in jobs if str(j.get("id", "")).upper().startswith("RENDER")
            and j.get("status") not in ("done", "superseded") and not held(j)]
    seen = set()
    while todo:
        j = todo.pop()
        deps = j.get("depends_on") or []
        if isinstance(deps, str):
            deps = [x.strip() for x in deps.split(",") if x.strip()]
        for dep in deps:
            if dep not in seen:
                seen.add(dep)
                if dep in byid:
                    todo.append(byid[dep])
    return seen


def _is_review(j):
    t = j.get("type")
    types = set(t if isinstance(t, list) else [t])
    return "review" in types or str(j.get("id", "")).upper().startswith("REV-")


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
# only refuses unnamed proof). Enforced at launch (gated_ready, every
# launch-order path) and at running/code-done (jobsdb.validate, so review
# is never reached on an unnamed claim). claim_proof_problems is the ONE
# predicate at every enforcement point, register threaded through.
CLAIM_PROOF_FIELDS = ("boundary", "reference", "known_bad", "live_shape")
_ENUM_TOKENS = ("enumerat", "property", "ast", "discovery")


def _is_video_build(j, reg=None):
    t = j.get("type")
    if "build" not in set(t if isinstance(t, list) else [t]):
        return False
    if j.get("kind") == "video":
        return True
    if j.get("kind") == "system":
        return False
    if not (j.get("request") or j.get("requests")):
        return False   # plan block / fixture: not a register entry
    return job_kind(j, reg) == "video"


def needs_claim_proof(j, reg=None):
    if not isinstance(j, dict):
        return False
    if j.get("kind") == "video":
        return _is_video_build(j, reg)
    if j.get("kind") == "system":
        return True
    if not (j.get("request") or j.get("requests")):
        return False   # plan block / fixture: not a register entry
    return job_kind(j, reg) == "system" or _is_video_build(j, reg)


def claim_proof_problems(j, reg=None):
    """[] when the job needs no claim_proof or carries a complete one."""
    if not needs_claim_proof(j, reg):
        return []
    cp = j.get("claim_proof")
    if not isinstance(cp, dict):
        return ["no claim_proof"]
    bad = []
    scope = cp.get("scope")
    if scope not in ("class", "single"):
        bad.append("claim_proof.scope must be 'class' or 'single'")
    if scope == "single" and _is_video_build(j, reg):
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
    return bad


def awaiting_review_count(reg):
    """Code-done in-focus jobs awaiting review, or None if unmeasurable."""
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
        t = j.get("type")
        if "review" in set(t if isinstance(t, list) else [t]):
            return bool(claim_proof_problems(dict(j, kind="system")))
    return False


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
    start/run orders. Not gated, by design: orders to launch REVIEWS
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
    without it a request-bearing review job fails closed."""
    ready = [j for j in ready if not _claim_blocked(j, reg)]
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


def _deps(j):
    v = j.get("depends_on")
    if v is None:
        v = j.get("depends")
    if isinstance(v, str):
        v = [x.strip() for x in v.split(",") if x.strip()]
    return list(v or [])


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


def ready_jobs(reg):
    """Ready buffer: scheduled, in focus, every dependency finished."""
    allowed = focus_units(reg)
    st = {j.get("id"): j.get("status") for j in reg.get("jobs", [])}
    return [j for j in reg.get("jobs", []) if j.get("status") == "scheduled" and rank(j, allowed) is not None
            and all(st.get(d) in _DONE for d in _deps(j))]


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
    t = j.get("type")
    types = set(t if isinstance(t, list) else [t])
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
# the constraint). This CHANGES what the number 6 means, so it needs Hadi's
# one-line OK: until STAGE_LIMITS_APPROVED is True the single cap stays the
# enforced rule and the stages are reported only.
STAGE_LIMITS_APPROVED = True   # Hadi tapped "Yes, split the cap by stage", Dec 25 2026 03:51 EST
IN_PROGRESS_CAP = 6
REVIEW_CAP = 3


def wip_stages(reg, now=None):
    """{'in_progress': [...ids], 'awaiting_review': [...], 'waiting_blender': [...],
    'oldest_waiting_min': float|None} over started in-focus jobs."""
    import time as _t
    now = now or _t.time()
    st = {"in_progress": [], "awaiting_review": [], "waiting_blender": []}
    oldest = None
    for j in wip_jobs(reg):
        s = j.get("status")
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
        t = j.get("type")
        types = set(t if isinstance(t, list) else [t])
        if types & BLENDER_TYPES or str(j.get("id", "")).upper().startswith("RENDER"):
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
