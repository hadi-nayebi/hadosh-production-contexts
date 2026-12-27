#!/usr/bin/env python3
"""Render the dyslexia-friendly work dashboard.

Usage: python3 dashboard.py [--width 1080]
       python3 dashboard.py --scratch /tmp/dash.png   (test render: writes only that file)
Inputs (beside this file): plan.json, workers.json, history.jsonl
Outputs: ~/workspace/goals/section-zero-blender-film/files/dashboard/latest.png (overwritten)
         snapshots/dash-<YYYYmmdd-HHMMSS>.png (never overwritten), diagnosis.json (machine-readable rules that fired)
"""
import json, os, sys, time, datetime as dt, shutil, re, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import focus as _focus            # current-focus check for orders (H121)
from dashstyle import *          # palette, fonts, shared drawers
from collect import blender_render_count   # renders = Blender only; ffmpeg is CPU load
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import matplotlib.dates as mdates

OPS = os.path.dirname(os.path.abspath(__file__))
GOAL = os.path.dirname(os.path.dirname(OPS))
OUT = os.path.join(GOAL, "files", "dashboard", "latest.png")
SNAP = os.path.join(OPS, "snapshots")
RUNS = os.path.join(OPS, "runs")
BUDGET_CORES = 1.5
# Closed work: done, or superseded by replacement jobs (19:30 dashboard:
# GG5/GG6/GG8 superseded still drew as future waiting bars and fired a
# false "Blocker: GG5" note). Superseded is never open work: no waiting
# bar, no blocker, no ready/open count; a dependency on it is satisfied.
CLOSED = ("done", "superseded")


def _atomic_replace(path, write):
    """Write `path` atomically: `write(tmp)` fills a temp file in the SAME
    folder, then os.replace renames it over `path` (POSIX rename is atomic
    within a filesystem). A run killed mid-write leaves the previous picture
    byte-identical (VM restart 11:09 Dec 25 deleted latest.png before the
    rerun); only a completed write ever replaces it. An empty result is
    refused by name, never renamed over a whole picture."""
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=f".{os.path.basename(path)}.", suffix=".tmp.png")
    os.close(fd)
    try:
        write(tmp)
        if not os.path.isfile(tmp) or os.path.getsize(tmp) == 0:
            raise ValueError(f"atomic write produced no picture for {path}")
        with open(tmp, "rb") as f:
            os.fsync(f.fileno())
        os.replace(tmp, path)
        dfd = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _clean_stale_temps(path):
    """Remove orphaned atomic-write temps for `path` (a killed run's leftovers).
    Call only while holding the dashboard lock, so no live writer owns one."""
    folder = os.path.dirname(os.path.abspath(path))
    prefix = f".{os.path.basename(path)}."
    try:
        names = os.listdir(folder)
    except OSError:
        return
    for name in names:
        if name.startswith(prefix) and name.endswith(".tmp.png"):
            try:
                os.unlink(os.path.join(folder, name))
            except OSError:
                pass


def _closed(x):
    return x.get("status") in CLOSED


def _open(x):
    return not _closed(x)


def load_ledger():
    """Parse asks-ledger.md table rows -> list of dicts {n, asked, ask, status, evidence}."""
    path = os.path.join(OPS, "asks-ledger.md")
    rows = []
    if not os.path.exists(path):
        return rows
    for line in open(path):
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 5 or not cells[0].isdigit():
            continue
        st = cells[3].strip().strip("*").lower()
        if st in ("waiting", "waiting on hadi", "waiting-on-hadi"):
            st = "waiting-on-hadi"
        if st not in LEDGER_KEY:
            st = "debt" if "debt" in st else st
        rows.append(dict(n=int(cells[0]), asked=cells[1], ask=cells[2], status=LEDGER_KEY.get(st, LEDGER_KEY["debt"])[0],
                         evidence=cells[4]))
    return rows


def owner_of(ev):
    e = ev.lower()
    for key, name in (("coordinator", "coordinator"), ("dashboard", "ops worker"), ("cron", "15-min job"),
                      ("build worker", "build worker"), ("hadi", "Hadi"), ("worker", "worker")):
        if key in e:
            return name
    return ev.split(",")[0].strip()   # fitted to the panel by measured width when drawn


def load():
    plan = json.load(open(os.path.join(OPS, "plan.json")))
    wp = os.path.join(OPS, "workers.json")
    workers = json.load(open(wp))["workers"] if os.path.exists(wp) else []
    hist = []
    hp = os.path.join(OPS, "history.jsonl")
    if os.path.exists(hp):
        for line in open(hp):
            try:
                hist.append(json.loads(line))
            except Exception:
                pass
    return plan, workers, hist


def hm(t):
    return ts(t).strftime("%-I:%M %p").lower().replace(" ", "")


def schedule(plan, now):
    """Return {id: (start, end, projected_bool)} with waiting blocks laid after their deps."""
    blocks = {b["id"]: b for b in plan["blocks"]}
    out = {}

    def place(bid, seen=()):
        if bid in out:
            return out[bid]
        b = blocks[bid]
        est = (b.get("est_minutes") or 10) * 60
        if b["status"] == "done":
            s = b.get("started_at") or now - est
            e = b.get("finished_at") or s + est
            out[bid] = (s, e, False)
        elif b["status"] == "superseded":
            # closed when replaced: end at its finish (or now), never future
            e = min(b.get("finished_at") or now, now)
            s = b.get("started_at") or e - est
            if s >= e:
                s = e - est
            out[bid] = (s, e, False)
        elif b["status"] in ("running", "blocked"):
            s = b.get("started_at") or now
            out[bid] = (s, max(now, s + est), True)
        else:
            dep_end = now
            for d in b.get("depends_on", []):
                if d in blocks and d not in seen:
                    dep_end = max(dep_end, place(d, seen + (bid,))[1])
            out[bid] = (dep_end, dep_end + est, True)
        return out[bid]

    for bid in blocks:
        place(bid)
    return out


# ---------------------------------------------------------------- diagnosis
def _hadi_label(ledger, plan):
    """What Hadi answers next, from the asks ledger (else a Hadi-blocked block)."""
    waiting = [r for r in ledger if r["status"] == "waiting-on-Hadi"]
    for r in reversed(waiting):
        text = f"{r['ask']} {r['evidence']}"
        m = re.search(r"(\d+)\s+(?:package\s+)?(?:decisions|answers)\b", text, re.I)
        if m and "package" in text.lower():
            return f"{m.group(1)} package answers"
    if waiting:
        ask = waiting[-1]["ask"]
        return ask if len(ask) <= 48 else ask[:47] + "…"
    for b in plan["blocks"]:
        if b["status"] == "blocked" and "hadi" in f"{b.get('title', '')} {b.get('note', '')}".lower():
            return b["title"] if len(b["title"]) <= 48 else b["title"][:47] + "…"
    return None


def _waits_on_hadi(plan, ledger, ready):
    """True when nothing open can move without Hadi: no debt, no running ask,
    no ready block, and every open block is blocked on Hadi (directly or via deps).
    Scheduled asks (a timed session, a standing rule) do not break the wait."""
    if ready or any(r["status"] not in ("done", "waiting-on-Hadi", "scheduled") for r in ledger):
        return False
    blocks = {b["id"]: b for b in plan["blocks"]}

    def block_waits(b, seen=()):
        if _closed(b):
            return True
        if b["status"] == "blocked":
            return "hadi" in f"{b.get('title', '')} {b.get('note', '')} {b.get('worker', '')}".lower()
        if b["status"] in ("waiting", "queued") and b["id"] not in seen:
            deps = [blocks[d] for d in b.get("depends_on", []) if d in blocks]
            open_deps = [d for d in deps if _open(d)]
            return bool(open_deps) and all(block_waits(d, seen + (b["id"],)) for d in open_deps)
        return False

    return all(block_waits(b) for b in plan["blocks"]) and _hadi_label(ledger, plan) is not None


# ---- atomic job register (Hadi, Dec 24 12:42): every request -> jobs; zero debt
# means every request has a job running, scheduled or done, not just a "debt none" line.
JOB_ST = {"running": ("▶ running", 0), "scheduled": ("scheduled", 1), "waiting-on-hadi": ("waiting on Hadi", 2),
          "done": ("✓ done", 3)}


def load_jobs():
    p = os.path.join(OPS, "jobs.json")
    if not os.path.exists(p):
        return None
    try:
        import jobsdb  # shared lock: never reads a half-written register (JOBS-LOCK)
        return jobsdb.read(p)
    except Exception as e:
        print(f"dashboard: jobs.json unreadable: {e}", file=sys.stderr)
        return {"requests": [], "jobs": [], "error": str(e)}


def _job_request_ids(job):
    """Request ids a job serves, from BOTH linkage fields: `request`
    (string, combined "H101,H99", or list) and `requests` (list).
    Reading only `request` showed H161/H162 (Dec 25 20:47) and H193
    (Dec 26 00:08) as NO JOB — DEBT while their jobs existed linked
    via requests[]; drift_check.r_ledger reads both, so the panels
    disagreed with the auditor too (SYS-DASH-PANELS-AGREE)."""
    out = []
    for v in (job.get("request"), job.get("requests")):
        if v is None:
            continue
        parts = v if isinstance(v, (list, tuple)) else str(v).split(",")
        for p in parts:
            p = str(p).strip()
            if p and p not in out:
                out.append(p)
    return out


def _job_deps(job):
    """Dependency ids: the register writes both "depends_on" and, since the
    Dec 24 20:48 draft-job registration, "depends". Reading only the first
    made gated jobs (FA-J1 behind PLAN-go) read as ready to launch."""
    v = job.get("depends_on") or job.get("depends") or []
    return list(v) if isinstance(v, (list, tuple)) else [v]


def _overrun_recorded(x):
    """True when cause AND fix are both written down (non-empty): the
    root-cause order's done-when is then already met, so diagnosis must
    not re-order it (Dec 24 22:44: FA-J3/J12/J15 cause+fix recorded in
    jobs.json, dashboard still ordered Ravi to measure why)."""
    if str(x.get("overrun_cause") or "").strip() and str(x.get("overrun_fix") or "").strip():
        return True
    # Plan blocks carry no such fields; their cause+fix live in the note
    # (FA1/FA5 notes, Dec 24 22:44) — written in plan.json is written.
    note = str(x.get("note") or "").lower()
    return "cause" in note and "fix" in note


# duplicate_of rule lives in request_dup (one rule for request_rows and
# drift_check.r_ledger, SYS-DEBT-DUPLICATE-2); never copy it here.
from request_dup import duplicate_state as _duplicate_state  # noqa: E402


def request_rows(reg):
    """One row per request: source, text, jobs grouped by status, debt flag, all-done flag."""
    jobs = reg.get("jobs", [])
    by_id = {r["id"]: r for r in reg.get("requests", [])}
    by_job = {j.get("id"): j for j in jobs}
    rows = []
    for r in reg.get("requests", []):
        # Third live linkage spelling: request.jobs names job ids
        # (H108/H114/H115...). A job named there serves the request
        # exactly as one carrying request/requests; missing ids serve
        # nothing. The jobs list itself dedupes, so counts never double.
        named = {jid for jid in (r.get("jobs") or []) if jid in by_job}
        js = [j for j in jobs if r["id"] in _job_request_ids(j) or j.get("id") in named]
        cnt = {k: sum(j.get("status") == k for j in js) for k in list(JOB_ST) + ["code-done", "held"]}
        # Waiting on Hadi is the structured waiting_on blocker, never a
        # status spelling (SYS-STALEHOLD-HADI-WAIT): LOCK-U3 held with
        # every dep done counted nowhere before. One predicate with
        # drift STALEHOLD and jobsdb: focus.waiting_on_hadi.
        cnt["waiting-on-hadi"] = sum(
            _focus.waiting_on_hadi(j, by_job, time.time()) for j in js
            if j.get("status") not in ("done", "superseded"))
        # A linked job carries the request whatever its status, except
        # superseded alone (replaced work carries nothing): live = any
        # non-superseded linked job, structurally, never an enumerated
        # status list -- the list omitted waiting_blender_admission, so a
        # request whose only job waited for Blender read NO JOB — DEBT
        # (REV-SYS-DASH-PANELS-AGREE, Dec 26). A request marked done
        # itself (H103, answered with no job) is not debt either. A valid
        # duplicate is closed (its jobs live under the duplicated
        # request); a broken duplicate_of marker stays open with the
        # problem named.
        dup_closed, dup_problem = _duplicate_state(r, by_id)
        hadi = str(r.get("source", "")).lower().startswith("hadi")   # "detected ..."/"Ravi detected" = detected
        live_js = [j for j in js if j.get("status") != "superseded"]
        rows.append(dict(id=r["id"], source=r.get("source", ""), text=r.get("text", ""), hadi=hadi, jobs=live_js, cnt=cnt,
                         duplicate_of=r.get("duplicate_of"), duplicate_problem=dup_problem,
                         debt=(not live_js and r.get("status") != "done"
                               and not dup_closed),
                         all_done=(not dup_problem and (dup_closed or r.get("status") == "done"
                                   or (bool(live_js) and cnt["done"] == len(live_js))))))
    return rows


def register_totals(reg):
    rows = request_rows(reg)
    jobs = reg.get("jobs", [])
    t = {k: sum(j.get("status") == k for j in jobs) for k in JOB_ST}
    by_job = {j.get("id"): j for j in jobs if isinstance(j, dict)}
    t["waiting-on-hadi"] = sum(
        _focus.waiting_on_hadi(j, by_job, time.time()) for j in jobs
        if isinstance(j, dict)
        and j.get("status") not in ("done", "superseded"))
    nh = sum(r["hadi"] for r in rows)
    # superseded jobs are not named here: the line already fills its width
    # and truncating it would hide the running/scheduled/done counts
    line = (f"{len(rows)} requests (Hadi {nh}, detected {len(rows) - nh}) → {len(jobs)} jobs: "
            f"{t['running']} running · {t['scheduled']} scheduled · {t['done']} done"
            + (f" · {t['waiting-on-hadi']} Hadi" if t["waiting-on-hadi"] else ""))
    return rows, t, line


