"""Render policy (Hadi, Dec 25, 2026 15:28-15:29, H143, "Yes, that's it. Go ahead").

Until a unit is locked every render is a fast DRAFT (every 3rd frame on a
global grid 1,4,7,... = 10 fps, each held 3x to 30 fps; half resolution
640x360, Hadi's pick 16:37, never reused in the final (Hadi 16:31 Dec 25, H147);
same Cycles look; per 15-30 s
chunk of beats); Hadi locks units
and chunks from drafts. FINAL-quality renders exist only for LOCKED units and
wait in the FINAL QUEUE until all video work is done (all 14 units locked, or
Hadi releases the queue). The Unit 2 final render running at 15:29 finishes
its pass A (odd frames = the preview); pass B is stopped (frames kept).

One predicate module, read by drift_check (FINALPOLICY rule; ADMIT,
CONSTRAINT, ESTIMATE filters), roles/render_wrangler.py (pass-B stop wake,
estimate skip) and constraint_panel.py (render line label), so the paths
cannot disagree (REV-SYS-REWORK-GATE lesson).

Register shape (explicit markers, never id/prose substrings):
  render job  : drift_check._is_render_job, the ONE identity (anchored id
                grammar, admission_role "render", or any render_kind key
                present: per-chunk ids, SYS-DRAFT-POLICY-2/-3)
  render_kind : "draft" | "final" (exact lowercase after strip; anything
                else is undeclared -> named finding while open)
  final_queue : True (bool True only) on a held final render of a locked
                unit = queued; status must be "held" with a hold reason
  policy_exception : {"by": "Hadi", "at": ISO, "allow": "pass_a"} on a final
                render of an unlocked unit admitted before the policy: pass A
                may finish, pass B may not run
  deliverables.final_queue_released : True (bool) = Hadi released the queue
                early (e.g. a faster machine); else released when 14 locked.

Finite rule list (FINALPOLICY findings), each a binding order:
  KIND     open render (scheduled/waiting_blender_admission/running/code-done,
           not held) with no valid render_kind
  UNLOCKED open final render for a unit not locked, no valid pass_a exception
  PASSB    final render under a pass_a exception, pass A complete (distinct
           odd frames == odd total, render target bound to this job) and the
           job still running in the register (Blender live = stop pass B;
           not live = set done, never restart)
  QUEUE    open final render of a locked unit while the queue is not released
  MARKER   final_queue on a non-final render, on an unlocked unit, on a job
           that is not held, or with a non-bool-True value
  RELEASE  queued finals while the queue is released and the slot is idle
  ESTOPEN  open full-render estimate (tracks render) bound to a final render
           that is held or was stopped by policy (it can never come true)
Out of scope: draft preset values, chunk boundaries, kit/, cron bodies.
"""
import math

POLICY_AT = "2026-12-25T15:29:00-05:00"
RENDER_KINDS = ("draft", "final")
OPEN = ("scheduled", "waiting_blender_admission", "running", "code-done")
N_UNITS = 14


def _dc():
    import drift_check   # lazy: drift_check imports this module at top
    return drift_check


def _status(j):
    return str(j.get("status") or "").strip().lower() if isinstance(j, dict) else ""


def render_kind(j):
    """'draft' / 'final' / None. Exact words only (bool, int, 'Final draft',
    'preview' are undeclared, never guessed)."""
    v = j.get("render_kind") if isinstance(j, dict) else None
    if not isinstance(v, str):
        return None
    v = v.strip().lower()
    return v if v in RENDER_KINDS else None


def is_render(j):
    """A render job for the policy: delegates to drift_check._is_render_job,
    the one identity (anchored id grammar, admission_role "render", or any
    render_kind key; SYS-DRAFT-POLICY-3) (SYS-DRAFT-POLICY-2: per-chunk ids such as RENDER-U3-C1,
    DRAFT-U3-C1, U3-DRAFT-C2 sit outside the grammar; declaring render_kind
    is the marker. The key only adds, never removes: a misspelled value on
    such a job is named by KIND, never silently skipped)."""
    return (isinstance(j, dict) and isinstance(j.get("id"), str) and j["id"].strip() != ""
            and _dc()._is_render_job(j))


def job_unit(j):
    """Exactly one unit or None (multi-unit / no unit -> None, fail closed)."""
    u = _dc()._render_job_unit(j)
    return next(iter(u)) if len(u) == 1 else None


def _strict_unit(v):
    """U<n> for an exact unit value: int (not bool) 1..14, an integral finite
    float, or a string focus.parse_units reads as exactly one unit. Fractions,
    non-finite, bools, out of range -> None (never rounded into a lock)."""
    if isinstance(v, bool):
        return None
    if isinstance(v, float):
        if not math.isfinite(v) or v != int(v):
            return None
        v = int(v)
    if isinstance(v, int):
        return f"U{v}" if 1 <= v <= N_UNITS else None
    if isinstance(v, str):
        import focus
        try:
            u = focus.parse_units(v)
        except Exception:
            return None
        return next(iter(u)) if len(u) == 1 else None
    return None


