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


def launch_plan(ready, n_workers, n_running_focus, feeding=()):
    """Return (to_launch, minimum_applies). `ready` must already be
    in-focus (ready_first). Constraint-feeding jobs first, then ready order.
    minimum_applies = at least MIN_WORKERS independent in-focus jobs exist."""
    feeding = set(feeding)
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
    room_cap = max(0, WIP_CAP - n_running_focus)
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


def job_kind(j, reg=None):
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
        ks = {job_kind(byid[x]) for x in targets if x in byid}
        if ks == {"system"}:
            return "system"
    units = item_units(j)
    if units and any(u.startswith("U") for u in units):
        return "video"
    return "system"