def debt_state(ledger, req_rows, reg_known=True):
    """THE one debt computation every panel reads (SYS-DASH-PANELS-AGREE).

    Before this, the headline pill + Work-debt panel counted asks-ledger
    DEBT rows only, while the Requests panel counted register requests
    with no job only: one picture showed "Work debt: none" beside
    "H193 NO JOB — DEBT" (dash-20261226-000805). Debt is the UNION of
    both sources (worker_ops lesson, Dec 25 17:50): a ledger DEBT row
    whose evidence leads with a request id that is also register debt
    is the same ask and counts once; a ledger DEBT row for a linked
    request still counts (the clerk's word is never silently
    overridden); a register request with no job counts even when the
    ledger row reads done/waiting. Panels print work_label /
    requests_label / pill_label from this dict and recompute nothing.
    """
    req_ids = [r["id"] for r in req_rows if r["debt"]]
    ledger_rows = []
    for r in ledger:
        if r["status"] != "DEBT":
            continue
        # Any request id named in the evidence, not only a leading one
        # (15 live rows name their id mid-evidence): a DEBT row naming a
        # register-debt request is that same ask, counted there.
        named = {m.upper() for m in re.findall(r"\b[HD]\d+(?:-\d+)?\b",
                                                r.get("evidence") or "", re.I)}
        if named & {i.upper() for i in req_ids}:
            continue   # same ask as a register-debt request: counted there
        ledger_rows.append(r["n"])
    unknown = 0 if reg_known else 1   # no register: debt cannot read none
    total = len(req_ids) + len(ledger_rows) + unknown
    if req_ids and ledger_rows:
        # Name both subsets beside the union total: naming only the
        # register subset read as the whole debt (archive item,
        # REV-SYS-DASH-PANELS-AGREE).
        requests_label = (f"work debt: {total} = {len(req_ids)} request(s) "
                          f"with no job + {len(ledger_rows)} in asks ledger")
    elif req_ids:
        requests_label = f"{len(req_ids)} request(s) with no job"
    elif not reg_known:
        requests_label = "job register missing"
    elif total:
        requests_label = f"work debt: {total} in asks ledger"
    else:
        requests_label = "every request has a job"
    return dict(total=total, request_n=len(req_ids), request_ids=req_ids,
                ledger_n=len(ledger_rows), ledger_rows=ledger_rows,
                work_label=f"Work debt: {total}" if total else "Work debt: none",
                requests_label=requests_label,
                pill_label=f"Debt {total}" if total else "Debt none")


def ledger_status_word(key, word):
    """Word for a ledger status in the Work-debt bar/legend.

    Those counts are ledger asks only, printed under the union
    "Work debt: <total>" header: a bare "DEBT 0" there read as a
    second, disagreeing debt total (01:27 picture; archive item
    REV-SYS-DASH-PANELS-AGREE). DEBT is qualified as the ledger
    subset; the other statuses name no total and stay bare.
    """
    return "ledger DEBT" if key == "DEBT" else word


def _parse_time(v):
    """Epoch seconds from a register time: number, or ISO text as jobs.json
    records it (e.g. 2026-12-24T13:51-05:00; the 13:59 live run faulted on
    ISO text start times). None when unparseable."""
    if isinstance(v, (int, float)):
        return v
    try:
        from datetime import datetime
        return datetime.fromisoformat(str(v)).timestamp()
    except (ValueError, TypeError):
        return None


def _job_started(job, workers):
    """When a running job started: its own started_at if recorded, else its
    worker's (matched by the worker id in the job's worker field, else by the
    job id leading the worker's name). Earliest match: a handed-over job's
    elapsed time runs from its first worker, not its latest."""
    if job.get("started_at"):
        t = _parse_time(job["started_at"])
        if t is not None:
            return t
    wid = str(job.get("worker", ""))
    cands = [w for w in workers if w.get("started_at") and w.get("id") and w["id"] in wid]
    if not cands:
        cands = [w for w in workers if w.get("started_at")
                 and str(w.get("name", "")).split(" ")[0] == job["id"]]
    return min((w["started_at"] for w in cands), default=None)


SLOT_QUEUE = os.environ.get("DASH_SLOT_QUEUE") or os.path.join(
    os.path.dirname(os.path.dirname(GOAL)), "projects", "section-zero-blender",
    "render-slot", "queue.json")


def slot_queued_job_ids(path=None):
    """Register job ids already sitting in the render-slot queue (pending or
    running step): queued work is never 'ready to launch' — the 16:01
    dashboard ordered B4/B5 launched while the U6 bake step already carried
    them. Ids come from a step's jobs/job_ids/covers field if present, else
    its step id (U6-b7b8b12 -> B7/B8/B12, U4-c1b -> C1b, A00-cam -> A00),
    plus the one step whose id names no jobs: U6-bake is rebake_u6_17.py,
    which applies B4/B5 and bakes B1/B2/B3. A failed/skipped step queues
    nothing: its jobs are ready again until re-queued."""
    try:
        steps = json.load(open(path or SLOT_QUEUE)).get("steps", [])
    except Exception:
        return set()
    out = set()
    for s in steps:
        if s.get("status") not in ("pending", "running", "queued"):
            continue
        for f in ("jobs", "job_ids", "covers"):
            v = s.get(f)
            if v:
                out.update(str(x) for x in (v if isinstance(v, list) else [v]))
        for tok in re.split(r"[-_]", str(s.get("id", ""))):
            if re.fullmatch(r"U\d+|r\d+", tok):               # unit prefix, -r2 retry
                continue
            if re.fullmatch(r"[A-Za-z]\d+[a-z]", tok):        # c1b, b11r
                out.add(tok[0].upper() + tok[1:])
            elif re.fullmatch(r"(?:[A-Za-z]\d+)+", tok):      # b7b8b12, A00
                out.update(a.upper() + n for a, n in re.findall(r"([A-Za-z])(\d+)", tok))
            elif tok == "bake" and s.get("unit") == "u6":
                out.update(("B1", "B2", "B3", "B4", "B5"))
    return out


def jobs_diag(reg, workers, now=None):
    """Orders from the register: request debt; ready scheduled job while under 3 workers;
    running job past its estimate (flag) or past 2x it (order), whatever its plan
    block says — J07 sat at 2x behind a queued block while Status read OK (13:44)."""
    now = time.time() if now is None else now
    if reg is None:
        return [dict(sev=3, problem="No job register (jobs.json) — requests are not mapped to jobs.",
                     change="DO NOW: Ravi write hidden_files/ops/jobs.json mapping every request to jobs. "
                            "Done when the Requests panel lists every request.")]
    out = []
    # Review gate (REV-WIP-STAGES-LIVE-2): at >=3 awaiting review the debt
    # order defines and schedules; it never orders a new build launched.
    _n_rev = _focus.awaiting_review_count(reg)
    _gate = _focus.review_gate_binds(_n_rev)
    rows = request_rows(reg)
    for r in rows:
        if r["duplicate_problem"]:
            out.append(dict(sev=3, problem=f"Work debt: request {r['id']} ({_short(r['text'], 40)}) "
                                           f"has a broken duplicate marker: {r['duplicate_problem']}.",
                            change=(f"DO NOW: Ravi fix {r['id']} duplicate_of in jobs.json to name the existing "
                                    "request it duplicates, or remove the marker and define its jobs. "
                                    "Done when the request reads closed-duplicate or shows a job.")))
        elif r["debt"]:
            out.append(dict(sev=3, problem=f"Work debt: request {r['id']} ({_short(r['text'], 40)}) has no job running, scheduled or done.",
                            change=(f"DO NOW: Ravi define atomic jobs for {r['id']} in jobs.json and schedule them; "
                                    "reviews launch before any new build while the review column is full. "
                                    "Done when the request shows a scheduled job." if _gate else
                                    f"DO NOW: Ravi define atomic jobs for {r['id']} in jobs.json and launch or schedule them. "
                                    "Done when the request shows a running or scheduled job.")))
    byid = {j["id"]: j for j in reg.get("jobs", [])}
    nw = sum(w.get("status") == "running" for w in workers)
    queued = slot_queued_job_ids()
    # Ready = focus.is_ready_job (dependencies done, in focus, machine
    # trigger met when one is carried; SYS-DAILIES-TRIGGER): held Unit 5/6
    # jobs with deps done were ordered launched at 00:31 while ready Unit 1
    # jobs went unordered. Focus-unit work refills first, unit-neutral
    # kit/ops work after, held units never -- unless their trigger fired.
    try:
        import renderstat as _rs
        _render = _rs.progress()
    except Exception:
        _render = None
    ready = _focus.ready_first(
        [j for j in _focus.ready_jobs(reg, _render) if j["id"] not in queued],
        _focus.focus_units(reg), reg, _render)
    # Workers/WIP (Hadi's yes, Dec 25 01:55): minimum 3 only when >=3
    # independent in-focus jobs exist; WIP cap 6 running in-focus jobs;
    # constraint-feeding jobs first (focus.launch_plan).
    _allowed_j = _focus.focus_units(reg)
    _run_focus = sum(1 for j in reg.get("jobs", []) if j.get("status") == "running"
                     and _focus.rank(j, _allowed_j) is not None)
    _launch, _min_applies = _focus.launch_plan(ready, nw, _run_focus,
                                               _focus.feeds_constraint(reg.get("jobs", [])),
                                               n_awaiting_review=_n_rev, reg=reg)
    if _launch:
        _why = "minimum 3" if _min_applies else "free capacity under the WIP cap"
        for j in _launch:
            out.append(dict(sev=3, problem=f"Job {j['id']} is ready (dependencies done) but not launched; {nw} worker(s) running, {_why}.",
                            change=f"DO NOW: Ravi launch a {j.get('type', 'ops')} worker for {j['id']} ({_short(j.get('task', ''), 44)}). "
                                   "Done when its worker is running and jobs.json says running."))
    # Ravi's own slot job (Ravi 01:52, H129): worker "ravi-slot" is live while its
    # blender process is alive and frames in the render folder keep growing.
    slot_live = 0
    try:
        import constraint_panel as _cp
        slot_live = sum(1 for j in reg.get("jobs", []) if j.get("status") == "running"
                        and j.get("worker") == "ravi-slot" and _cp.slot_job_live(now))
    except Exception as e:
        print(f"dashboard: ravi-slot check failed: {e}", file=sys.stderr)
    nrun = sum(j.get("status") == "running" for j in reg.get("jobs", [])) - slot_live
    if nrun > nw + 1:   # one coordinator may carry two jobs; more means the register is stale
        out.append(dict(sev=2, problem=f"Register says {nrun} jobs running but only {nw} workers run.",
                        change="DO NOW: Ravi set each job's status in jobs.json from its worker's real state. "
                               "Done when running jobs match running workers."))
    # Dead-worker / reasonless-held state named by job in the same run
    # (SYS-DEAD-WORKER-HELD-STATE, Dec 26 2026): the count mismatch above
    # named neither DAILY-U3-C5 nor U3-GEN-C6. One predicate each in
    # focus.py, shared with drift_check and jobsdb.validate.
    for j, w in _focus.dead_worker_jobs(reg, workers):
        out.append(dict(sev=3, problem=f"Job {j['id']} reads running but its worker {w['id']} is {w['status']}.",
                        change=f"DO NOW: Ravi set {j['id']}'s status in jobs.json from its worker's real state "
                               "(code-done, held with the live blocker named, or relaunched on a live worker). "
                               "Done when no running job names a finished worker."))
    for j in reg.get("jobs", []):
        for prob in _focus.hold_reason_problems(j):
            out.append(dict(sev=3, problem=f"Job {j['id']}: {prob}.",
                            change=f"DO NOW: Ravi write {j['id']}'s hold reason naming the live blocker through jobsdb. "
                                   "Done when it names one."))
    # Overrun, from the register alone: plan-block status never gates this.
    # Past estimate = flag; past 2x = order. The order is Hadi's root-cause
    # rule (Dec 24 13:46): measure why and fix that cause — never a plain
    # restart or a bigger estimate.
    for j in reg.get("jobs", []):
        if j.get("status") != "running":
            continue
        est = j.get("est_min")   # one field; jobsdb migrates/rejects estimate_min (OPS-RULES-0155)
        if not est:
            out.append(dict(sev=3, problem=f"Job {j['id']} running with no estimate; the 2x rule cannot fire.",
                            change=f"DO NOW: Ravi copy {j['id']}'s estimate from its brief into jobs.json. "
                                   "Done when every running job has est_min set."))
            continue
        started = _job_started(j, workers)
        if not started:
            continue   # no start recorded anywhere: elapsed unmeasurable, nothing to fire on
        # Slot-bound job: the estimate runs from slot acquisition, so queue
        # time before it never counts as overrun (J10 queued 39 min behind
        # J07/J01; its 20 min runs from 14:14 — dashboard order 14:14).
        slot = _parse_time(j["slot_acquired"]) if j.get("slot_acquired") else None
        clock = max(started, slot) if slot else started
        mins = (now - clock) / 60
        queue = f" (excl. {j['queue_min']:.0f} min slot queue)" if slot and j.get("queue_min") else ""
        if _overrun_recorded(j):
            continue   # cause+fix already written: that order is done, never re-raise it
        if mins > 2 * est:
            out.append(dict(sev=3, problem=f"Job {j['id']} running {mins:.0f} min{queue}, estimate {est} — past 2x.",
                            change=f"DO NOW: Ravi measure why {j['id']} overran and fix that cause. "
                                   "Done when cause and fix are written in jobs.json."))
        elif mins > est:
            out.append(dict(sev=2, problem=f"Job {j['id']} running {mins:.0f} min{queue}, estimate {est}.",
                            change=f"DO NOW: Ravi get a checkpoint from {j['id']}: done, remains, and why. "
                                   "Done when the checkpoint is written in jobs.json."))
    return out


def _short(t, n):
    return t if len(t) <= n else t[:n - 1].rstrip() + "…"