def locked_units(reg):
    """Locked set from deliverables.locked_units (live shape [{unit: 1, name}]
    or ['U1']); a dict's unit wins, None unit falls back to name. Strict
    (_strict_unit), never raises: a malformed entry locks nothing."""
    d = reg.get("deliverables") if isinstance(reg, dict) else None
    raw = d.get("locked_units") if isinstance(d, dict) else None
    out = set()
    for e in raw if isinstance(raw, (list, tuple)) else []:
        v = e.get("unit") if isinstance(e, dict) else e
        if isinstance(e, dict) and v is None:
            v = e.get("name")
        u = _strict_unit(v)
        if u:
            out.add(u)
    return out


def queue_released(reg):
    """True when every unit is locked or Hadi released the queue (bool True)."""
    if not isinstance(reg, dict):
        return False
    d = reg.get("deliverables")
    if isinstance(d, dict) and d.get("final_queue_released") is True:
        return True
    return len(locked_units(reg)) >= N_UNITS


def is_open(j):
    return _status(j) in OPEN and not _held(j)


def _held(j):
    import focus
    return focus.held(j)


def is_final_queued(j, reg=None):
    """A render held in the final queue: final kind, held with a reason,
    final_queue exactly True, and (when reg given) its one unit locked."""
    if not is_render(j) or render_kind(j) != "final" or j.get("final_queue") is not True:
        return False
    if _status(j) != "held" or not (j.get("hold") or j.get("held_reason")):
        return False
    if reg is not None:
        u = job_unit(j)
        return u is not None and u in locked_units(reg)
    return True


def pass_a_exception(j):
    """Valid grandfather exception: dict with by (str), at (str) and
    allow == 'pass_a' exactly."""
    e = j.get("policy_exception") if isinstance(j, dict) else None
    return (isinstance(e, dict) and e.get("allow") == "pass_a"
            and isinstance(e.get("by"), str) and e["by"].strip() != ""
            and isinstance(e.get("at"), str) and e["at"].strip() != "")


def _count(v, hi):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        f = float(v)
    except (OverflowError, ValueError):
        return None
    if not math.isfinite(f) or f != int(f) or f < 0 or f > hi:
        return None
    return int(f)


def pass_a_complete(j, render):
    """True / False / None (unknown). Bound to this job: render['job'] must
    equal the job id; counts are distinct in-range odd frames (renderstat)."""
    if not isinstance(render, dict) or not isinstance(j, dict):
        return None
    if render.get("job") != j.get("id"):
        return None
    t = _count(render.get("total"), 10 ** 9)
    if not t:
        return None
    odd_total = (t + 1) // 2
    odd = _count(render.get("odd_done"), odd_total)
    if odd is None:
        return None
    return odd >= odd_total


def admissible(j, reg):
    """May this open render take the Blender slot under the policy?
    Draft: yes. Final: only for a locked unit with the queue released, or
    under a pass_a exception (pass B is policed separately). Undeclared
    kind: no (named by KIND)."""
    k = render_kind(j)
    if k == "draft":
        return True
    if k != "final":
        return False
    if pass_a_exception(j):
        return True
    u = job_unit(j)
    return u is not None and u in locked_units(reg) and queue_released(reg)


def held_by_policy(j, reg):
    """A declared final render the policy keeps off the slot (unlocked unit
    without exception, or queued until all video is done). Only these leave
    idle-slot / waiting judgements; an undeclared kind stays visible there
    (fail toward flagging) and KIND names it separately."""
    return is_render(j) and render_kind(j) == "final" and not admissible(j, reg)


FROZEN = ("held", "done", "superseded")


def estimate_frozen(job_id, reg):
    """An estimate bound to a final render that is held (final queue) or was
    stopped by policy (done/superseded with frames incomplete, e.g. Unit 2
    after pass A) is never judged late: no render is moving, and the queue
    waits for video work by policy, not by slip."""
    if not isinstance(reg, dict) or not isinstance(job_id, str):
        return False
    jobs = reg.get("jobs") if isinstance(reg.get("jobs"), list) else []
    for j in jobs:
        if isinstance(j, dict) and j.get("id") == job_id:
            return is_render(j) and render_kind(j) == "final" and _status(j) in FROZEN
    return False


def _open_full_estimates(promises, job_id):
    items = promises.get("items") if isinstance(promises, dict) else None
    out = []
    for p in items if isinstance(items, list) else []:
        if not isinstance(p, dict) or p.get("job") != job_id:
            continue
        # SYS-DRAFT-POLICY-2: the same open test ESTIMATE uses
        # (drift_check._estimate_open), never a list of closed spellings --
        # a superseded/cancelled estimate is history and never fires.
        if _dc()._estimate_open(p) and _dc()._estimate_tracks(p) == "render":
            out.append(p)
    return out