def diagnose(plan, workers, hist, now, ledger=()):
    """Return list of dicts {sev, problem, change}. sev 3 = act now."""
    out = []
    # Review gate (REV-WIP-STAGES-LIVE-2): ledger-DEBT and minimum-3 launch
    # orders obey the same gate; at >=3 awaiting review they schedule /
    # order reviews, never a new build.
    _reg_b = load_jobs()
    _n_rev_d = _focus.awaiting_review_count(_reg_b)
    _gate_d = _focus.review_gate_binds(_n_rev_d)
    # 0 work debt: an ask with nothing running or scheduled
    for r in ledger:
        if r["status"] == "DEBT":
            _ask = r["ask"] if len(r["ask"]) <= 38 else r["ask"][:36] + "..."
            out.append(dict(sev=3, problem=f"Work debt: ask #{r['n']} has no worker.",
                            change=(f"DO NOW: Ravi register and schedule a job for {_ask}; reviews launch "
                                    "before any new build while the review column is full. "
                                    "Done when that job is scheduled." if _gate_d else
                                    "DO NOW: Ravi launch a worker for " + _ask + ". Done when that worker is running.")))
    blocks = {b["id"]: b for b in plan["blocks"]}
    last = hist[-1] if hist else {}
    renders = blender_render_count(last)
    cpu = last.get("cpu_live_pct")
    win = last.get("cpu_window_pct")
    memp = last.get("mem_pct")
    press = last.get("cpu_pressure")
    running = [b for b in plan["blocks"] if b["status"] == "running"]

    # 1 overlapping renders of the same unit -> merge. Only a single-unit label
    # (e.g. U5) is a renderable unit; a range like U4-6 names the programme, not a
    # frame range, so two blocks carrying it never merge (GG3+GG7 false order).
    rb = [b for b in running if "build" in types_of(b)
          and any(re.fullmatch(r"U\d+", u) for u in b.get("units", []))]
    for i in range(len(rb)):
        for j in range(i + 1, len(rb)):
            both = sorted({u for u in rb[i].get("units", []) if re.fullmatch(r"U\d+", u)}
                          & {u for u in rb[j].get("units", []) if re.fullmatch(r"U\d+", u)})
            if both:
                out.append(dict(sev=3, problem=f"{rb[i]['id']} and {rb[j]['id']} both render {', '.join(both)}.",
                                change="DO NOW: Ravi merge their changes into one render pass. Done when one render covers both."))
    # 2 too many renders on 1.5 cores
    if renders >= 2:
        extra = f" CPU wait {press:.0f}%." if press is not None else ""
        out.append(dict(sev=3, problem=f"{renders} renders share 1.5 cores.{extra}",
                        change="DO NOW: Ravi run one render at a time and queue the rest. Done when one render runs."))
    # 3 memory
    if memp is not None and memp >= 90:
        out.append(dict(sev=3 if memp >= 100 else 2, problem=f"Memory {last.get('mem_used_gb')} GB, {memp:.0f}% of 6 GB.",
                        change="DO NOW: Ravi start no new render until memory drops. Done when memory is under 90%."))
    # 4 idle capacity / waiting state. Idle CPU is a problem only in a real
    # stall: ready work and no worker running. Zero workers with everything
    # open waiting on Hadi is correct idle, named as waiting, never as waste.
    load_pct = win if win is not None else cpu
    # "queued" is ready too: GG7 sat queued with deps done at the 12:29 run
    # while Status read "No waste found" (only "waiting" counted, and the
    # idle rule needed zero workers). Ready blocks hidden behind the
    # "+N open blocks not shown" cap surface here because diagnose() reads
    # the full plan, not the compact view.
    slot_queued = slot_queued_job_ids()
    # Same focus rule for plan blocks: FA5 (U6 lane, deps done) read ready
    # under Unit-1-only focus. Focus comes from jobs.json, never hard-coded.
    _allowed = _focus.focus_units(_reg_b)
    ready = _focus.ready_first(
        [b for b in plan["blocks"] if b["status"] in ("waiting", "queued")
         and b["id"] not in slot_queued
         and all(blocks.get(d, {}).get("status") in CLOSED for d in b.get("depends_on", []))],
        _allowed)
    workers_running = [w for w in workers if w.get("status") == "running"]
    _run_blocks = sum(1 for b in plan["blocks"] if b["status"] == "running" and _focus.in_focus(b, _allowed))
    # Same per-stage review gate as jobs_diag (REV-WIP-STAGES-LIVE defect 2):
    # at >=3 awaiting review this path orders reviews only, never a build block.
    _n_rev_b = _n_rev_d
    # Constraint-chain blocks first (SYS-DAILY-FEEDS-CONSTRAINT), so the
    # launch orders, the "also ready" remainder and the idle-CPU start
    # order below all name chain inputs before other ready work.
    _ready_b = _focus.constraint_first(
        _focus.gated_ready(ready, _n_rev_b, _reg_b),
        (_reg_b or {}).get("jobs", []))
    _launch_b, _ = _focus.launch_plan(_ready_b, len(workers_running), _run_blocks,
                                      n_awaiting_review=_n_rev_b, reg=_reg_b)
    if _launch_b:
        # Minimum three workers when >=3 independent in-focus jobs exist, capped
        # at WIP 6 (Hadi Dec 23 04:54, refined with his yes Dec 25 01:55).
        for b in _launch_b:
            out.append(dict(sev=3, problem=f"{b['id']} is ready (dependencies done) but not launched; "
                                           f"{len(workers_running)} worker(s) running, minimum 3.",
                            change=f"DO NOW: Ravi launch {b['id']} ({b['title']}). Done when its worker is running."))
        if len(_ready_b) > len(_launch_b) and len(_launch_b) >= 3:
            rest = ", ".join(b["id"] for b in _ready_b[len(_launch_b):])
            out.append(dict(sev=3, problem=f"Also ready and unlaunched: {rest}.",
                            change=f"DO NOW: Ravi launch {rest}. Done when their workers are running."))
    elif _ready_b and not workers_running and load_pct is not None and load_pct < 60:
        # _ready_b, not ready: the review gate binds this order too.
        out.append(dict(sev=2, problem=f"CPU only {load_pct:.0f}% used.",
                        change=f"DO NOW: Ravi start ready block {_ready_b[0]['id']} ({_ready_b[0]['title']}). Done when its worker is running."))
    elif not workers_running and not running:
        if _waits_on_hadi(plan, ledger, ready):
            out.append(dict(sev=0, problem=f"WAITING ON HADI: {_hadi_label(ledger, plan)}.",
                            change="No action required until Hadi answers."))
        elif not any(r["status"] == "DEBT" for r in ledger):
            open_blocks = [b for b in plan["blocks"] if _open(b)]
            open_asks = [r for r in ledger if r["status"] not in ("done", "scheduled")]
            if open_blocks or open_asks:
                blocker = (f"{open_blocks[0]['id']} ({open_blocks[0]['title']})" if open_blocks
                           else f"ask #{open_asks[0]['n']}")
                # Review gate (REV-WIP-STAGES-LIVE-4 enumeration by done-when):
                # at >=3 awaiting review the done-when must not be satisfiable
                # by launching new non-review work.
                out.append(dict(sev=1, problem=f"Nothing is running. Blocker: {blocker}.",
                                change=("DO NOW: Ravi record its owner; reviews launch before any new build "
                                        "while the review column is full. Done when the owner is named "
                                        "or a review worker is running." if _gate_d else
                                        "DO NOW: Ravi clear the blocker or record its owner. Done when a worker is running or the owner is named.")))
    # 4b under-filled active work (Dec 24 20:44: FRAME-audit finished fast,
    # workers fell 3 -> 1, CPU 7%, the draft atomic jobs sat unregistered
    # behind PLAN-go waiting on Hadi, and Status still read "No waste
    # found" because no block/job was ready). While work is active (1-2
    # workers, not the zero-worker waiting-on-Hadi idle) and CPU is idle,
    # waiting plan/register work is an order to register the draft jobs and
    # refill to three with decision-free parallel work — never "no waste".
    # Ready blocks/jobs already carry launch orders above/in jobs_diag;
    # they suppress this only when launching them fills the three.
    nw = len(workers_running)
    if 1 <= nw < 3 and load_pct is not None and load_pct < 60:
        reg_wait = load_jobs() or {}
        reg_jobs = reg_wait.get("jobs", [])
        byid = {j["id"]: j for j in reg_jobs}
        try:
            import renderstat as _rs
            _render_w = _rs.progress()
        except Exception:
            _render_w = None
        ready_jobs = _focus.ready_first(
            [j for j in _focus.ready_jobs(reg_wait, _render_w)
             if j["id"] not in slot_queued],
            _allowed, reg_wait, _render_w)
        # Held/out-of-focus work waiting is correct under H121, not a refill
        # fault: only in-focus waiting work counts here.
        waiting = [b["id"] for b in plan["blocks"] if _open(b) and b["status"] != "running"
                   and _focus.in_focus(b, _allowed)] + \
                  [j["id"] for j in reg_jobs
                   if j.get("status") in ("scheduled", "waiting_hadi", "waiting-on-hadi",
                                          "waiting", "queued")
                   and _focus.in_focus(j, _allowed)]
        # Minimum three applies only with >=3 independent in-focus jobs (Hadi's yes, Dec 25 01:55).
        if waiting and len(ready) + len(ready_jobs) < 3 - nw and nw + len(waiting) >= _focus.MIN_WORKERS:
            names = ", ".join(waiting[:3]) + (f" +{len(waiting) - 3} more" if len(waiting) > 3 else "")
            shown_cpu = cpu if cpu is not None else load_pct
            out.append(dict(sev=3, problem=f"Only {nw} worker(s) running, CPU {shown_cpu:.0f}%, "
                                           f"while plan work waits ({names}). Minimum 3.",
                            change=("DO NOW: Ravi register any unregistered draft jobs in jobs.json and schedule them; "
                                    "reviews launch before any new build while the review column is full. "
                                    "Done when the draft jobs are scheduled." if _gate_d else
                                    "DO NOW: Ravi register any unregistered draft jobs in jobs.json and launch "
                                    "decision-free parallel work to restore 3 workers. Done when 3 workers run, "
                                    "or jobs.json records that no decision-free work exists.")))
    # 5a running with no estimate: the 2x stop rule has no deadline to fire
    # on (00:29 run: M89/M90 est_minutes null, real estimate only in notes).
    no_est = [b["id"] for b in running if not b.get("est_minutes")]
    if no_est:
        out.append(dict(sev=3, problem=f"{', '.join(no_est)} running with no estimate; the 2x stop rule cannot fire.",
                        change="DO NOW: Ravi copy the estimate from the brief into plan.json. Done when every running block has est_minutes set."))
    # 5 over estimate
    for b in running:
        est = (b.get("est_minutes") or 0) * 60
        # Slot-bound block: clock starts at slot acquisition, queue excluded.
        clock = _parse_time(b["slot_acquired"]) if b.get("slot_acquired") else None
        clock = max(b["started_at"], clock) if clock and b.get("started_at") else (clock or b.get("started_at"))
        if est and clock and now - clock > 1.5 * est and not _overrun_recorded(b):
            mins = (now - clock) / 60
            out.append(dict(sev=2, problem=f"{b['id']} running {mins:.0f} min, plan was {b['est_minutes']}.",
                            change=f"DO NOW: Ravi measure why {b['id']} overran and fix that cause. "
                                   "Done when cause and fix are written in plan.json."))
    # 6 quiet worker
    for w in workers:
        q = w.get("last_activity_age_s")
        if w.get("status") == "running" and q is not None and q > 1200:
            out.append(dict(sev=2, problem=f"Worker {w['name']} quiet {q // 60} min.", change="DO NOW: Ravi check its log now. Done when its state is reported."))
    # 7 type balance
    def upstream(bid, seen=None):
        seen = seen or set()
        for d in blocks.get(bid, {}).get("depends_on", []):
            if d not in seen:
                seen.add(d)
                upstream(d, seen)
        return seen
    for b in plan["blocks"]:
        if "publish" in types_of(b) and _open(b):
            ups = upstream(b["id"])
            if any("build" in types_of(blocks[u]) for u in ups if u in blocks) and \
               not any("review" in types_of(blocks[u]) for u in ups if u in blocks):
                out.append(dict(sev=3, problem=f"Publish {b['id']} has no review before it.",
                                change="DO NOW: Ravi add a review block before publish. Done when the review block exists."))
        if b.get("question") and _open(b):
            ups = upstream(b["id"])
            if not any("research" in types_of(blocks[u]) for u in ups if u in blocks) and \
               "research" not in types_of(b) and not any("research" in types_of(w) and w.get("status") == "running" for w in workers):
                # Review gate (REV-WIP-STAGES-LIVE-3): a research job finishes
                # into the same review column as a build, so at >=3 awaiting
                # review this registers/schedules instead of launching.
                out.append(dict(sev=2, problem=f"{b['id']} answers a question with no research.",
                                change=("DO NOW: Ravi register and schedule a research job for it; reviews launch "
                                        "before any new build while the review column is full. "
                                        "Done when that research job is scheduled." if _gate_d else
                                        "DO NOW: Ravi give it a research worker. Done when that worker is running.")))
    build_running = [b for b in running if "build" in types_of(b)]
    rev_workers = [w for w in workers if w.get("status") == "running" and "review" in types_of(w)]
    reg = load_jobs()
    if reg and reg.get("jobs"):
        # Reviews already planned count: a scheduled review behind a running
        # build (J04 behind J01, J11 behind J10, J09 behind J08) means that
        # build is covered — never order a second reviewer for it. Order a
        # reviewer only for a FINISHED build that feeds running/scheduled
        # work with no review running or scheduled downstream of it.
        jobs = {j["id"]: j for j in reg["jobs"]}
        downstream = {}
        for j in reg["jobs"]:
            for d in _job_deps(j):
                downstream.setdefault(d, []).append(j["id"])

        def downstream_all(jid, seen=None):
            seen = seen or set()
            for nxt in downstream.get(jid, []):
                if nxt not in seen:
                    seen.add(nxt)
                    downstream_all(nxt, seen)
            return seen

        def review_covers(rev, jid):
            """A review covers a build when it depends on it downstream, names
            it in reviews/review_of/covers, or names it as a whole token in
            its task/note/proof (REV-J1 task: "Review kit/film_frame.py
            (FA-J1)", registered with depends [])."""
            for f in ("reviews", "review_of", "covers"):
                v = rev.get(f)
                if v and jid in (v if isinstance(v, (list, tuple)) else [v]):
                    return True
            text = " ".join(str(rev.get(f) or "") for f in ("task", "note", "proof"))
            return re.search(r"(?<![A-Za-z0-9_-])" + re.escape(jid) + r"(?![A-Za-z0-9_-])", text) is not None

        uncovered = []
        for j in reg["jobs"]:
            if j.get("type") != "build" or j.get("status") != "done":
                continue
            if not _focus.in_focus(j, _allowed):
                continue   # held unit's build (FA-J12, U6): its review waits for that unit's turn
            down = downstream_all(j["id"])
            if not any(jobs[d].get("status") in ("running", "scheduled") for d in down):
                continue  # nothing downstream waiting; the publish check guards the rest
            if any(jobs[d].get("type") == "review"
                   and jobs[d].get("status") in ("running", "scheduled", "done") for d in down):
                continue
            named = [j.get(f) for f in ("reviewed_by", "review", "review_job")]
            if any(n in jobs and jobs[n].get("type") == "review"
                   and jobs[n].get("status") in ("running", "scheduled", "done") for n in named):
                continue
            if any(r.get("type") == "review"
                   and r.get("status") in ("running", "scheduled", "done")
                   and review_covers(r, j["id"]) for r in reg["jobs"]):
                continue
            uncovered.append(j["id"])
        if uncovered and not rev_workers:
            names = ", ".join(uncovered)
            out.append(dict(sev=1, problem=f"Finished build(s) {names} have no review running, scheduled or done.",
                            change=f"DO NOW: Ravi launch a review worker for {names}. Done when that review is running."))
    elif len(build_running) >= 2 and not rev_workers:
        # No register to check planned reviews against: fall back to counting
        # running build blocks against running review workers.
        out.append(dict(sev=1, problem=f"{len(build_running)} builds running, no reviewer.",
                        change="DO NOW: Ravi launch a review worker for the running builds. Done when that review is running."))
    if not out:
        out.append(dict(sev=0, problem="No waste found.", change="No action required."))
    out.sort(key=lambda d: -d["sev"])
    return out


# ---------------------------------------------------------------- drawing helpers
_FONTS = {}


def _text_width_in(s, fontsize, bold=False):
    """Rendered width of s in inches at fontsize, measured with the panel font."""
    try:
        from matplotlib.ft2font import FT2Font
        if bold not in _FONTS:
            name = "NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf"
            for d in ("/usr/share/fonts/truetype/noto/", "/usr/share/fonts/truetype/dejavu/"):
                p = os.path.join(d, name if "noto" in d else name.replace("NotoSans", "DejaVuSans"))
                if os.path.exists(p):
                    _FONTS[bold] = FT2Font(p)
                    break
        f = _FONTS[bold]
        f.set_size(fontsize, 72)
        f.set_text(s)
        # "→" is missing from Noto Sans and falls back to DejaVu when drawn;
        # allow for its real width so an order line still fits.
        return f.get_width_height()[0] / 64 / 72 + 0.28 * s.count("→")
    except Exception:
        return len(s) * fontsize * 0.0064 * (1.06 if bold else 1.0)


def _fit_in(s, max_in, fontsize=18, bold=False):
    """s cut to a measured inch width, ending in an ellipsis when cut."""
    s = str(s)
    if _text_width_in(s, fontsize, bold) <= max_in:
        return s
    while len(s) > 1 and _text_width_in(s.rstrip() + "…", fontsize, bold) > max_in:
        s = s[:-1]
    return s.rstrip(" ,.;:") + "…"


def _fix_overflow(fig, pad_px=4):
    """Scan every drawn string; one crossing its panel (its axes for axes/data
    text, the picture for figure text and left-margin row labels) is cut with
    an ellipsis until it fits. Returns the strings it had to cut."""
    from matplotlib.transforms import Bbox
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    fixed = []
    owners = [(t, None) for t in fig.texts]
    for ax in fig.axes:
        owners += [(t, ax) for t in ax.texts]
    for t, ax in owners:
        txt = t.get_text()
        if not txt.strip() or "\n" in txt or not t.get_visible():
            continue
        # panel = the text's axes (2 px tolerance for text set on its edge),
        # never wider than the picture minus pad_px
        x0, x1 = pad_px, W - pad_px
        if ax is not None and t.get_transform() in (ax.transAxes, ax.transData):
            ab = ax.get_window_extent(r)
            x0, x1 = max(ab.x0 - 2, x0), min(ab.x1 + 2, x1)
        fits = lambda bb: bb.x0 >= x0 - 0.5 and bb.x1 <= x1 + 0.5
        if fits(t.get_window_extent(r)):
            continue
        cut = txt
        while len(cut) > 2 and not fits(t.get_window_extent(r)):
            cut = cut.rstrip("…")[:-1].rstrip(" ,.;:")
            t.set_text(cut + "…")
        if fits(t.get_window_extent(r)):
            fixed.append((txt, t.get_text()))
        else:   # anchored outside its panel: cutting cannot help, so leave it whole and say so
            t.set_text(txt)
            fixed.append((txt, "NOT FIXABLE BY CUTTING (anchored outside its panel)"))
    return fixed


def _wrap_in(text, max_in, fontsize=18, bold=False):
    """Greedy word wrap to a measured inch width; a word wider than the panel
    is split by characters so no line can run off the right edge."""
    lines, cur = [], ""
    for word in str(text).split():
        while _text_width_in(word, fontsize, bold) > max_in:
            room = max_in - (_text_width_in(cur + " ", fontsize, bold) if cur else 0)
            n = max(1, int(len(word) * room / max(_text_width_in(word, fontsize, bold), 0.01)))
            while n > 1 and _text_width_in(word[:n], fontsize, bold) > room:
                n -= 1
            lines.append((cur + " " + word[:n]).strip())
            cur, word = "", word[n:]
        trial = (cur + " " + word).strip()
        if cur and _text_width_in(trial, fontsize, bold) > max_in:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur or not lines:
        lines.append(cur)
    return lines


def type_badge(ax, x, y, types, size=11, trans=None, fs=13):
    trans = trans or ax.transData
    dx = 0
    for t in types:
        col, mk, word = TYPES.get(t, TYPES["ops"])
        ax.plot([x + dx], [y], marker=mk, color=col, markersize=size, transform=trans, clip_on=False,
                markeredgecolor=INK, markeredgewidth=0.8)
        ax.text(x + dx + 0.012, y, word, transform=trans, va="center", ha="left", fontsize=fs, color=col,
                fontweight="bold", clip_on=False)
        dx += 0.012 + 0.0105 * len(word) + 0.015
    return dx


def panel_title(ax, text, sub=None, x=0.0, lift=0.0, vs=1.0):
    fig = ax.figure
    pos = ax.get_position()
    fig.text(0.05 if x == 0 else x, pos.y1 + (0.62 + lift) * vs / fig.get_figheight(), text, fontsize=24, fontweight="bold", color=INK, va="bottom")
    if sub:
        fig.text(0.05 if x == 0 else x, pos.y1 + (0.18 + lift) * vs / fig.get_figheight(), sub, fontsize=15, color=MUTED, va="bottom")


def shrink(ax, top_in, left=None, bottom_in=0.0):
    fig = ax.figure
    p = ax.get_position()
    H = fig.get_figheight()
    l = p.x0 if left is None else left
    ax.set_position([l, p.y0 + bottom_in / H, p.x1 - l, p.height - (top_in + bottom_in) / H])


def stamp_status_changes(plan, now):
    """Set started_at/finished_at when a block's status changes and the run didn't record it.
    Evidence times (set by the run from logs/output mtimes/worker reports) win; run time is the fallback, marked approx."""
    changed = False
    for b in plan["blocks"]:
        st = b.get("status")
        if st in ("running", "done", "blocked") and not b.get("started_at"):
            b["started_at"] = int(now); b["started_src"] = "dashboard run time (status first seen)"; b["started_approx"] = True
            changed = True
        if st == "done" and not b.get("finished_at"):
            b["finished_at"] = int(now); b["finished_src"] = "dashboard run time (status first seen done)"; b["finished_approx"] = True
            changed = True
        if st in ("running", "waiting") and b.get("finished_at"):
            b["finished_at"] = None; changed = True
    return changed


def newest_lesson():
    """Rule part of the last line in lessons.md (one short sentence for the phone view)."""
    path = os.path.join(OPS, "lessons.md")
    if not os.path.exists(path):
        return None
    lines = [l.strip() for l in open(path) if l.strip().startswith("- ")]
    if not lines:
        return None
    last = lines[-1]
    m = re.search(r"Rule:\s*(.*?)(?:\s*Proposed wording.*)?$", last)
    txt = (m.group(1) if m else last[2:]).strip()
    stamp = re.match(r"-\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", last)
    return (stamp.group(1)[11:] + "  " if stamp else "") + txt


PHONE_W, PHONE_H = 1080, 2400   # Hadi, Dec 23 22:14: one phone screen, hard limit


def compact_view(plan, workers, hist, ledger, now, window_s=7200, max_blocks=8, max_workers=5, max_asks=4):
    """What matters now: open blocks + blocks done in the last window; running workers + ones
    finished in the window; last window of resource history; open asks capped. Full detail stays in the data."""
    recent = lambda t: t is not None and t >= now - window_s
    blocks = plan["blocks"]
    # Open blocks first, running before waiting, capped: after the M51 split 11 blocks are open
    # and showing all of them broke the phone cap (2659 px). Hidden ones get a count line.
    open_b = [b for b in blocks if b["status"] == "running"] + [b for b in blocks if _open(b) and b["status"] != "running"]
    done_recent = sorted([b for b in blocks if b["status"] == "done" and recent(b.get("finished_at"))],
                         key=lambda b: b.get("finished_at") or 0)
    room = max(max_blocks - len(open_b), 0)
    # Hadi 13:22-13:23 Dec 24: the Task flow is never shed; every open block is drawn
    shown = open_b + (done_recent[-room:] if room else [])
    hidden_open = len(open_b) - sum(1 for b in shown if _open(b))
    keep = {b["id"] for b in shown}
    view_blocks = [b for b in blocks if b["id"] in keep]
    earlier = sum(1 for b in blocks if b["status"] == "done" and b["id"] not in keep)
    run_w = [w for w in workers if w.get("status") == "running"]
    fin_w = sorted([w for w in workers if w.get("status") != "running" and recent(w.get("finished_at"))],
                   key=lambda w: w.get("finished_at") or 0)
    wroom = max(max_workers - len(run_w), 0)
    # phone: running workers also appear in Requests -> jobs and Skills, so the lane panel is capped
    # at max_workers lanes (running first); the rest is a count in the panel subtitle
    # Hadi 13:22-13:23 Dec 24: every running worker keeps its lane (as on Dec 23)
    view_w = run_w + (fin_w[-wroom:] if wroom else [])
    hidden_w = 0
    view_h = [h for h in hist if h.get("t", 0) >= now - window_s] or hist[-2:]
    return dict(plan=dict(plan, blocks=view_blocks), workers=view_w, hist=view_h, earlier_done=earlier,
                max_asks=max_asks, max_blocks=max_blocks, window_h=window_s / 3600, hidden_open=hidden_open,
                hidden_workers=hidden_w)


def _decomp_diag(decomp):
    """critpath DO NOW orders as Status-box entries, each named by its own rule.

    Path idle, slot held, gate wait and unsent delivery are sev 3 (Now): the
    Status box shows only the first four entries, and a decomposition order
    must never sit below the fold or behind "No waste found." (23:44 run:
    critpath crashed, the exception was swallowed, Status read No waste
    while the render slot sat idle.)"""
    lines = decomp.get("lines", [])

    def line(prefix, fallback=1):
        for l in lines:
            if l.startswith(prefix):
                return l
        return lines[fallback] if len(lines) > fallback else "critical path"

    out = []
    for o in decomp.get("orders", []):
        if "send " in o and "to Hadi" in o:
            sev, prob = 3, line("5 ")
        elif "ordering, not input" in o:
            sev, prob = 3, line("3 ")
        elif "next in the slot" in o or "diagnosis outside the slot" in o:
            sev, prob = 3, line("2 Worst", 2) if any(l.startswith("2 Worst") for l in lines) else line("2 ")
        elif "give the slot to the critical path" in o:
            sev, prob = 3, line("6 ")
        elif "split " in o and "named blocks" in o:
            sev, prob = 2, line("1b")
        elif "attempt" in o:
            sev, prob = 2, line("4 ")
        else:   # start a ready critical-path block: the path is idle
            sev, prob = 3, line("1 ")
        out.append(dict(sev=sev, problem="Decomposition: " + prob, change=o))
    return out


def all_workers_for_diag(workers):
    return workers


# Standards drift: ONE result for the whole picture (DASH-PROBLEM-STALE,
# Dec 25 03:29). That dashboard's Problem panel showed the 03:09 auditor
# result (slot idle, WIP 9) while the strip showed the fresh one (busy,
# WIP 7): render() read the auditor file for the diagnosis, _render()
# re-read it for the strip, and the auditor wrote in between. The 25 min
# freshness window also accepted a result a full auditor interval old, and
# render() wrote it back, refreshing its mtime so stale content looked
# fresh next run (and risking clobbering the auditor's newer write).
# Fix: load once per dashboard and pass the same object to both panels;
# the auditor is the file's only writer; its result is used only while
# younger than half its 20 min interval, older than that the dashboard
# recomputes read-only (drift_check.run annotates repeats from state
# without advancing it), so no panel is more than 10 min behind the live
# constraint strip beside it. Age is the result's own `t`, never file
# mtime (DASH-PROBLEM-STALE-2: drift.json is git-tracked; checkout/copy
# refreshes mtime on old content); wrong-shape JSON recomputes too.
DRIFT_AUDITOR_INTERVAL_S = 20 * 60
DRIFT_FRESH_S = DRIFT_AUDITOR_INTERVAL_S // 2


def drift_shape_ok(res):
    """True only for a drift result both panels can draw: dict, numeric
    t/rules/rules_clean (bool excluded), findings a list of dicts each with
    string rule/severity/evidence/order (what drift_diag and strip_lines read)."""
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if not isinstance(res, dict) or not all(num(res.get(k)) for k in ("t", "rules", "rules_clean")):
        return False
    fs = res.get("findings")
    return isinstance(fs, list) and all(
        isinstance(f, dict) and all(isinstance(f.get(k), str) for k in ("rule", "severity", "evidence", "order"))
        and ("repeat" not in f or num(f["repeat"])) for f in fs)