def findings(reg, render=None, blender_live=False, promises=None):
    """[(code, subject, evidence, order)] -- pure, never raises on shape."""
    out = []
    if not isinstance(reg, dict):
        return out
    raw = reg.get("jobs")
    jobs = [j for j in raw if isinstance(j, dict)] if isinstance(raw, list) else []
    locked = locked_units(reg)
    released = queue_released(reg)
    queued = []
    for j in jobs:
        if not is_render(j):
            continue
        jid, st, k, u = j["id"], _status(j), render_kind(j), job_unit(j)
        fq = j.get("final_queue")
        if fq is not None and fq is not False:
            bad = []
            if fq is not True:
                bad.append(f"final_queue is {fq!r:.40}, not true")
            if k != "final":
                bad.append(f"render_kind {j.get('render_kind')!r:.40} is not final")
            if u is None or u not in locked:
                bad.append(f"unit {u or 'unknown'} is not locked")
            if st != "held" or not (j.get("hold") or j.get("held_reason")):
                bad.append(f"status {st or 'missing'} is not held with a reason")
            if bad:
                out.append(("MARKER", jid, f"{jid}: " + "; ".join(bad),
                            f"DO NOW: Ravi fix {jid} through jobsdb: the final queue holds only "
                            "held final renders of locked units (render_kind final, final_queue true, "
                            f"hold reason). Done when {jid} is a valid queued final or carries no final_queue."))
                continue
            queued.append(j)
            continue
        if st not in OPEN or _held(j):
            continue
        if k is None:
            out.append(("KIND", jid,
                        f"{jid} ({st}) declares no render_kind (got {j.get('render_kind')!r:.40})",
                        f"DO NOW: Ravi set render_kind on {jid} through jobsdb: draft (unit not locked) "
                        f"or final (locked unit, final queue). Done when {jid} names its render_kind."))
            continue
        if k != "final":
            continue
        if u is None or u not in locked:
            if pass_a_exception(j):
                done = pass_a_complete(j, render)
                if done and st == "running":
                    out.append(("PASSB", jid,
                                f"{jid}: pass A (preview) complete for unlocked {u or 'unit'}; "
                                + ("final-quality pass B is running against the policy" if blender_live
                                   else "no render process, register still says running (never restart it)"),
                                f"DO NOW: Ravi stop {jid} pass B now (kill the render after the current frame; "
                                "every rendered frame is kept for the final), assemble the preview, and set "
                                f"{jid} done with pass A only through jobsdb. Done when no blender process "
                                f"runs for {jid} and its status is done."))
                continue
            out.append(("UNLOCKED", jid,
                        f"{jid} ({st}) is a final-quality render for {u or 'an unknown unit'}, "
                        "which is not locked",
                        f"DO NOW: Ravi replace {jid} with a draft render (every 3rd frame = 10 fps on the global grid, held 3x, half resolution, per chunk) "
                        f"through jobsdb; final renders wait for Hadi's lock. Done when {jid} is "
                        "render_kind draft or superseded by a draft job."))
            continue
        if not released:
            out.append(("QUEUE", jid,
                        f"{jid} ({st}) is a final render for locked {u} while video work remains "
                        f"({len(locked)} of {N_UNITS} units locked)",
                        f"DO NOW: Ravi move {jid} to the final queue through jobsdb (status held, "
                        "final_queue true, hold reason 'final queue: runs when all video work is done'); "
                        f"stop it first if running, keeping its frames. Done when {jid} is held in the final queue."))
    for j in jobs:
        if is_render(j) and estimate_frozen(j["id"], reg):
            for p in _open_full_estimates(promises, j["id"]):
                pid = str(p.get("id") or p.get("what") or "unnamed")[:60]
                out.append(("ESTOPEN", pid,
                            f"open full-render estimate {pid} is bound to {j['id']} "
                            f"({_status(j)}, final render not moving under the render policy)",
                            f"DO NOW: Ravi close {pid} in promises.json (final render queued until "
                            "lock + all video done) and tell Hadi with a voice note if he still expects "
                            f"that time. Done when {pid} is closed."))
    if released and queued and not blender_live:
        ids = ", ".join(sorted(j["id"] for j in queued)[:4])
        out.append(("RELEASE", "final-queue",
                    f"final queue released ({len(locked)} of {N_UNITS} locked) and {len(queued)} "
                    f"queued final(s) wait with the Blender slot idle: {ids}",
                    "DO NOW: Ravi admit the first queued final render (or move the queue to the "
                    "machine Hadi approved). Done when a final render's blender process is running."))
    return out


def queue_summary(reg):
    """(n_queued, released) for the constraint strip; malformed -> (0, False)."""
    if not isinstance(reg, dict) or not isinstance(reg.get("jobs"), list):
        return 0, False
    n = sum(1 for j in reg["jobs"] if isinstance(j, dict) and is_final_queued(j, reg))
    return n, queue_released(reg)