def load_drift(now=None, path=None, recompute=None):
    """The one drift result this dashboard draws, and where it came from
    ("auditor" or "recomputed"). Never writes the auditor's file."""
    now = time.time() if now is None else now
    path = path or os.path.join(OPS, "drift.json")
    try:
        # Fresh = the result's OWN generated-at `t` is in [0, DRIFT_FRESH_S)
        # (DASH-PROBLEM-STALE-2): drift.json is git-tracked, so a checkout,
        # copy or touch refreshes mtime on old content; mtime is never the
        # age. Future `t` rejected. Wrong-shape JSON = unreadable output.
        with open(path) as f:
            res = json.load(f)
        if drift_shape_ok(res) and 0 <= now - float(res["t"]) < DRIFT_FRESH_S:
            return res, "auditor"
    except (OSError, ValueError, TypeError):
        pass   # missing, unreadable, wrong shape or stale: recompute below
    if recompute is None:
        import drift_check
        recompute = lambda: drift_check.run(drift_check.context(now))
    return recompute(), "recomputed"


def drift_diag(res):
    """Problem-panel entries for a drift result: every finding is an order."""
    return [dict(sev=3 if f["severity"] == "debt" else 2,
                 problem=f"Drift {f['rule']}: {f['evidence']}", change=f["order"])
            for f in res["findings"]]


def render(plan, workers, hist, ledger, now, out, width=1080, diag=None, footnote=None, ledger_known=True,
           compact=False):
    """Draw one dashboard for the state at time `now` into `out`. Returns the diagnosis.
    compact=True (the 15-min job): one phone screen, at most 1080x2400 px, asserted."""
    diag = diag if diag is not None else diagnose(plan, workers, hist, now, ledger)
    decomp = None
    try:   # decomposition metrics (critpath.py): orders join the diagnosis, panel shows the numbers
        if OPS not in sys.path:
            sys.path.insert(0, OPS)
        import critpath
        decomp = critpath.metrics(now=now)
        # Decomposition first, then the rest; the stable sort keeps that order
        # inside each severity, so a path order is never pushed out of the
        # four entries the Status box shows. Any real order replaces the
        # sev-0 "No waste found." / waiting entry.
        fresh = [d for d in _decomp_diag(decomp) if all(x["change"] != d["change"] for x in diag)]
        if fresh:
            diag = fresh + [d for d in diag if d["sev"] > 0]
        diag.sort(key=lambda d: -d["sev"])
    except Exception as e:
        # A failed decomposition check is itself the problem: never let it
        # fall through to "No waste found." while the path may be idle.
        print(f"dashboard: decomposition panel unavailable: {e}", file=sys.stderr)
        diag = [dict(sev=3, problem=f"Decomposition check failed: {e}",
                     change="DO NOW: Ravi fix critpath.py and rerun the dashboard. "
                            "Done when the Status box shows the decomposition orders.")] \
            + [d for d in diag if d["sev"] > 0]
        diag.sort(key=lambda d: -d["sev"])
    reg = load_jobs()
    jd = [d for d in jobs_diag(reg, all_workers_for_diag(workers), now) if all(x["change"] != d["change"] for x in diag)]
    if jd:
        diag = jd + [d for d in diag if d["sev"] > 0]
        diag.sort(key=lambda d: -d["sev"])
    try:   # Skills panel orders (Hadi, Dec 24 13:04)
        import skills_panel
        sd = [d for d in skills_panel.diag(skills_panel.metrics(reg, all_workers_for_diag(workers), now))
              if all(x["change"] != d["change"] for x in diag)]
        if sd:
            diag = sd + [d for d in diag if d["sev"] > 0]
            diag.sort(key=lambda d: -d["sev"])
    except Exception as e:
        print(f"dashboard: skills check failed: {e}", file=sys.stderr)
        diag = [dict(sev=3, problem=f"Skills check failed: {e}",
                     change="DO NOW: Ravi fix skills_panel.py and rerun the dashboard. Done when the Skills panel draws.")] + diag
    try:   # Method quality orders (Hadi, Dec 24 23:24, H116)
        import method_panel
        md = [d for d in method_panel.diag(method_panel.metrics(reg)) if all(x["change"] != d["change"] for x in diag)]
        if md:
            diag = md + [d for d in diag if d["sev"] > 0]
            diag.sort(key=lambda d: -d["sev"])
    except Exception as e:
        print(f"dashboard: method check failed: {e}", file=sys.stderr)
        diag = [dict(sev=3, problem=f"Method quality check failed: {e}",
                     change="DO NOW: Ravi fix method_panel.py and rerun the dashboard. Done when the Method line draws.")] + diag
    try:   # Constraint first (Hadi, Dec 25 01:47, H129): idle constraint / WIP over cap / stale dailies
        import constraint_panel
        _hist = [json.loads(l) for l in open(os.path.join(OPS, "history.jsonl"))] if os.path.exists(os.path.join(OPS, "history.jsonl")) else []
        _cm = constraint_panel.metrics(reg, _hist, now)
        _working = any(w.get("status") == "running" for w in all_workers_for_diag(workers))
        cd = [d for d in constraint_panel.diag(_cm, working=_working) if all(x["change"] != d["change"] for x in diag)]
        if cd:
            diag = cd + [d for d in diag if d["sev"] > 0]
            diag.sort(key=lambda d: -d["sev"])
    except Exception as e:
        print(f"dashboard: constraint check failed: {e}", file=sys.stderr)
        diag = [dict(sev=3, problem=f"Constraint check failed: {e}",
                     change="DO NOW: Ravi fix constraint_panel.py and rerun the dashboard. Done when the Constraint strip draws.")] + diag
    drift_res, drift_err = None, None
    try:   # Standards drift (Hadi, Dec 25 01:56, H130): every finding is a binding order.
        # Loaded ONCE here; the same object feeds the Problem panel below and
        # the Drift strip in _render (DASH-PROBLEM-STALE).
        drift_res, _drift_src = load_drift(now)
        dd = [d for d in drift_diag(drift_res) if all(x["change"] != d["change"] for x in diag)]
        if dd:
            diag = diag + dd
            diag.sort(key=lambda d: -d["sev"])
    except Exception as e:
        drift_err = str(e)
        print(f"dashboard: drift check failed: {e}", file=sys.stderr)
        diag = [dict(sev=3, problem=f"Drift check failed: {e}",
                     change="DO NOW: Ravi fix drift_check.py, rerun test_drift.py and the dashboard. Done when the Drift strip draws.")] + diag
    if compact:
        # Dec 23 ladder for the working parts (Hadi 13:23 Dec 24: never reshape them);
        # inside each rung the new additions (Requests->jobs, Skills, Decomposition) shrink first.
        # lvl 4 (J41, Dec 24 13:59 order): the merged additions box itself gets
        # tighter (smaller gap, line spacing, honest height). lvl 5, only after
        # the whole ladder: trim empty padding/gaps/figure margins in compact
        # mode. No section, font, row or content changes at either level; the
        # additions alone total ~1.3 in, less than the ~1.9 in overflow, so
        # padding is the only remaining space that is not a working part.
        # lvl 6-8 (Dec 24 15:29 order: 887 px narrow): shrink every panel's
        # padding, row pitch and font by one vertical factor (see vs in
        # _render) instead of drawing the whole screen narrower. Same
        # vertical density the narrow draw had, full 1080 px width kept,
        # no section/row/content shed; every running block/worker stays.
        ladder = [(c, lvl) for c in ((8, 5, 4), (7, 4, 3), (6, 4, 3), (5, 3, 2), (4, 3, 2), (3, 2, 1), (2, 2, 1), (2, 1, 1), (1, 1, 1))
                  for lvl in (0, 1, 2, 3, 4)] + [((2, 2, 1), 5), ((1, 1, 1), 5),
                                                  ((2, 2, 1), 6), ((1, 1, 1), 6),
                                                  ((2, 2, 1), 7), ((1, 1, 1), 7), ((1, 1, 1), 8)]
        for caps, lvl in ladder:
            v = compact_view(plan, workers, hist, ledger, now, max_blocks=caps[0], max_workers=caps[1], max_asks=caps[2])
            v["max_diag"] = 4
            v["lesson_lines"] = 3
            v["new_level"] = lvl
            v["max_dec"] = (9, 4, 2, 0, 0, 0, 0, 0, 0)[lvl]
            v["cap_req"] = (6, 3, 0, 0, 0, 0, 0, 0, 0)[lvl]
            v["max_skill"] = 4
            h = _render(v["plan"], v["workers"], v["hist"], ledger, now, None, width, diag, footnote, ledger_known,
                        full_plan=plan, all_workers=workers, view=v, measure_only=True, decomp=decomp,
                        drift_res=drift_res, drift_err=drift_err)
            if h * 100 * width / 1080 <= PHONE_H:
                break
        else:
            # last resort: every panel at its minimum and still too tall -> draw a little
            # narrower so the whole screen fits 2400 px (never cut the picture)
            width = int(1080 * PHONE_H / (h * 100)) - 1
            print(f"dashboard: minimum layout {h * 100:.0f} px tall; drawn at width {width}", file=sys.stderr)
        _render(v["plan"], v["workers"], v["hist"], ledger, now, out, width, diag, footnote, ledger_known,
                full_plan=plan, all_workers=workers, view=v, decomp=decomp,
                drift_res=drift_res, drift_err=drift_err)
        from PIL import Image
        with Image.open(out) as im:
            size = im.size
        if size[0] > PHONE_W or size[1] > PHONE_H:
            diag.insert(0, dict(sev=3, fault=True, problem=f"Dashboard image {size[0]}x{size[1]} is over the {PHONE_W}x{PHONE_H} phone cap.",
                                change="DO NOW: Ravi fix dashboard.py layout. Done when latest.png is at most 1080x2400."))
        elif size[0] < PHONE_W:
            diag.append(dict(sev=1, problem=f"Dashboard drawn narrow ({size[0]} px) to fit 2400 px.",
                             change="DO NOW: Ravi slim a panel in dashboard.py. Done when latest.png is 1080 px wide."))
        return diag
    _render(plan, workers, hist, ledger, now, out, width, diag, footnote, ledger_known, decomp=decomp,
            drift_res=drift_res, drift_err=drift_err)
    return diag


def _render(plan, workers, hist, ledger, now, out, width, diag, footnote, ledger_known,
            full_plan=None, all_workers=None, view=None, measure_only=False, decomp=None,
            drift_res=None, drift_err=None):
    sched = schedule(plan, now)
    blocks = plan["blocks"]
    full_blocks = (full_plan or plan)["blocks"]
    lesson = newest_lesson() if view else None
    order = []
    for ph in plan.get("phases", {}):
        order += [b for b in blocks if b["phase"] == ph]
    order += [b for b in blocks if b not in order]
    active_w = [w for w in (all_workers or workers) if w.get("status") == "running"]
    last = hist[-1] if hist else {}

    n = max(len(order), 1)
    order_l = [k for k, *_ in LEDGER]
    open_rows = sorted([r for r in ledger if r["status"] != "done"], key=lambda r: (order_l.index(r["status"]), r["n"]))
    hidden_rows = 0
    if view and len(open_rows) > view["max_asks"]:
        hidden_rows = len(open_rows) - view["max_asks"]
        open_rows = open_rows[:view["max_asks"]]
    lvl = (view or {}).get("new_level", 0)
    tight = bool(view) and lvl >= 5   # J41 lvl 5: empty padding/gaps only, never content
    vs = {6: 0.77, 7: 0.67, 8: 0.58}.get(lvl, 1.0)   # lvl 6-8: vertical shrink, full width
    # Work-debt panel: rows start 2.15 in from the panel top, 0.5 in apart.
    # Size the panel for the last row's centre plus 0.35 in of bottom padding,
    # allowing for the 0.955 gridspec scale and the 0.3 in top shrink below,
    # so the last (scheduled) row sits inside the box at any row count.
    debt_content = 2.15 + 0.5 * max(len(open_rows) - 1 + (1 if hidden_rows else 0), 0) + (0.22 if tight else 0.35)
    if view and not open_rows and hidden_rows:
        debt_content = 1.28 + (0.22 if tight else 0.35)   # header + bar; legend line folds into the bar labels, asks listed with jobs below
    h_debt = (debt_content + (0.18 if tight else 0.3)) / 0.955
    # Problem panel: wrap problem/order text to the panel width (text runs
    # x 0.115 -> 0.975 of a 9.936 in axes) and grow the panel to fit every
    # wrapped line, so order text never runs off the right edge.
    diag_wrap = [(_wrap_in(d["problem"], 8.45, 18), _wrap_in("→ " + d["change"], 8.45, 18, bold=True))
                 for d in diag[:(view or {}).get('max_diag', 4)]]   # 4: path idle + slot held + gate wait + unsent delivery all fit
    # Lesson lines draw bold on line 1, so wrap at bold width (regular-width
    # wrap let line 1 run past the panel's right edge); cap at 3 lines.
    lesson_wrap = _wrap_in("Newest lesson: " + lesson, 9.3, 16, bold=True) if lesson else []
    _ll = (view or {}).get("lesson_lines", 3)
    if len(lesson_wrap) > _ll:
        lesson_wrap = lesson_wrap[:_ll]
        lesson_wrap[-1] = lesson_wrap[-1].rstrip(" .") + "…"
    # 4 entries at full spacing broke the 2400 px cap (2429); tighten only then
    diag_lh, diag_gap = ((0.24, 0.08) if tight else (0.25, 0.10)) if len(diag_wrap) > 3 else (0.27, 0.16)
    lesson_lh = 0.24 if tight else 0.26
    diag_content = 0.70 + sum(diag_lh * (len(p) + len(c)) + diag_gap for p, c in diag_wrap) - diag_gap + (0.10 if tight else 0.18) \
        + (0.2 + lesson_lh * len(lesson_wrap) if lesson_wrap else 0)
    h_diag = max(2.4 if view else 3.0, (diag_content + (0.22 if tight else 0.35)) / 0.955)
    # Decomposition panel: 8 plain lines (delivery, 1-6, worst) at 0.26 in + title.
    dec_lines = []
    if decomp:
        # phone: drop the "2 Worst" line when the window is quiet; full text stays in diagnosis.json
        dec_lines = [l for l in decomp["lines"] if not (view and l.startswith("2 Worst") and decomp["held_min"] == 0)][:(view or {}).get("max_dec", 9)]
    dec_wrap = [w for l in dec_lines for w in _wrap_in(l, 9.3, 15)]
    h_dec = (0.58 + 0.24 * len(dec_wrap) + 0.26) / 0.955 if dec_wrap else 0.01
    h_head, h_flow, h_work, h_res = 2.5, 0.62 * n + 1.5, 0.85 * max(len(workers), 1) + 0.6, 5.4
    if view:   # phone screen: tighter flow/worker rows, short resource strip (room for the panel)
        # Workers minimum: with 1 worker the old height left a ~0.34 in axes
        # and the lane labels spilled into Resources (00:31 image). The panel
        # always holds title + subtitle + one full lane + time ticks.
        h_head, h_flow, h_work, h_res = 2.5, 0.5 * n + 2.15, max(0.68 * max(len(workers), 1) + 1.25, 2.2), 2.7   # Dec 23 form
    if tight:   # J41 lvl 5: title/padding space only; row pitches (0.5/0.68) unchanged
        h_head, h_flow, h_work, h_res = 2.44, 0.5 * n + 1.94, max(0.68 * max(len(workers), 1) + 1.07, 2.02), 2.53
    reg = load_jobs()
    if reg is not None:
        req_rows, req_t, req_line = register_totals(reg)
    else:
        req_rows, req_t, req_line = [], {}, "No job register yet (jobs.json missing)."
    reg_by_job = {j.get("id"): j for j in (reg or {}).get("jobs", [])
                  if isinstance(j, dict)}
    # One debt computation for headline pill, Work-debt panel and
    # Requests panel (SYS-DASH-PANELS-AGREE): computed once here from
    # the same ledger + register rows the panels draw; no panel
    # recounts its own source.
    debt = debt_state(ledger if ledger_known else [], req_rows, reg_known=reg is not None)
    open_req = sorted([r for r in req_rows if not r["all_done"]], key=lambda r: (not r["debt"], not r["hadi"]))
    done_req = len(req_rows) - len(open_req)
    req_hidden = 0
    req_min = bool(view) and lvl >= 2   # compact addition: title + totals line + debt rows only
    req_tight = bool(view) and lvl >= 4   # J41 lvl 4: additions box gap/spacing/padding shrink
    req_lh = 0.30 if req_tight else 0.33
    req_row0 = 0.60 if req_tight else 0.67
    if view:
        cap_req = view.get("cap_req", 6)
        if req_min:
            cap_req = sum(r["debt"] for r in open_req)
        if len(open_req) > cap_req:
            req_hidden = len(open_req) - cap_req
            open_req = open_req[:cap_req]
    req_extra = 1 if ((done_req or req_hidden) and not req_min) else 0
    req_base = 0.98 if req_min else 1.30
    h_req = (req_base + 0.33 * (len(open_req) + req_extra) + 0.12 + 0.3) / 0.955
    import skills_panel
    skl = skills_panel.metrics(reg, all_workers or workers, now)
    skl_rows = view.get("max_skill", 4) if view else len(skl["skills"])
    h_skl = skills_panel.height_in(skl, skl_rows, compact=bool(view), level=lvl if view else 0)
    skl_merged = bool(view) and lvl >= 3   # last step for the additions: Skills folds into the Requests box as lines
    skl_probs = skills_panel.compact_lines(skl)[0] if skl_merged else []
    if skl_merged:
        if req_tight:   # honest height: last line centre + bottom pad + top gap
            h_req = (req_row0 + req_lh * (len(open_req) + req_extra + len(skl_probs)) + 0.16 + 0.14) / 0.955
        else:
            h_req = (0.67 + 0.33 * (len(open_req) + 1 + len(skl_probs)) - 0.33 + 0.25 + 0.3) / 0.955
        h_skl = 0.01
    import method_panel   # Method quality line (Hadi, Dec 24 23:24, H116): one line in the Requests box
    mth = method_panel.metrics(reg)
    h_req += (req_lh if skl_merged else 0.33) / 0.955
    h_head, h_debt, h_req, h_skl, h_diag, h_dec, h_flow, h_work, h_res = [h * vs for h in
        (h_head, h_debt, h_req, h_skl, h_diag, h_dec, h_flow, h_work, h_res)]
    try:   # Constraint strip (H129): compact addition at the top of the headline panel
        import constraint_panel
        _hist_all = [json.loads(l) for l in open(os.path.join(OPS, "history.jsonl"))] if os.path.exists(os.path.join(OPS, "history.jsonl")) else []
        con_lines = constraint_panel.lines(constraint_panel.metrics(reg, _hist_all, now))
    except Exception as e:
        con_lines = [f"Constraint strip unavailable: {e}"]
    try:   # Drift strip (H130): addition under the Constraint strip, max 3 lines.
        # Same drift object the Problem panel used (loaded once in render);
        # never a second read of the auditor's file (DASH-PROBLEM-STALE).
        import drift_check
        if drift_res is None and drift_err is None:
            drift_res, _drift_src = load_drift(now)   # direct _render caller: same one load
        drift_lines = (drift_check.strip_lines(drift_res, max_lines=2) if drift_res is not None
                       else [f"Drift strip unavailable: {drift_err}"])
    except Exception as e:
        drift_lines = [f"Drift strip unavailable: {e}"]
    drift_at = len(con_lines)
    con_lines = con_lines + drift_lines
    # Wrap (never truncate) strip lines to the 1080 px picture: axes span
    # x 0.54-10.48 in, so 9.7 in of text fits with margin (order 5, 02:29).
    con_strip = []
    for _i, _l in enumerate(con_lines):
        _big = _i in (0, drift_at)
        _idle = (_i == 0 and "IDLE" in _l) or (_i == drift_at and not _l.startswith("Standards drift: 0 "))
        for _w in _wrap_in(_l, 9.7, 19 if _big else 17, bold=_big):
            con_strip.append((_w, _big, _idle))
    con_off = 0.36 * len(con_strip) + 0.12
    h_head += con_off * vs
    total_h = h_head + h_debt + h_req + h_skl + h_diag + h_dec + h_flow + h_work + h_res + (0.55 if tight else 1.0) * vs
    if os.environ.get("DASH_DEBUG"): print("H", dict(skl=round(h_skl,2), head=h_head, debt=round(h_debt,2), req=round(h_req,2), diag=round(h_diag,2), dec=round(h_dec,2), flow=h_flow, work=h_work, res=h_res), file=sys.stderr)
    if measure_only:
        return total_h
    scale = width / 1080
    fig = plt.figure(figsize=(10.8, total_h), dpi=100 * scale, facecolor=BG)
    ratios = [h_head, h_debt, h_req, h_skl, h_diag, h_dec, h_flow, h_work, h_res]
    gs = fig.add_gridspec(9, 1, height_ratios=ratios, hspace=0.0, left=0.05, right=0.97,
                          top=0.992 if tight else 0.985, bottom=0.012 if tight else 0.03)

    # ---- (a) headline: big line, coloured status pills, type-coloured progress strip, legend
    ax = fig.add_subplot(gs[0]); ax.axis("off")
    H_in = ax.get_position().height * fig.get_figheight()
    iy = lambda inch: 1 - (inch + con_off) * vs / H_in
    for _i, (_l, _big, _idle) in enumerate(con_strip):   # constraint first: red when the slot is idle
        ax.text(0, iy(-con_off + 0.16 + 0.36 * _i), _l,
                fontsize=19 if _big else 17, fontweight="bold" if _big else "normal",
                color="#C62828" if _idle else INK, transform=ax.transAxes, va="center")
    done = sum(b["status"] == "done" for b in full_blocks)
    cpu = last.get("cpu_live_pct")
    ax.text(0, iy(0.3), f"{len(active_w)} workers · {done} of {len(full_blocks)} blocks done",
            fontsize=34, fontweight="bold", color=INK, transform=ax.transAxes, va="center")
    memp = last.get("mem_pct"); rend = blender_render_count(last)
    debt_n = debt["total"]
    items = [(ts(now).strftime("%a %b %-d, %-I:%M %p"), "#E8E2D0", INK)]
    items.append((f"CPU {cpu:.0f}%" if cpu is not None else "CPU ?", CPU_C, "white"))
    if memp is not None:
        items.append((f"Memory {memp:.0f}%" + (" · over" if memp >= 100 else ""), OVER_C if memp >= 100 else MEM_C,
                      "white" if memp >= 100 else INK))
    items.append((f"{rend} render" + ("s" if rend != 1 else "") + (" · too many" if rend > 1 else ""),
                  OVER_C if rend > 1 else "#5F5F5F", "white"))
    if ledger_known or debt_n:
        items.append((debt["pill_label"], "#C62828" if debt_n else "#009E73", "white"))
    pills(ax, 0.0, iy(0.85), items, fs=16)
    # progress strip: one cell per block in plan order, colour = type, pattern = status
    strip = order
    if full_plan:
        strip = []
        for ph in full_plan.get("phases", {}):
            strip += [b for b in full_blocks if b["phase"] == ph]
        strip += [b for b in full_blocks if b not in strip]
    k = max(len(strip), 1); x0 = 0.0; w = 1.0 / k; yb = iy(1.55); hb = 0.42 * vs / H_in
    for b in strip:
        t = types_of(b)[0]; col = TYPES[t][0]
        st = b["status"]
        if st == "done":
            ax.add_patch(Rectangle((x0, yb - hb / 2), w * 0.92, hb, transform=ax.transAxes, facecolor=col, edgecolor=INK if k < 80 else "none", lw=0.8))
        elif st == "running":
            ax.add_patch(Rectangle((x0, yb - hb / 2), w * 0.92, hb, transform=ax.transAxes, facecolor=TINT[t], edgecolor="none"))
            ax.add_patch(Rectangle((x0, yb - hb / 2), w * 0.92, hb, transform=ax.transAxes, facecolor="none", edgecolor=col, hatch="///", lw=0))
            ax.add_patch(Rectangle((x0, yb - hb / 2), w * 0.92, hb, transform=ax.transAxes, facecolor="none", edgecolor=INK, lw=0.8))
        elif st == "superseded":
            ax.add_patch(Rectangle((x0, yb - hb / 2), w * 0.92, hb, transform=ax.transAxes, facecolor="#B8B2A4", edgecolor=INK if k < 80 else "none", lw=0.8))
        elif st == "blocked":
            ax.add_patch(Rectangle((x0, yb - hb / 2), w * 0.92, hb, transform=ax.transAxes, facecolor="none", edgecolor=BLOCKED, hatch="xx", lw=3))
        else:
            ax.add_patch(Rectangle((x0, yb - hb / 2), w * 0.92, hb, transform=ax.transAxes, facecolor=PANEL, edgecolor=col, lw=2, ls=(0, (3, 2))))
        x0 += w
    cap = "Every block, in order. Colour = job type. Solid = done, striped = running, outline = waiting, grey = superseded."
    if view:
        cap = f"All {len(full_blocks)} blocks today. Below: open work + the last {view['window_h']:.0f} hours only."
    ax.text(0, iy(1.95), cap, fontsize=15 if view else 13, color=MUTED, transform=ax.transAxes, va="center")
    type_legend(ax, 0.0, iy(2.3))

    # ---- (w) work debt
    ax = fig.add_subplot(gs[1]); ax.axis("off"); shrink(ax, (0.18 if tight else 0.3) * vs)
    H_in = ax.get_position().height * fig.get_figheight()
    iy = lambda inch: 1 - inch * vs / H_in
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.02", transform=ax.transAxes,
                                facecolor=("#FDE7E7" if debt_n else "#E6F4EF") if (ledger_known or debt_n) else "#F1F1F1",
                                edgecolor=("#C62828" if debt_n else "#009E73") if (ledger_known or debt_n) else "#5F5F5F", lw=2.5))
    ax.text(0.025, iy(0.42), debt["work_label"] if (ledger_known or debt_n) else "Work debt: not tracked yet", fontsize=26,
            fontweight="bold", color=("#C62828" if debt_n else "#00664A") if (ledger_known or debt_n) else INK, transform=ax.transAxes, va="center")
    if not ledger_known:
        ax.text(0.025, iy(1.1), "The asks ledger started at 12:49 AM.", fontsize=19, color=INK, transform=ax.transAxes, va="center")
        ledger, open_rows = [], []
    # One count per status, from the ledger itself: header, bar and legend all
    # read ledger_counts. (Header used len(ledger)-len(open_rows), but open_rows
    # is capped for the phone view, so it overcounted done: 73-2 shown vs 55.)
    ledger_counts = {key: sum(r["status"] == key for r in ledger) for key, *_ in LEDGER}
    if ledger_known:
        ax.text(0.40, iy(0.42), f"{len(ledger)} asks from Hadi · {ledger_counts['done']} done"
                ,
                fontsize=18, color=MUTED, transform=ax.transAxes, va="center")
    tot = max(len(ledger), 1); x0 = 0.025; bw = 0.95
    yb = iy(1.05); bh = 0.42 * vs / H_in
    for key, col, mk, word in LEDGER:
        c = ledger_counts[key]
        if not c:
            continue
        w = bw * c / tot
        ax.add_patch(Rectangle((x0, yb - bh / 2), w, bh, transform=ax.transAxes, facecolor=col, edgecolor="white", lw=2))
        if w > 0.06:
            ax.text(x0 + w / 2, yb, f"{c} {ledger_status_word(key, word)}" if w > 0.2 else str(c), fontsize=17, fontweight="bold",
                    color=INK if key in ("running",) else "white", ha="center", va="center", transform=ax.transAxes)
        x0 += w
    x = 0.025
    for key, col, mk, word in (LEDGER if ledger_known and open_rows else []):
        c = ledger_counts[key]
        ax.plot([x + 0.008], [iy(1.6)], marker=mk, color=col, markersize=13, transform=ax.transAxes,
                markeredgecolor=INK if mk != "X" else col, markeredgewidth=0.8, clip_on=False)
        lbl = f"{ledger_status_word(key, word)} {c}"
        ax.text(x + 0.024, iy(1.6), lbl, fontsize=17, color=INK, fontweight="bold", transform=ax.transAxes, va="center")
        x += 0.024 + 0.0115 * len(lbl) + 0.03
    if not open_rows and not hidden_rows and ledger_known:
        ax.text(0.025, iy(2.15), "Every ask is done.", fontsize=19, color=INK, transform=ax.transAxes, va="center")
    for i, r in enumerate(open_rows):
        key, col, mk, word = LEDGER_KEY[r["status"].lower()]
        y = iy(2.15 + 0.5 * i)
        ax.plot([0.035], [y], marker=mk, color=col, markersize=14, transform=ax.transAxes,
                markeredgecolor=INK if mk != "X" else col, markeredgewidth=0.8, clip_on=False)
        ax.text(0.055, y, word, fontsize=18, fontweight="bold", color=INK if key != "DEBT" else col,
                transform=ax.transAxes, va="center")
        # status column is sized for the longest word ("waiting on Hadi" ends ~0.24);
        # ask starts clear of it and is cut to fit before the owner on the right
        # widths measured with the real font: owner gets at most 28% of the
        # panel, the ask gets what is left between its column and the owner
        W_in = ax.get_position().width * fig.get_figwidth()
        owner = _fit_in(owner_of(r["evidence"]), 0.28 * W_in, 17)
        ask = _fit_in(r["ask"], (0.975 - 0.275) * W_in - _text_width_in(owner, 17) - 0.25, 18, key == "DEBT")
        ax.text(0.275, y, ask, fontsize=18, color=INK, fontweight="bold" if key == "DEBT" else "normal",
                transform=ax.transAxes, va="center")
        ax.text(0.975, y, owner, fontsize=17, color=MUTED, transform=ax.transAxes, va="center", ha="right")
    if hidden_rows:
      if open_rows:
        ax.text(0.055, iy(2.15 + 0.5 * len(open_rows)), f"+ {hidden_rows} more open asks — full list in the asks ledger",
                fontsize=17, color=MUTED, transform=ax.transAxes, va="center")

    # ---- (r) requests -> atomic jobs (Hadi, Dec 24 12:42)
    ax = fig.add_subplot(gs[2]); ax.axis("off"); shrink(ax, (0.14 if req_tight else 0.3) * vs)
    H_in = ax.get_position().height * fig.get_figheight()
    W_in = ax.get_position().width * fig.get_figwidth()
    iy = lambda inch: 1 - inch * vs / H_in
    req_debt = debt["total"]   # same one computation as the Work-debt panel
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.02", transform=ax.transAxes,
                                facecolor="#FDE7E7" if req_debt else PANEL, edgecolor="#C62828" if req_debt else MUTED,
                                lw=2.5 if req_debt else 1.5))
    if skl_merged:   # two-line addition: requests line + skills line (no title row)
        ax.text(0.025, iy(0.30 if req_tight else 0.34), _fit_in(req_line,
                                         0.95 * W_in, 16, True), fontsize=16, fontweight="bold",
                color="#C62828" if req_debt else INK, transform=ax.transAxes, va="center")
    else:
        ax.text(0.025, iy(0.36), "Requests → jobs", fontsize=22, fontweight="bold", color=INK, transform=ax.transAxes, va="center")
        ax.text(0.975, iy(0.36), debt["requests_label"],
                fontsize=17, fontweight="bold", color="#C62828" if req_debt else "#00664A", transform=ax.transAxes,
                va="center", ha="right")
        ax.text(0.025, iy(0.78), _fit_in(req_line, 0.95 * W_in, 16, True), fontsize=16, fontweight="bold", color=INK,
                transform=ax.transAxes, va="center")
    if not req_min:
        ax.text(0.025, iy(1.12), "Squares = jobs, colour = worker type: filled ▶ running · outline scheduled · pale ✓ done · purple waiting on Hadi",
                fontsize=13, color=MUTED, transform=ax.transAxes, va="center")
    row0 = req_row0 if skl_merged else (1.20 if req_min else 1.52)
    for i, r in enumerate(open_req):
        y = iy(row0 + (req_lh if skl_merged else 0.33) * i)
        if r["hadi"]:
            m = re.search(r"(Dec \d+|\d{1,2}:\d{2})", r["source"])
            src = "Hadi " + (m.group(1) if m else "")
        else:
            src = "detected"
        src = _fit_in(src.strip(), 1.55, 15, True)
        ax.text(0.025, y, src, fontsize=15, fontweight="bold", color="white",
                transform=ax.transAxes, va="center",
                bbox=dict(boxstyle="round,pad=0.25", fc="#C62828" if r["debt"] else ("#7B3FA0" if r["hadi"] else "#5F5F5F"), ec="none"))
        # job squares on the right, ordered running, scheduled, waiting, done
        js = sorted(r["jobs"], key=lambda j: 2 if (
            j.get("status") not in ("done", "superseded")
            and _focus.waiting_on_hadi(j, reg_by_job, time.time()))
            else JOB_ST.get(j.get("status"), ("", 9))[1])
        sq = 0.026; x = 0.975 - sq * len(js) - 0.004 * max(len(js) - 1, 0)
        x_sq0 = x
        for j in js:
            t = types_of(j)[0]; col = TYPES[t][0]; st = j.get("status")
            if st == "running":
                ax.add_patch(Rectangle((x, y - 0.13 * vs / H_in), sq, 0.26 * vs / H_in, transform=ax.transAxes, facecolor=col, edgecolor=INK, lw=0.8))
                ax.text(x + sq / 2, y, "▶", fontsize=10, color="white", ha="center", va="center", transform=ax.transAxes)
            elif st == "done":
                ax.add_patch(Rectangle((x, y - 0.13 * vs / H_in), sq, 0.26 * vs / H_in, transform=ax.transAxes, facecolor=TINT[t], edgecolor=col, lw=0.8))
                ax.text(x + sq / 2, y, "✓", fontsize=10, color=INK, ha="center", va="center", transform=ax.transAxes)
            elif st == "waiting-on-hadi" or (
                    st not in ("done", "superseded")
                    and _focus.waiting_on_hadi(j, reg_by_job, time.time())):
                ax.add_patch(Rectangle((x, y - 0.13 * vs / H_in), sq, 0.26 * vs / H_in, transform=ax.transAxes, facecolor="#D9C6E6", edgecolor="#7B3FA0", lw=2))
            else:
                ax.add_patch(Rectangle((x, y - 0.13 * vs / H_in), sq, 0.26 * vs / H_in, transform=ax.transAxes, facecolor=PANEL, edgecolor=col, lw=2))
            x += sq + 0.004
        if r["debt"]:
            label = "NO JOB — DEBT"
            ax.text(0.975, y, label, fontsize=15, fontweight="bold", color="#C62828", transform=ax.transAxes, va="center", ha="right")
            x_sq0 = 0.975 - _text_width_in(label, 15, True) / W_in
        c = r["cnt"]
        cnt_txt = " ".join(p for p in [f"▶{c['running']}" if c["running"] else "", f"sched {c['scheduled']}" if c["scheduled"] else "",
                                         f"code {c.get('code-done', 0)}" if c.get("code-done") else "",
                                         f"✓{c['done']}" if c["done"] else "", f"Hadi {c['waiting-on-hadi']}" if c["waiting-on-hadi"] else ""] if p)
        ax.text(x_sq0 - 0.01, y, cnt_txt, fontsize=14, color=MUTED, transform=ax.transAxes, va="center", ha="right")
        text_x = 0.025 + 1.75 / W_in
        avail = (x_sq0 - 0.02) * W_in - _text_width_in(cnt_txt, 14) - 1.75 - 0.25 - 0.025 * W_in
        ax.text(text_x, y, _fit_in(r["text"], max(avail, 0.5), 16, r["debt"]), fontsize=16, color=INK,
                fontweight="bold" if r["debt"] else "normal", transform=ax.transAxes, va="center")
    if skl_merged:
        y0 = row0 + req_lh * (len(open_req) + req_extra)
        bad = len(skl["without"]) + skl["n_stale"]
        sline = (f"Skills: {skl['with_skill']} of {skl['live']} workers with skills · {len(skl['without'])} without · "
                 f"{skl['n_stale']} stale · {skl['n_aging']} aging")
        ax.text(0.025, iy(y0), _fit_in(sline, 0.95 * W_in, 16, True), fontsize=16, fontweight="bold",
                color="#C62828" if bad else "#00664A", transform=ax.transAxes, va="center")
        for k, (word, txt) in enumerate(skl_probs):
            ax.text(0.025, iy(y0 + req_lh * (k + 1)), _fit_in(f"{word}: {txt}", 0.95 * W_in, 15, True), fontsize=15,
                    fontweight="bold", color="#B26A00" if word == "AGING" else "#C62828", transform=ax.transAxes, va="center")
    # Method quality line (H116): unreviewed never counted as right
    if skl_merged:
        y_m = row0 + req_lh * (len(open_req) + req_extra) + req_lh * (1 + len(skl_probs))
    else:
        y_m = row0 + 0.33 * (len(open_req) + req_extra)
    ax.text(0.025, iy(y_m), _fit_in(mth["short"], 0.95 * W_in, 16, True), fontsize=16, fontweight="bold",
            color=method_panel.colour(mth), transform=ax.transAxes, va="center")
    if req_extra:
        bits = []
        if done_req:
            bits.append(f"{done_req} request(s) fully done")
        if req_hidden:
            bits.append(f"+{req_hidden} open not shown (full list in jobs.json)")
        ax.text(0.025, iy(1.52 + 0.33 * len(open_req)), " · ".join(bits), fontsize=15, color=MUTED, transform=ax.transAxes, va="center")

    # ---- (k) skills (Hadi, Dec 24 13:04)
    import types as _t
    if not skl_merged:
      skills_panel.draw(fig, gs[3], skl, skl_rows, now, _t.SimpleNamespace(
        INK=INK, MUTED=MUTED, PANEL=PANEL, shrink=shrink, _fit_in=_fit_in, _text_width_in=_text_width_in,
        _wrap_in=_wrap_in, FancyBboxPatch=FancyBboxPatch), compact=bool(view), level=lvl if view else 0)

    # ---- (e) problem -> change: Now red, Soon amber, Note grey; box takes the worst colour
    ax = fig.add_subplot(gs[4]); ax.axis("off"); shrink(ax, (0.22 if tight else 0.35) * vs)
    worst = max([d["sev"] for d in diag] + [0])
    _, edge, _, fill = SEV[worst]
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.03", transform=ax.transAxes,
                                facecolor=fill, edgecolor=edge, lw=3))
    H_in = ax.get_position().height * fig.get_figheight()
    iy = lambda inch: 1 - inch * vs / H_in
    ax.text(0.025, iy(0.35), "Status  →  next step" if worst == 0 else "Problem  →  change I make", fontsize=24, fontweight="bold", color=INK, transform=ax.transAxes, va="center")
    top = 0.70
    for d, (prob_lines, change_lines) in zip(diag, diag_wrap):
        word, bg, fg, _ = SEV[d["sev"]]
        row_h = diag_lh * (len(prob_lines) + len(change_lines))
        ax.add_patch(Rectangle((0.0, iy(top + row_h)), 0.008, row_h * vs / H_in, transform=ax.transAxes, facecolor=bg, edgecolor="none"))
        ax.text(0.025, iy(top + diag_lh / 2), word, fontsize=17, fontweight="bold", color=fg, transform=ax.transAxes,
                va="center", bbox=dict(boxstyle="round,pad=0.25", fc=bg, ec="none"))
        line_top = top
        for line in prob_lines:
            ax.text(0.115, iy(line_top + diag_lh / 2), line, fontsize=18, color=INK, transform=ax.transAxes, va="center")
            line_top += diag_lh
        for line in change_lines:
            ax.text(0.115, iy(line_top + diag_lh / 2), line, fontsize=18, color=INK, fontweight="bold", transform=ax.transAxes, va="center")
            line_top += diag_lh
        top += row_h + diag_gap
    if lesson_wrap:
        top += 0.05
        for line in lesson_wrap:
            ax.text(0.025, iy(top + 0.13), line, fontsize=16, color="#00664A", fontweight="bold" if line.startswith("Newest") else "normal",
                    transform=ax.transAxes, va="center")
            top += lesson_lh

    # ---- (b) task flow: colour = type, pattern + word = status
    # ---- (f) decomposition: is the split of work effective (Hadi, Dec 23 22:59)?
    ax = fig.add_subplot(gs[5]); ax.axis("off"); shrink(ax, 0.3 * vs)
    H_in = ax.get_position().height * fig.get_figheight()
    iy = lambda inch: 1 - inch * vs / H_in
    if dec_wrap:
        ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.02", transform=ax.transAxes,
                                    facecolor=PANEL, edgecolor=MUTED, lw=1.5))
        ax.text(0.025, iy(0.30), "Decomposition — is the split working?", fontsize=19, fontweight="bold",
                color=INK, transform=ax.transAxes, va="center")
        for i, l in enumerate(dec_wrap):
            ax.text(0.025, iy(0.58 + 0.24 * i), l, fontsize=15, color=INK, transform=ax.transAxes, va="center")

    # ---- (b) task flow: colour = type, pattern + word = status
    ax = fig.add_subplot(gs[6], facecolor=PANEL); shrink(ax, (1.6 if view else 2.1) * vs, 0.37, (0.45 if view else 0.6) * vs)
    panel_title(ax, "Task flow", (f"{view['earlier_done']} done earlier today — see daily review."
                                  + (f"  +{view['hidden_open']} open blocks not shown." if view.get("hidden_open") else "")
                                  if view else "Colour = job type.  Arrows = one after another.  Stacked = side by side."), lift=0.55, vs=vs)
    pos = ax.get_position()
    lax = fig.add_axes([0.05, pos.y1 + 0.12 * vs / fig.get_figheight(), 0.92, 0.4 * vs / fig.get_figheight()]); lax.axis("off")
    status_legend(lax, 0.0, 0.5)
    vals = list(sched.values()) or [(now, now + 600, False)]
    t0 = min(s for s, e, p in vals)
    if view:
        t0 = max(t0, now - view["window_h"] * 3600)
    t1 = max(max(e for s, e, p in vals), now + 600)
    ax.set_ylim(-0.7, n - 0.2)          # limits first, so block_bar can keep its word on the picture
    ax.set_xlim(d2n(t0 - 300), d2n(t1 + 900))
    ypos = {}
    for i, b in enumerate(order):
        y = n - 1 - i
        ypos[b["id"]] = y
        s, e, proj = sched[b["id"]]
        tys = types_of(b)
        block_bar(ax, y, s, e, tys, b["status"], now)
        type_markers(ax, y, tys)
        lx = -0.012 - 0.022 * (len(tys) - 1) - 0.014
        ttl = b["title"] if not view or len(b["title"]) <= 24 else b["title"][:23] + "…"
        ax.text(lx, y + 0.13, f"{b['id']}  {ttl}", transform=ax.get_yaxis_transform(), ha="right",
                va="center", fontsize=16, color=INK)
        ax.text(lx, y - 0.27, f"{'+'.join(tys)} · {b.get('worker', '')}", transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=12, color=TYPES[tys[0]][0], fontweight="bold")
    for b in order:
        for d in b.get("depends_on", []):
            if d in sched and d in ypos:
                ax.annotate("", xy=(d2n(sched[b["id"]][0]), ypos[b["id"]] + 0.31),
                            xytext=(d2n(sched[d][1]), ypos[d] - 0.31),
                            arrowprops=dict(arrowstyle="-|>", color="#6b6b6b", lw=1.3, shrinkA=0, shrinkB=0), zorder=2)
    ax.axvline(d2n(now), color="#B02A2A", lw=2.5, zorder=6)
    ax.text(d2n(now), n - 0.35, "now ", color="#B02A2A", fontsize=15, fontweight="bold", va="bottom", ha="right")
    ax.set_yticks([])
    time_axis(ax, t1 - t0)
    ax.text(1.0, -0.6 / (n + 0.5), "Waiting bars use planned minutes, not a promise.", transform=ax.transAxes,
            ha="right", va="top", fontsize=12, color=MUTED)

    # ---- (c) worker lanes (unchanged style Hadi likes)
    # Top reserve 0.98 = title (0.62 + ~0.33 tall) inside the slot; bottom
    # 0.38 = time ticks + clear gap before the Resources title below.
    ax = fig.add_subplot(gs[7], facecolor=PANEL); shrink(ax, (0.98 if view else 1.5) * vs, 0.37, (0.38 if view else 0.6) * vs)
    _hw = (view or {}).get("hidden_workers", 0)
    panel_title(ax, "Workers", ("Running now + finished in the last 2 hours. Darker = seen working." if view
                                else "Each lane = one worker, coloured by type. Darker = seen working."), vs=vs)
    nw = len(workers)
    wt0 = min([w.get("started_at") or now for w in workers] + [t0])
    if view:
        wt0 = max(wt0, t0)
    xlo, xhi = d2n(min(wt0, t0) - 300), d2n(t1 + 900)
    for i, w in enumerate(workers):
        y = nw - 1 - i
        t = types_of(w)
        col = TYPES[t[0]][0]
        s = w.get("started_at") or now
        e = now if w.get("status") == "running" else (w.get("finished_at") or now)
        ax.barh(y, (e - s) / 86400, left=d2n(s), height=0.36, color=col, alpha=0.30, edgecolor=col, lw=1.5)
        seen = [h["t"] for h in hist if any(x["name"] == w["name"] for x in h.get("workers", []))]
        for st in seen:
            ax.barh(y, 900 / 86400, left=d2n(st - 450), height=0.36, color=col, alpha=0.85)
        q = w.get("last_activity_age_s")
        qs = "" if q is None or w.get("status") != "running" else (f" · quiet {q // 60} min" if q >= 120 else " · active")
        if w.get("status") != "running":
            qs = " · ✓ done"
        type_markers(ax, y, t)
        lx = -0.012 - 0.022 * (len(t) - 1) - 0.014
        ax.text(lx, y + 0.12, w["name"], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=16,
                color=INK, fontweight="bold")
        ax.text(lx, y - 0.27, "+".join(t), transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=12, color=col, fontweight="bold")
        xl = max(d2n(s), xlo)
        right = (xl - xlo) / (xhi - xlo) > 0.55
        task = w.get("task", "")
        task_label = task if not view or len(task) <= 32 else task[:31] + "…"
        ax.text(min(d2n(e), xhi) - 0.001 if right else xl + 0.001, y + 0.36, f"{task_label}{qs}", fontsize=13,
                color=INK, va="center", ha="right" if right else "left",
                bbox=dict(boxstyle="round,pad=0.12", fc=PANEL, ec="none", alpha=0.85), zorder=6)
    ax.axvline(d2n(now), color="#B02A2A", lw=2.5)
    ax.set_ylim(-0.6, max(nw, 1) - 0.1)
    ax.set_xlim(xlo, xhi)
    ax.set_yticks([])
    time_axis(ax, t1 - t0)

    # ---- (d) resources
    sub = fig.add_gridspec(9, 1, height_ratios=ratios, hspace=0.0, left=0.12, right=0.97, top=0.985,
                           bottom=0.03)[8].subgridspec(2, 1, height_ratios=[3, 1.3], hspace=0.12)
    # Top reserve 0.98 (was 0.85): the Resources title is ~0.95 tall above
    # its axes, so 0.85 pushed it up into the Workers lanes (00:31 image).
    ax = fig.add_subplot(sub[0], facecolor=PANEL); shrink(ax, (0.98 if view else 1.5) * vs)
    panel_title(ax, "Resources", "100% = the 1.5-core budget and 6 GB. Orange-red = over budget.", vs=vs)
    ax2 = fig.add_subplot(sub[1], facecolor=PANEL, sharex=ax)
    resources(ax, ax2, hist)
    if view:   # phone strip: the legend sat on the lines; the colour words at the line ends say the same
        if ax.get_legend():
            ax.get_legend().remove()
        ax2.set_title("", loc="left")
        ax2.set_ylabel("renders", fontsize=13)
    if hist:
        xs = [d2n(h["t"]) for h in hist]
        pad = 0.004 if len(xs) < 2 else (xs[-1] - xs[0]) * 0.08
        ax.set_xlim(xs[0] - pad, xs[-1] + pad * 3)
        ax2.text(xs[-1], min(max(blender_render_count(h) for h in hist), 3) + 0.35,
                 ", ".join(hist[-1].get("render_projects", [])) + "  ", fontsize=12, color=MUTED, ha="right")

    if footnote:
        fig.text(0.05, 0.008, footnote, fontsize=13, color=MUTED, va="bottom")
    if vs < 1.0:   # fonts/markers shrink with the panels; wrapping was measured unscaled, so nothing overflows
        for t in fig.texts:
            t.set_fontsize(t.get_fontsize() * vs)
        for ax_ in fig.axes:
            for t in ax_.texts:
                t.set_fontsize(t.get_fontsize() * vs)
            for ln in ax_.lines:
                if ln.get_markersize():
                    ln.set_markersize(ln.get_markersize() * vs)
            ax_.tick_params(labelsize=15 * vs)
            if ax_.get_ylabel():
                ax_.yaxis.label.set_fontsize(13 * vs)
            leg = ax_.get_legend()
            if leg:
                for t in leg.get_texts():
                    t.set_fontsize(t.get_fontsize() * vs)
    cut = _fix_overflow(fig)
    if cut:
        print("dashboard: cut to fit its panel: " + "; ".join(f"{a!r} -> {b!r}" for a, b in cut), file=sys.stderr)
    try:
        _atomic_replace(out, lambda tmp: fig.savefig(tmp, facecolor=BG))
    finally:
        plt.close(fig)
    return total_h


def archive_run(plan, workers_doc, ledger, diag, last, snap_name, now, faults=()):
    """Store everything behind this dashboard so day views / rebuilds can use it later."""
    os.makedirs(RUNS, exist_ok=True)
    meta = {}
    lp = os.path.join(OPS, "asks-ledger.md")
    if os.path.exists(lp):
        for line in open(lp):
            m = re.match(r"(last_scanned|last_report):\s*(.*)", line.strip())
            if m:
                meta[m.group(1)] = m.group(2)
    rec = {"t": int(now), "local": ts(now).strftime("%Y-%m-%d %H:%M %Z"), "snapshot": snap_name,
           "plan": plan, "workers": workers_doc, "ledger": {"meta": meta, "rows": ledger},
           "diagnosis": diag, "history_sample": last, "faulty": bool(faults), "faults": list(faults)}
    path = _unique(os.path.join(RUNS, f"run-{ts(now).strftime('%Y%m%d-%H%M%S')}.json"))
    json.dump(rec, open(path, "w"), indent=1)
    return path


def _unique(path):
    """Never overwrite an existing snapshot/run name."""
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    k = 2
    while os.path.exists(f"{base}-{k}{ext}"):
        k += 1
    return f"{base}-{k}{ext}"


def mark_faulty(path, faults, fresh=False):
    """Stamp a red FAULTY banner on the image (or draw a fault card when no image was made).
    fresh=True never stamps the previous run's picture: the fault card stands alone.
    The save is atomic, like every dashboard picture write."""
    from PIL import Image, ImageDraw, ImageFont
    try:
        if fresh:
            raise ValueError("fresh fault card")
        im = Image.open(path).convert("RGB")
    except Exception:
        im = Image.new("RGB", (1080, 600), (245, 231, 201))
    if im.height > PHONE_H or im.width > PHONE_W:   # keep the saved page phone-sized
        r = min(PHONE_W / im.width, PHONE_H / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    except Exception:
        f = ImageFont.load_default()
    import textwrap
    lines = ["FAULTY DASHBOARD"] + [l for x in faults[:2] for l in textwrap.wrap(x, max(20, im.width // 18))][:4]
    d.rectangle([0, 0, im.width, 20 + 40 * len(lines)], fill=(176, 42, 42))
    for k, t in enumerate(lines):
        d.text((20, 10 + 40 * k), t, fill=(255, 255, 255), font=f)
    _atomic_replace(path, lambda tmp: im.save(tmp))


def _method_report():
    """Method quality counts for the text report (H116). Put `line` in every dashboard message."""
    try:
        import method_panel
        mm = method_panel.metrics(load_jobs())
        return dict(line=mm["line"], right=len(mm["right"]), shortcut=len(mm["shortcut"]), unsure=len(mm["unsure"]),
                    not_reviewed=len(mm["unreviewed"]), redo_open=len(mm["redo_open"]), redo_done=len(mm["redo_done"]),
                    shortcut_jobs=mm["shortcut"], no_redo=mm["no_redo"])
    except Exception as e:
        return dict(line=f"Method: check failed ({e})")


def main():
    import fcntl
    width = 1080
    if "--width" in sys.argv:
        width = int(sys.argv[sys.argv.index("--width") + 1])
    if "--scratch" in sys.argv:
        plan, workers, hist = load()
        now = time.time()
        # test render: writes ONLY the given file (no latest.png, snapshot, run record,
        # diagnosis.json or plan.json stamp), so tests never enter the last-10 PDF
        out = sys.argv[sys.argv.index("--scratch") + 1]
        assert os.path.abspath(out) != os.path.abspath(OUT), "--scratch must not be latest.png"
        diag = render(plan, workers, hist, load_ledger(), now, out, width, compact="--full" not in sys.argv)
        faults = [d["problem"] for d in diag if d.get("fault")]
        if faults:
            mark_faulty(out, faults)
        print(json.dumps({"scratch": out, "faults": faults, "method": _method_report(), "diagnosis": diag}, indent=1))
        sys.exit(1 if faults else 0)
    # one live run at a time: a second run waits up to 60 s, then exits 75 without writing
    lockf = open(os.path.join(OPS, ".dashboard.lock"), "w")
    for _ in range(60):
        try:
            fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            time.sleep(1)
    else:
        print("dashboard: another run holds the lock for 60 s; nothing written", file=sys.stderr)
        sys.exit(75)
    _clean_stale_temps(OUT)   # orphans of a killed run; the lock proves no live writer
    plan, workers, hist = load()
    now = time.time()
    ledger, diag, faults = [], [], []
    render_failed = False
    try:
        if stamp_status_changes(plan, now):
            json.dump(plan, open(os.path.join(OPS, "plan.json"), "w"), indent=1)
        ledger = load_ledger()
        # latest.png is replaced only by a completed atomic write (render /
        # mark_faulty): a killed run leaves the previous picture standing,
        # and a completed faulty run replaces it with a marked fault card,
        # never silently showing the previous run as "latest".
        diag = render(plan, workers, hist, ledger, now, OUT, width, compact="--full" not in sys.argv)
    except Exception as e:
        import traceback
        traceback.print_exc()
        render_failed = True
        diag = [dict(sev=3, fault=True, problem=f"Dashboard render failed: {type(e).__name__}: {e}",
                     change="DO NOW: Ravi fix dashboard.py and rerun. Done when the dashboard draws without fault.")] + diag
    finally:
        faults = [d["problem"] for d in diag if d.get("fault")]
        if render_failed or not os.path.exists(OUT):
            mark_faulty(OUT, faults or ["no image produced"], fresh=True)
        elif faults:
            mark_faulty(OUT, faults)
        stamp = ts(now).strftime("%Y%m%d-%H%M%S")
        os.makedirs(SNAP, exist_ok=True)
        snap = _unique(os.path.join(SNAP, f"dash-{stamp}.png"))
        shutil.copy(OUT, snap)
        json.dump({"t": int(now), "faulty": bool(faults), "method": _method_report(), "diagnosis": diag},
                  open(os.path.join(OPS, "diagnosis.json"), "w"), indent=1)
        wp = os.path.join(OPS, "workers.json")
        wdoc = json.load(open(wp)) if os.path.exists(wp) else {"workers": workers}
        run = archive_run(plan, wdoc, ledger, diag, hist[-1] if hist else {}, os.path.basename(snap), now, faults)
        print(json.dumps({"latest": OUT, "snapshot": snap, "run": run, "faulty": bool(faults),
                          "method": _method_report(), "diagnosis": diag}, indent=1))
    if faults:
        sys.exit(1)


if __name__ == "__main__":
    main()
