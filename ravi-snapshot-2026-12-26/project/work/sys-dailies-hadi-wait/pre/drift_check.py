"""Standards-drift check, run on every dashboard (Hadi, Dec 25 2026 01:56, request H130).

Hadi: "Is the dashboard update also including the self inconsistency issues so
that regularly it's been checked to flag if you are starting to diverge or
deviate from your standards?"

Plain Python, seconds. Each rule reads evidence only (register, files, the chat
scan the run writes, process table) and returns findings; every finding carries
a binding order ("DO NOW: ... Done when ...") per the dashboard DIRECTIVE
LANGUAGE rule. Every rule is proven on a known-good and a known-bad case in
test_drift.py before it may report (check-proof rule, SOUL.md Dec 25 01:15).

Inputs (all in this folder unless noted):
  jobs.json          atomic register (read-only here)
  chat-scan.json     written by the dashboard run from the main chat since the
                     previous run: [{"t": ISO, "role": "assistant"|"user",
                     "text": str, "attachments": [kind or path, ...]}]
  dailies.json       watchable things sent to Hadi
  promises.json      Ravi's promises/estimates to Hadi (comprehensive gaps)
  drift-state.json   baseline for "newly written" rules (unsure verdicts)
  render folder      ~/workspace/projects/section-zero-blender/unit1-final/render-gen
Writes drift.json (findings + rule counts) and prints a short summary.

Usage: python3 drift_check.py [--now EPOCH] [--json] [--commit]  (--commit advances drift-state.json; standards-auditor only)
"""
import datetime as _dt, glob, hashlib, json, math, os, re, sys, time
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
TZ = ZoneInfo("America/New_York")
sys.path.insert(0, HERE)
import focus  # noqa: E402  (one source for focus/WIP rules)

STATUSES = {"scheduled", "held", "running", "code-done", "done", "superseded",
            "waiting_blender_admission"}
DAILIES_MAX_MIN = 60
ADMIT_IDLE_MIN = 10
ESTIMATE_SLACK_MIN = 15
import renderstat  # noqa: E402
import render_policy  # noqa: E402  (H143 drafts/final queue, one predicate)
import request_dup  # noqa: E402  (one duplicate_of rule, shared with dashboard)
from blender_detect import blender_live  # noqa: E402  (one Blender detector, shared)
RENDER_DIR = renderstat.TARGET["folder"]   # one render target (REV-ROLES defect 2)


# ---------- small helpers ----------
def _load(name, default):
    p = name if os.path.isabs(name) else os.path.join(HERE, name)
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def parse_t(v):
    """Epoch seconds from an epoch number or any ISO form the register holds
    (REV-ROLES defect 3: fractional seconds, Z, offsets, space separator,
    ' EST' suffix). Naive = America/New_York."""
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        try:
            return float(v)
        except OverflowError:
            return None  # huge int (10**400) is not a time, never a crash
    s = str(v).strip()
    if s.endswith(" EST") or s.endswith(" EDT"):
        s = s[:-4]
    try:
        return float(s) if re.fullmatch(r"\d{9,11}(\.\d+)?", s) else _iso(s)
    except ValueError:
        return None


def _iso(s):
    try:
        d = _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        d = None
        for fmt in ("%Y-%m-%d %H:%M %Z", "%Y-%m-%dT%H:%M:%S.%f%z"):
            try:
                d = _dt.datetime.strptime(s, fmt)
                break
            except ValueError:
                pass
        if d is None:
            raise
    if d.tzinfo is None:
        d = d.replace(tzinfo=TZ)
    return d.timestamp()


def clock(t):
    return _dt.datetime.fromtimestamp(t, TZ).strftime("%H:%M") if t else "?"


def _list(v):
    if v is None:
        return []
    if isinstance(v, str):
        return [x.strip() for x in v.split(",") if x.strip()]
    return list(v)


def finding(rule, evidence, order, severity="drift", subject=None):
    """subject = the stable thing the finding is about (job id, promise id, or
    "" for count rules); recurrence is keyed on rule + subject (REV-ROLES defect 4)."""
    f = {"rule": rule, "severity": severity, "evidence": evidence, "order": order}
    if subject is not None:
        f["subject"] = subject
    return f


def _allowed(reg):
    return focus.focus_units(reg)


# ---------- rules ----------
# Each rule(ctx) -> list of findings. ctx keys: reg, chat, dailies, promises,
# state, now, blender_live, render, texts.

def _outage_t(v):
    """Finite epoch from an outage-record time; bools/NaN/inf/huge ints
    (10**400, valid JSON) are not times -- named malformed by the caller,
    never an OverflowError killing the VOICE rule (REV-SYS-VOICE-
    CATCHUP-NOTE, Dec 26 2026). Time fields accept epoch numbers, so
    they are numeric fields for the known-bad catalogue."""
    if isinstance(v, bool):
        return None
    t = parse_t(v)
    return t if t is not None and math.isfinite(t) else None


def _voice_outages(ctx):
    """Structured TTS-outage records (voice-outages.json, SYS-VOICE-CATCHUP-NOTE).

    Returns (windows, problems): windows are (start, end, catchup_t,
    covers_start, covers_end) for disclosed outages whose later catch-up
    voice note names the window it covers; problems name every malformed
    record. Absent record (no ctx key / no file) = no windows, no problem:
    replies then fire exactly as before. A present-but-wrong-shape record
    is named, never defaulted to empty, and covers nothing. An outage with
    no catch-up yet, or not disclosed, is valid and covers nothing."""
    raw = ctx.get("voice_outages")
    if raw is None:
        return [], []
    if not isinstance(raw, dict):
        return [], [f"voice-outages record is {type(raw).__name__}, not an object with an items list"]
    if raw.get("malformed"):
        return [], ["voice-outages.json is present but unparseable"]
    items = raw.get("items")
    if not isinstance(items, list):
        return [], ["voice-outages.json items is not a list"]
    windows, problems, seen_ids = [], [], set()
    for i, it in enumerate(items):
        if not isinstance(it, dict):
            problems.append(f"voice-outages.json items[{i}] is not an object")
            continue
        oid = it.get("id")
        name = oid.strip() if isinstance(oid, str) and oid.strip() else f"items[{i}]"
        if not isinstance(oid, str) or not oid.strip():
            problems.append(f"voice-outages.json items[{i}] has no id")
            continue
        if name in seen_ids:
            problems.append(f"voice-outages.json id {name} is duplicated")
            continue
        seen_ids.add(name)
        start, end = _outage_t(it.get("start")), _outage_t(it.get("end"))
        if start is None or end is None or end < start:
            problems.append(f"voice-outages.json {name}: start/end are not a valid window")
            continue
        if it.get("disclosed") is not True:
            continue  # undisclosed outage covers nothing; replies still fire
        cu = it.get("catchup")
        if cu is None:
            continue  # disclosed, catch-up not sent yet; replies still fire
        if not isinstance(cu, dict):
            problems.append(f"voice-outages.json {name}: catchup is not an object or null")
            continue
        ct = _outage_t(cu.get("t"))
        cs, ce = _outage_t(cu.get("covers_start")), _outage_t(cu.get("covers_end"))
        path = cu.get("path")
        resolved = None
        if isinstance(path, str) and path.strip() \
                and re.search(r"\.(mp3|m4a|wav|ogg)$", path.strip(), re.I):
            p = os.path.expanduser(path.strip())
            resolved = p if os.path.isabs(p) else os.path.join(HERE, p)
        if ct is None or cs is None or ce is None or ce < cs \
                or resolved is None or not os.path.isfile(resolved):
            problems.append(f"voice-outages.json {name}: catchup needs a valid t, "
                            "covers_start/covers_end window, and an existing audio path")
            continue
        windows.append((start, end, ct, cs, ce))
    return windows, problems


def r_voice(ctx):
    """SOUL.md: every reply to Hadi carries a voice note. In the message store a
    voice note is a main-chat presentation event whose text starts "Voice note"
    within ~2 min of the reply (measured Dec 25: 0-1 s apart). A reply inside
    a disclosed TTS outage is covered when a later catch-up voice note names
    that window (voice-outages.json); with no outage record or no catch-up
    it still fires (SYS-VOICE-CATCHUP-NOTE, Dec 26 2026)."""
    voices = [parse_t(m.get("t")) for m in ctx["chat"]
              if m.get("kind") == "voice" or str(m.get("text") or "").lower().startswith("voice note")]
    voices = [v for v in voices if v]
    windows, problems = _voice_outages(ctx)
    out = [finding("VOICE", p,
                   "DO NOW: Ravi fix voice-outages.json so every outage record is "
                   "{id, start, end, disclosed, catchup:{t, path, covers_start, covers_end}}. "
                   "Done when the VOICE rule names no malformed outage record.",
                   subject="voice-outages") for p in problems]
    for m in ctx["chat"]:
        if m.get("role") != "assistant" or m.get("kind", "message") != "message":
            continue
        text = m.get("text") or ""
        if not text.strip() or text.lower().startswith("voice note"):
            continue
        t = parse_t(m.get("t"))
        att = " ".join(str(a) for a in (m.get("attachments") or []))
        if re.search(r"\.(mp3|m4a|wav|ogg)\b", att + " " + text, re.I):
            continue
        if t and any(abs(v - t) <= 120 for v in voices):
            continue
        if t and any(s <= t <= e and cs <= t <= ce and ct >= t
                     for s, e, ct, cs, ce in windows):
            continue  # disclosed outage + later catch-up naming this window
        out.append(finding("VOICE", f"reply at {clock(t)} has no voice note: \"{text[:60]}\"",
                           "DO NOW: Ravi resend that reply to Hadi with its voice note. Done when the chat shows the voice note under it."))
    return out


def _running(reg):
    return [j for j in reg.get("jobs", []) if j.get("status") == "running"]


def r_focus(ctx):
    """H121 / Hadi 01:55: never launch out-of-focus work."""
    allowed = _allowed(ctx["reg"])
    out = []
    for j in _running(ctx["reg"]):
        if focus.in_focus(j, allowed):
            continue
        if not focus.item_units(j):
            out.append(finding("FOCUS", f"{j['id']} running with no unit recorded (focus unproven)",
                               f"DO NOW: Ravi write {j['id']}'s unit field through jobsdb. Done when focus.py ranks it in focus or it is stopped."))
        else:
            out.append(finding("FOCUS", f"{j['id']} running outside focus {sorted(allowed)}",
                               f"DO NOW: Ravi stop {j['id']} or set it held with its reason. Done when no running job is outside the focus."))
    return out


def r_wip(ctx):
    """Hadi 01:55: >=3 workers only when >=3 independent focus jobs; never above WIP cap."""
    reg, allowed = ctx["reg"], _allowed(ctx["reg"])
    jobs = reg.get("jobs", [])
    import constraint_panel  # one source for the WIP count (same number the Constraint strip shows)
    n_open, _ = constraint_panel.wip(reg)
    n_open = n_open or 0
    out = []
    stages = focus.wip_stages(reg, ctx.get("now"))
    ctx["wip_stages"] = stages
    if focus.STAGE_LIMITS_APPROVED:
        if len(stages["in_progress"]) > focus.IN_PROGRESS_CAP:
            out.append(finding("WIP", f"{len(stages['in_progress'])} in progress > cap {focus.IN_PROGRESS_CAP}",
                               "DO NOW: Ravi launch nothing new until running in-focus jobs finish. Done when in progress is at or under the cap.", subject="in_progress"))
        if len(stages["awaiting_review"]) > focus.REVIEW_CAP:
            ids = ", ".join(stages["awaiting_review"][:6])
            under = (f" (under review separately: {len(stages['under_review'])}: "
                     f"{', '.join(stages['under_review'][:6])})") if stages["under_review"] else ""
            out.append(finding("WIP", f"{len(stages['awaiting_review'])} awaiting review > {focus.REVIEW_CAP}: {ids}{under}",
                               f"DO NOW: Ravi launch reviews for the code-done jobs ({ids}) before any new build. Done when awaiting review is at or under {focus.REVIEW_CAP}.", subject="awaiting_review"))
        if len(stages["under_review"]) > focus.REVIEW_CAP \
                and focus.UNDER_REVIEW_CAP is None:
            # SYS-UNDER-REVIEW-CAP: reporting only. REVIEW_CAP here is a
            # reference point, never an under-review cap or launch gate;
            # whether under-review is capped, and how, is Hadi's decision.
            ids = ", ".join(stages["under_review"][:6])
            out.append(finding("WIP", f"{len(stages['under_review'])} under review ({ids}), "
                               f"above the awaiting-review cap {focus.REVIEW_CAP} used only as a "
                               f"reference; review column total "
                               f"{len(stages['awaiting_review']) + len(stages['under_review'])}; "
                               f"no under-review cap is set",
                               focus.UNDER_REVIEW_DECISION + ". No action required until "
                               "he decides; counting and reporting only.",
                               severity="note", subject="under_review"))
    elif n_open > focus.WIP_CAP:
        out.append(finding("WIP", f"{n_open} started in-focus jobs (running+code-done+waiting for Blender) > cap {focus.WIP_CAP}"
                           f" (in progress {len(stages['in_progress'])}, awaiting review {len(stages['awaiting_review'])}, under review {len(stages['under_review'])}, waiting for Blender {len(stages['waiting_blender'])})",
                           "DO NOW: Ravi launch nothing new and finish started in-focus jobs, reviews of code-done jobs first. Done when started in-focus jobs are at or under the cap.",
                           subject="cap"))
    ready = focus.ready_jobs(reg, ctx.get("render"))   # one ready predicate (incl. met triggers)
    running_f = [j for j in _running(reg) if focus.in_focus(j, allowed) and j.get("worker") != "ravi-slot"]
    # Review gate (REV-WIP-STAGES-LIVE-2): at REVIEW_CAP or more awaiting
    # review this order names reviews only; a shortfall with no ready
    # review is a note, never a build order into a full column.
    n_rev = len(stages["awaiting_review"])
    # Constraint-chain jobs first (SYS-DAILY-FEEDS-CONSTRAINT): the
    # order below says "constraint-feeding first", so the ids it names
    # are sorted that way, not register order.
    gated = focus.constraint_first(focus.gated_ready(ready, n_rev, reg), jobs)
    if len(running_f) + len(ready) >= focus.MIN_WORKERS and len(running_f) < focus.MIN_WORKERS and ready:
        if gated:
            ids = ", ".join(j["id"] for j in gated[:3])
            out.append(finding("MIN3", f"{len(running_f)} focus workers running, ready in-focus: {ids}",
                               f"DO NOW: Ravi launch the ready in-focus jobs ({ids}), constraint-feeding first. Done when 3 in-focus workers run or no ready in-focus job remains.",
                               subject=""))
        else:
            why = (f"review column full ({n_rev}/{focus.REVIEW_CAP} awaiting review), "
                   "ready jobs are builds" if focus.review_gate_binds(n_rev)
                   else "ready jobs lack complete claim_proof (HYGIENE order)")
            out.append(finding("MIN3", f"{len(running_f)} focus workers running; {why}",
                               "No action required: reviews launch before any new build while the review column is full."
                               if focus.review_gate_binds(n_rev) else
                               "No action required: complete the claim_proof entry named by HYGIENE first.",
                               severity="note", subject=""))
    return out


def r_hygiene(ctx):
    """Worker briefs name existing skills; every live job has est_min and a worker.
    Claim-proof gate (SYS-REWORK-GATE + SYS-VIDEO-CLAIM-GATE): a ready
    (scheduled, in focus, dependencies done) or running system register
    job or video build job with no complete
    claim_proof is flagged with the order to complete the entry; gated_ready
    never launch-orders it and jobsdb refuses running/code-done."""
    out = []
    reg = ctx["reg"]
    byid = {j.get("id"): j for j in reg.get("jobs", [])}
    for j in reg.get("jobs", []):
        ready = focus.is_ready_job(j, reg, ctx.get("render"))
        if ready or j.get("status") == "running":
            bad = focus.claim_proof_problems(j, reg, register=True)   # register entry: no plan-block exemption
            if bad:
                out.append(finding("HYGIENE",
                                   f"{j['id']}: {'ready' if ready else 'running'} job "
                                   f"without complete claim_proof ({'; '.join(bad)})",
                                   f"DO NOW: Ravi complete {j['id']}'s claim_proof in jobs.json "
                                   "(scope class/single, finite boundary with out of scope, "
                                   "reference, known_bad, live_shape, and enumeration test for "
                                   f"a class claim) before launching it. Done when gated_ready "
                                   f"includes {j['id']} and jobsdb check passes.",
                                   subject=j["id"]))
    for j in _running(ctx["reg"]):
        miss = []
        sk = _list(j.get("skills"))
        if not sk:
            miss.append("no skills")
        for p in sk:
            if not os.path.exists(os.path.expanduser(p)):
                miss.append(f"missing skill {p}")
        if not isinstance(j.get("est_min"), (int, float)):
            miss.append("no est_min")
        if not j.get("worker"):
            miss.append("no worker")
        if miss:
            out.append(finding("HYGIENE", f"{j['id']}: {', '.join(miss)}",
                               f"DO NOW: Ravi give {j['id']} {', '.join(miss).replace('no ', '')} through jobsdb. Done when jobsdb check passes and the job lists them."))
    return out


def _review_targets(j, ids):
    t = set(_list(j.get("reviews"))) | set(_list(j.get("review_of")))
    if not t:
        for tok in re.findall(r"\b[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\b", str(j.get("task") or "")):
            if tok in ids and tok != j.get("id"):
                t.add(tok)
    return t & ids


def r_verdict(ctx):
    """Reviews write method_verdict onto the reviewed job (lesson Dec 25 01:53)."""
    jobs = ctx["reg"].get("jobs", [])
    byid = {j.get("id"): j for j in jobs}
    ids = set(byid)
    out = []
    for j in jobs:
        if j.get("type") != "review" or j.get("status") != "done":
            continue
        if not (j.get("method_verdict") or j.get("review_verdict") or j.get("method_verdicts")):
            continue
        for tid in sorted(_review_targets(j, ids)):
            t = byid[tid]
            if t.get("type") != "build" or t.get("status") in ("held", "superseded"):
                continue
            if not (t.get("method_verdict") or t.get("method_review")):
                out.append(finding("VERDICT", f"{j['id']} reviewed {tid} but {tid} has no method_verdict",
                                   f"DO NOW: Ravi copy {j['id']}'s verdict onto {tid} through jobsdb. Done when {tid} shows method_verdict."))
    return out


def r_unsure(ctx):
    """Hadi 00:11: never 'unsure'. Flags any unsure verdict not in the recorded baseline."""
    base = set(ctx["state"].get("unsure_baseline", []))
    out = []
    for j in ctx["reg"].get("jobs", []):
        if "unsure" in str(j.get("method_verdict") or "").lower() and j.get("id") not in base:
            out.append(finding("UNSURE", f"{j['id']} has a new 'unsure' verdict",
                               f"DO NOW: Ravi send {j['id']} back to its reviewer to research until right way or shortcut. Done when its verdict is right way or shortcut."))
    return out


def _dep_ids(j):
    """depends_on as a list of dep id strings; malformed shapes come back as
    one named bad entry instead of raising (fail closed, never crash)."""
    v = j.get("depends_on")
    if v is None:
        return []
    if isinstance(v, str):
        return [x.strip() for x in v.split(",") if x.strip()]
    if isinstance(v, (list, tuple)):
        return [x if isinstance(x, str) else f"<malformed dep {x!r}>" for x in v]
    return [f"<malformed depends_on {v!r}>"]


def _type_tokens(j):
    """Job type as a token set: live spellings are single words plus the
    composite "research+build" (REV-SYS-VIDEO-CLAIM-GATE), so split on any
    non-letter. A list/tuple type contributes each entry's tokens; any other
    shape contributes none (fail closed where a known type is required)."""
    v = j.get("type")
    parts = v if isinstance(v, (list, tuple)) else [v]
    out = set()
    for part in parts:
        if isinstance(part, str):
            out.update(t for t in re.split(r"[^a-z]+", part.strip().lower()) if t)
    return out


def _is_review_job(j):
    """Composite review types count as review (build+review); token match,
    so "preview" is not review. REV- prefix is the other live spelling."""
    return "review" in _type_tokens(j) or \
        str(j.get("id", "")).strip().upper().startswith("REV-")


def _status(j):
    return str(j.get("status") or "").strip().lower()


# Render/gate identity (SYS-RENDER-ADMISSION-DEPS-2, REV-SYS-RENDER-
# ADMISSION-DEPS): anchored id grammar proven against every live spelling,
# never substring. Render: RENDER-U2, RENDER-S1, RENDER-S1-U1 (held),
# RU3-render, U6-render. Not render: RENDER-STATE-EVAL, RENDER-RECOVER-DEAD,
# SYS-RENDER-ADMISSION-DEPS, U1-HIDE-RENDER. Gate: GATE-U2-PRERENDER,
# GATE-U2-GEN-3, U2-GEN-EVALDUMP. Not gate (check-code): SYS-VIDEO-CLAIM-
# GATE-2, SYS-REWORK-GATE-2, GATE-harden, U2-INVESTIGATE. An explicit
# admission_role marker ("render" / "film_gate") may ADD identity for a
# future id outside the grammar; it never removes grammar identity, and an
# unrecognised marker value adds nothing (fail closed).
_RENDER_ID = re.compile(r"(?:RENDER-(?:U\d+|S\d+(?:-U\d+)?)|R?U\d+-RENDER)(?:-\d+)?")
_GATE_ID = re.compile(r"(?:GATE-U\d+(?:-(?:GEN|PRERENDER|FRESH))?|U\d+-GEN-EVALDUMP)(?:-\d+)?")
_KNOWN_TYPES = {"build", "ops", "research", "publish", "review"}


def _marker(j):
    v = j.get("admission_role")
    return v.strip().lower() if isinstance(v, str) else ""


def _is_render_job(j):
    """THE render-job identity (SYS-DRAFT-POLICY-3: one test, read by ADMIT,
    RENDERDEPS, _admission_role, CONSTRAINT via focus.blender_waiting, the
    wrangler and render_policy.is_render). Anchored id grammar, OR
    admission_role "render", OR a render_kind key with any value (per-chunk
    drafts such as DRAFT-U3-C1 / U3-DRAFT-C2 sit outside the grammar; the key
    only adds identity, and a misspelled value is named by FINALPOLICY KIND)."""
    if not isinstance(j, dict):
        return False
    i = str(j.get("id", "")).strip().upper()
    return bool(_RENDER_ID.fullmatch(i)) or _marker(j) == "render" or "render_kind" in j


def _is_gate_job(j):
    i = str(j.get("id", "")).strip().upper()
    if not (_GATE_ID.fullmatch(i) or _marker(j) == "film_gate"):
        return False
    # A review (incl. composite build+review) is never the film gate, and
    # an unknown/absent type fails closed: the gate's live types are
    # build/ops, and an unrecognised spelling is not proven film proof.
    toks = _type_tokens(j)
    return bool(toks) and toks <= _KNOWN_TYPES and not _is_review_job(j)


def _admission_role(j):
    """render / film_gate / neither, for the live-spelling enumeration."""
    if _is_render_job(j):
        return "render"
    if _is_gate_job(j):
        return "film_gate"
    return "neither"


def r_render_deps(ctx):
    """Render admission (Ravi cutback Dec 25 13:26, SYS-RENDER-ADMISSION-DEPS):
    once the film is proven (live compare PASS + gate PASS on the real dump)
    the render is admitted; check-code reviews run in parallel and never
    appear as render deps. So an open render job's depends_on names only the
    film-proven gate job(s): a review dep (any status), a non-gate dep, or a
    dep id missing from the register is a finding, and so is naming no gate
    at all. A gate/prerender job marked done while a dep is unmet (not done
    or superseded, or missing) is a finding: the register must match the
    admission actually used. Done/superseded/held renders are history or
    parked and are not judged."""
    raw = ctx["reg"].get("jobs", [])
    if not isinstance(raw, list):
        return [finding("RENDERDEPS", f"jobs is not a list ({type(raw).__name__}); "
                        "render deps cannot be judged",
                        "DO NOW: Ravi repair jobs.json through jobsdb so jobs is a list. "
                        "Done when jobsdb check passes and render deps judge clean.",
                        subject="jobs")]
    jobs = [j for j in raw if isinstance(j, dict)]
    byid = {j.get("id"): j for j in jobs if isinstance(j.get("id"), str)}
    out = []
    for j in jobs:
        jid = j.get("id")
        if not isinstance(jid, str):
            continue
        deps = list(dict.fromkeys(_dep_ids(j)))
        if _is_render_job(j) and \
                _status(j) in ("scheduled", "waiting_blender_admission", "running", "code-done") and \
                not focus.held(j):
            bad, has_gate = [], False
            for d in deps:
                t = byid.get(d)
                if t is None:
                    bad.append(f"{d} (not in register)")
                elif _is_review_job(t):
                    bad.append(f"{d} (check-code review, status {t.get('status')})")
                elif _is_gate_job(t):
                    has_gate = True
                else:
                    bad.append(f"{d} (not the film-proven gate, status {t.get('status')})")
            if bad or not has_gate:
                why = []
                if bad:
                    why.append("depends_on names " + ", ".join(bad))
                if not has_gate:
                    why.append("depends_on names no film-proven gate job")
                out.append(finding(
                    "RENDERDEPS", f"{jid} ({j.get('status')}): " + "; ".join(why),
                    f"DO NOW: Ravi rewrite {jid} depends_on through jobsdb to name only the "
                    "film-proven gate job (live compare PASS + gate PASS); check-code reviews "
                    f"run in parallel, never as render deps. Done when {jid} depends_on names "
                    "the gate job and no review or other job.",
                    subject=jid))
        if _is_gate_job(j) and _status(j) == "done":
            unmet = [d for d in deps if d == jid or
                     _status(byid.get(d, {})) not in ("done", "superseded")]
            if unmet:
                named = ", ".join(
                    f"{d} (status {byid[d].get('status')})" if d in byid else f"{d} (not in register)"
                    for d in unmet)
                out.append(finding(
                    "RENDERDEPS", f"{jid} marked done with unmet dep(s): {named}",
                    f"DO NOW: Ravi rewrite {jid} depends_on through jobsdb to the deps the "
                    "gate actually ran on, or reopen it. Done when no done gate job names "
                    "an unmet dep.",
                    subject=jid))
    return out


def r_overrun(ctx):
    """Hadi Dec 23/24: no job past 2x its estimate without a measured cause."""
    out = []
    now = ctx["now"]
    for j in _running(ctx["reg"]):
        st = parse_t(j.get("started_at") or j.get("started"))
        est = j.get("est_min")
        if not st or not isinstance(est, (int, float)) or est <= 0:
            continue
        el = (now - st) / 60
        if el > 2 * est and not j.get("overrun_cause"):
            out.append(finding("OVERRUN", f"{j['id']} {el:.0f} min vs est {est} (>2x), no overrun_cause",
                               f"DO NOW: Ravi measure why {j['id']} overran and write overrun_cause + overrun_fix. Done when both fields are in jobs.json.",
                               subject=j["id"]))
    return out


def r_constraint(ctx):
    """ToC: the constraint (Blender slot) never idles while focus work is open."""
    if ctx["blender_live"]:
        return []
    allowed = _allowed(ctx["reg"])
    need = focus.blender_waiting(ctx["reg"])   # Blender work only (REV-ROLES defect 9)
    # Render policy (H143): a final render that may not run now (unlocked
    # unit, or locked but the final queue not released) is never idle-slot
    # work; FINALPOLICY names it instead.
    need = [j for j in need if not render_policy.held_by_policy(j, ctx["reg"])]
    if not need:
        return []
    ids = ", ".join(j["id"] for j in need[:4])
    return [finding("CONSTRAINT", f"no Blender process while {len(need)} in-focus Blender jobs wait: {ids}",
                    f"DO NOW: Ravi admit the next proven Blender session or render on the focus unit ({ids}). Done when a blender process is running.",
                    subject="")]


def r_dailies(ctx):
    """Dailies: Hadi sees something new at least hourly while work runs.
    The finding names the live preview job, its trigger state and ETA
    (focus.preview_state, SYS-DAILIES-TRIGGER): trigger unmet, a running
    daily, or a scheduled daily behind a live dependency chain
    (SYS-AUDITOR-DAILIES-RULE) is a note -- the age is information, no
    launch order (an old stretch sent as new would be a fake preview);
    no daily job, a broken/stalled chain, a met trigger, a held daily
    with no structured trigger, a malformed trigger, or a ready daily
    nobody launched is the binding order."""
    items = (ctx["dailies"] or {}).get("items", [])
    # t arrives as epoch float (older items) or ISO string (live item
    # appended 2026-12-26 00:54 crashed max() str-vs-float, auditor
    # 01:08): parse both shapes, never compare raw.
    ts = [_told_epoch(x.get("t")) or _told_epoch(x.get("when"))
          for x in items if isinstance(x, dict)]
    ts = [t for t in ts if t]
    working = any(j.get("status") == "running" for j in ctx["reg"].get("jobs", []))
    if not working:
        return []
    last = max(ts) if ts else None
    age = (ctx["now"] - last) / 60 if last else None
    if age is None or age > DAILIES_MAX_MIN:
        pv = focus.preview_state(ctx["reg"], ctx.get("render"), ctx["now"])
        sev = "note" if pv["state"] in ("unmet", "running",
                                        "waiting_deps") else "drift"
        return [finding("DAILIES",
                        f"last watchable thing {'never' if age is None else f'{age:.0f} min ago'}; {pv['evidence']}",
                        pv["order"], severity=sev, subject="")]
    return []


ESTIMATE_RUNS = 2   # consecutive runs beyond the slack before a correction is ordered


def _norm_word(v):
    return v.strip().lower() if isinstance(v, str) else None


def _job_name(v):
    return v.strip() if isinstance(v, str) and v.strip() else None


def _finite_epoch(v):
    """Epoch seconds or None: bool, non-finite, non-positive and absurd
    (past year 2100, where clock() would overflow) values never judge."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        f = float(v)
    except OverflowError:
        return None
    return f if math.isfinite(f) and 0 < f < 4102444800 else None


def _told_epoch(v):
    """told_finish as epoch seconds or None (SYS-ESTIMATE-DONE-PROMISE-2):
    only a string goes through parse_t (ISO forms); every other shape --
    bool, int, float, list, dict, None -- goes straight to _finite_epoch,
    whose guarded conversion refuses a huge int (10**400 from a malformed
    promises.json) by returning None. parse_t float-converts a numeric
    input unguarded, so routing told_finish through it raised OverflowError
    unnamed before _finite_epoch ever saw the value."""
    return _finite_epoch(parse_t(v)) if isinstance(v, str) else _finite_epoch(v)


def _safe_label(v, limit=200):
    """A promise id/what as a short string that never raises: str() of an
    int past Python's digit limit (10**5000) raises ValueError, so a huge
    int label is named by size, and a container label by type and length,
    never repr'd. A normal string label is returned unchanged."""
    if isinstance(v, str):
        r = v
    elif isinstance(v, bool) or v is None or isinstance(v, float):
        r = repr(v)
    elif isinstance(v, int):
        r = str(v) if abs(v) < 10 ** 18 else (
            f"<int, {v.bit_length()} bits{', negative' if v < 0 else ''}>")
    else:
        try:
            r = f"<{type(v).__name__} len={len(v)}>"
        except TypeError:
            r = f"<{type(v).__name__}>"
    return r if len(r) <= limit else r[:limit - 1] + "\u2026"


def _safe_repr(v, limit=120):
    """repr() for a finding message, huge-int/container safe (see
    _safe_label): a normal string keeps its quoted repr, truncated."""
    r = repr(v) if isinstance(v, str) else _safe_label(v, limit)
    return r if len(r) <= limit else r[:limit - 1] + "\u2026"


ESTIMATE_TRACKS = ("render", "render-pass-a")


def _tracks_norm(v):
    """tracks spelling normalised: case, padding and _/space separators
    read as the canonical hyphen form; non-strings normalise to None."""
    return re.sub(r"[\s_]+", "-", v.strip().lower()) if isinstance(v, str) else None


def _estimate_tracks(p):
    """Which render finish an estimate tracks: "render" (the full
    render) or "render-pass-a" (the odd-frame preview pass of the
    two-pass standard), else None. SYS-PREVIEW-ESTIMATE-PASS: the
    Unit 2 preview estimate (told 16:15) carried tracks=render, so it
    was judged against the full finish (~18:00) and a false correction
    order was coming; the pass an estimate names decides the finish
    it is compared with (_estimate_meas)."""
    t = _tracks_norm(p.get("tracks")) if isinstance(p, dict) else None
    return t if t in ESTIMATE_TRACKS else None


def _estimate_open(p):
    """The one "is this an open estimate" test (SYS-DRAFT-POLICY-2): kind
    estimate and status exactly open after normalising. Every other status
    (done, closed, superseded, cancelled, unknown) is history. Shared by
    ESTIMATE and FINALPOLICY ESTOPEN so the two can never disagree."""
    return (isinstance(p, dict)
            and _norm_word(p.get("kind")) == "estimate"
            and _norm_word(p.get("status")) == "open")


def _estimate_candidate(p):
    """An open estimate this rule speaks about: a known tracks value, or
    an unknown render-* spelling (named, never silently unjudged -- a
    typo'd pass name would otherwise never be compared with anything).
    Other tracks values (dashboard, preview, None) are not render
    estimates and stay silent, as before."""
    if not _estimate_open(p):
        return False
    t = _tracks_norm(p.get("tracks"))
    return t in ESTIMATE_TRACKS or (t is not None and t.startswith("render"))


def _estimate_judged(p, target_job):
    """SYS-ESTIMATE-DONE-PROMISE: an estimate is judged against the live
    render only while it is OPEN and bound to that render's job
    (render["job"], from roles/render-target.json via renderstat.progress).
    A done/closed estimate is history, and an estimate naming another job
    tracks another render; comparing either with the live rate ordered a
    false correction twice on E-0155-U1RENDER (13:50 and 14:10 EST,
    Dec 25 2026, Unit 1 delivered 04:50 while Unit 2 rendered)."""
    return (_estimate_open(p)
            and _estimate_tracks(p) is not None
            and target_job is not None
            and _job_name(p.get("job")) == target_job)


def _pass_a_meas(render, now=None):
    """(epoch, complete) for pass A (odd frames) from renderstat parity,
    or (None, False) when the parity evidence is missing/invalid.
    Incomplete: last frame time + rate x odd frames left, the rate
    being the recent pace while a level shift lasts (the same basis
    finish_effective uses for the full render), else the whole-run
    mean. Complete: the last odd frame's own time (odd_last_t) or None
    when it is missing/invalid, never last_frame_t -- pass B frames keep landing after pass A finishes,
    so the newest frame would read pass A later every poll and order
    a false correction. Every consumed number is finite/range checked
    (focus._render_numbers/_finite_num): inf/nan/bool/fractional/
    over-range parity is unproven, never an ETA and never a crash."""
    total, odd, _even, _done = focus._render_numbers(render)
    if total is None or odd is None:
        return None, False
    want = (total + 1) // 2
    if odd >= want:
        # never last_frame_t: once pass B runs it moves every poll, so a
        # missing/invalid odd_last_t would judge the preview later each
        # run and advance a false streak (REV-SYS-PREVIEW-ESTIMATE-PASS).
        # Unproven completion time = no measurement: silent, no streak.
        return _finite_epoch(render.get("odd_last_t")), True
    rate = None
    if render.get("level_shift"):
        rate = focus._finite_num(render.get("recent_s_per_frame"))
    if rate is None:
        rate = focus._finite_num(render.get("s_per_frame"))
    if rate is None or rate <= 0:
        return None, False
    base = _finite_epoch(render.get("last_frame_t"))
    if base is None:
        base = _finite_epoch(now)
    if base is None:
        return None, False
    return _finite_epoch(base + rate * (want - odd)), False


def _estimate_meas(p, render, now=None):
    """(meas_epoch, basis, lo, hi): the finish an estimate is judged
    against, by its tracks value -- one predicate for drift ESTIMATE
    and the render wrangler, so the two never disagree. Full render:
    finish_effective (recent projection while a level shift lasts),
    falling back to finish only when finish_effective is absent; a
    present-but-invalid finish_effective suppresses, never falls back.
    Pass A: _pass_a_meas parity ETA/finish, no lo-hi range."""
    r = render if isinstance(render, dict) else {}
    if _estimate_tracks(p) == "render-pass-a":
        meas, complete = _pass_a_meas(r, now)
        basis = ("pass-A (odd frames) finish" if complete
                 else "pass-A (odd frames) ETA")
        return meas, basis, None, None
    meas_raw = r.get("finish_effective")
    if meas_raw is None:
        meas_raw = r.get("finish")
    basis = ("recent-rate finish (level shift)" if r.get("level_shift")
             else "whole-run finish")
    return (_finite_epoch(meas_raw), basis,
            _finite_epoch(r.get("finish_lo")),
            _finite_epoch(r.get("finish_hi")))


def r_estimate(ctx):
    """A finish told to Hadi is corrected only when the whole-run-mean finish
    differs by >15 min on ESTIMATE_RUNS consecutive runs (hysteresis,
    REV-DASH-V2 S1). The streak lives in drift-state.json `estimate_off`; it is
    advanced only by commit_state (the standards-auditor role). Only open
    estimates bound to the live render target's job are judged
    (_estimate_judged), each against the finish its tracks value names
    (_estimate_meas: render = full finish, render-pass-a = odd-frame
    pass-A ETA); an open render estimate naming no job, an unknown
    render-* tracks spelling, or a live render naming no job, is named
    instead of silently never judged."""
    out = []
    r = ctx.get("render")
    r = r if isinstance(r, dict) else {}
    target_job = _job_name(r.get("job"))
    state = ctx.get("state")
    streak = state.get("estimate_off") if isinstance(state, dict) else None
    streak = streak if isinstance(streak, dict) else {}
    nxt = ctx.setdefault("_next", {}).setdefault("estimate_off", {})
    promises = ctx.get("promises")
    items = promises.get("items") if isinstance(promises, dict) else None
    if not isinstance(items, list):
        return [finding("ESTIMATE", "promises.json items is not a list; render estimates cannot be judged",
                        "DO NOW: Ravi fix promises.json so items is a list of promise objects. "
                        "Done when drift ESTIMATE judges the open render estimates.",
                        subject="promises.json")]
    for i, p in enumerate(items):
        if not isinstance(p, dict):
            out.append(finding("ESTIMATE", f"promises.json items[{i}] is not an object; it cannot be judged",
                               "DO NOW: Ravi fix promises.json so every items entry is a promise object. "
                               "Done when drift ESTIMATE judges the open render estimates.",
                               subject="promises.json"))
            continue
        if not _estimate_candidate(p):
            continue   # promise, done/closed estimate, or not render-tracked: not judged here
        pid = _safe_label(p.get("id") or p.get("what") or "unnamed estimate")
        if _estimate_tracks(p) is None:
            out.append(finding("ESTIMATE", f"open render estimate {pid} tracks {_safe_repr(p.get('tracks'))} is not a known render pass; it cannot be judged",
                               f"DO NOW: Ravi set tracks on {pid} in promises.json to render or render-pass-a. "
                               "Done when the estimate tracks a known render pass.",
                               subject=pid))
            continue
        if _job_name(p.get("job")) is None:
            out.append(finding("ESTIMATE", f"open render estimate {pid} names no job; it cannot be bound to the live render",
                               f"DO NOW: Ravi set job on {pid} in promises.json to the render job it tracks. "
                               "Done when the estimate names its render job.",
                               subject=pid))
            continue
        if target_job is None:
            out.append(finding("ESTIMATE", f"open render estimate {pid} cannot be judged: the live render target names no job",
                               "DO NOW: Ravi set job in roles/render-target.json to the running render job. "
                               "Done when the render target names its job.",
                               subject=pid))
            continue
        if not _estimate_judged(p, target_job):
            continue   # bound to another render job: judged when that render is the target
        if render_policy.estimate_frozen(target_job, ctx.get("reg")):
            continue   # final queued/stopped by policy: not late, FINALPOLICY ESTOPEN names it
        told_raw = p.get("told_finish")
        told = _told_epoch(told_raw)
        if told is None:
            # Live shape Dec 25 14:10: told_finish "~16:15 EST (estimate),
            # told 13:43" is prose, so the open bound estimate was silently
            # never judged. Name it; the ISO time belongs in told_finish.
            out.append(finding("ESTIMATE", f"open render estimate {pid} told_finish {_safe_repr(told_raw)} is not a parseable time; drift cannot be judged",
                               f"DO NOW: Ravi write {pid} told_finish in promises.json as an ISO time. "
                               "Done when told_finish parses and drift ESTIMATE judges it.",
                               subject=pid))
            continue
        # Pass-A streaks key apart from full-render streaks: correcting
        # tracks render -> render-pass-a starts a fresh streak, never
        # inherits the false full-finish comparison's count. The full
        # key shape is unchanged, so live streak state carries over.
        tracks = _estimate_tracks(p)
        key = (f"{pid}@pass-a@{_safe_label(told_raw)}" if tracks == "render-pass-a"
               else f"{pid}@{_safe_label(told_raw)}")
        meas, basis, lo, hi = _estimate_meas(p, r, ctx.get("now"))
        if told and meas and abs(meas - told) / 60 > ESTIMATE_SLACK_MIN:
            prev = streak.get(key, 0)
            # a streak is a run count: anything past a plausible count is
            # malformed state and resets like a wrong-type streak (and a
            # huge int would crash formatting n in the finding)
            prev = prev if isinstance(prev, int) and not isinstance(prev, bool) and 0 <= prev <= 10 ** 6 else 0
            n = prev + 1
            nxt[key] = n
            if n >= ESTIMATE_RUNS:
                rng = f" (range {clock(lo)}-{clock(hi)})" if lo and hi else ""
                out.append(finding("ESTIMATE", f"told Hadi {_safe_label(p.get('what'))} ~{clock(told)}; {basis} ~{clock(meas)}{rng}, {n} runs in a row",
                                   f"DO NOW: Ravi tell Hadi the corrected time (~{clock(meas)}, estimate) with a voice note and update told_finish in promises.json. Done when the chat shows the correction.",
                                   subject=pid))
        else:
            nxt[key] = 0
    return out


def r_promises(ctx):
    """Comprehensive gaps: a promise to Hadi past its due time and still open is DEBT."""
    out = []
    for p in (ctx["promises"] or {}).get("items", []):
        if p.get("kind") == "estimate" or p.get("status") in (
                "done", "closed", "superseded", "cancelled"):
            # superseded/cancelled are closed too (constraint_panel.headline
            # already reads them so); P-1827-U3-TONIGHT superseded 00:18
            # Dec 26 fired PROMISE recurring x3 until 01:08 (OPS-AUDITOR-0108)
            continue
        due = parse_t(p.get("due"))
        if due and ctx["now"] > due:
            out.append(finding("PROMISE", f"promised {clock(parse_t(p.get('t')))}: \"{p.get('what')}\" due {clock(due)}, still open",
                               f"DO NOW: Ravi deliver \"{p.get('what')}\" or tell Hadi the new time with a voice note. Done when promises.json marks it done with chat evidence.",
                               severity="debt", subject=str(p.get("id") or p.get("what"))))
    return out


LIVE = ("running", "scheduled", "waiting_blender_admission")


def parse_ledger(text):
    rows = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|([^|]*)\|([^|]*)\|\s*([^|]*?)\s*\|(.*)\|\s*$", line)
        if m:
            rows.append({"n": int(m.group(1)), "asked": m.group(2).strip(), "ask": m.group(3).strip(),
                         "status": m.group(4).strip(), "evidence": m.group(5).strip()})
    return rows


def r_ledger(ctx):
    """Comprehensive gaps (H130): every open asks-ledger row back to Dec 22 is rechecked
    every run against the register. An open row whose linked jobs are all finished is
    STALE (close it with evidence or open the missing job); an open row with no live or
    held job and no Hadi wait is DEBT."""
    jobs = ctx["reg"].get("jobs", [])
    byreq = {}
    for j in jobs:
        for r in _list(j.get("request")) + _list(j.get("requests")):
            byreq.setdefault(r, []).append(j)
    ids = {j.get("id"): j for j in jobs}
    by_rid = {r.get("id"): r for r in ctx["reg"].get("requests", []) if isinstance(r, dict)}
    stale, debt, broken = [], [], []
    for row in ctx["ledger"]:
        st = row["status"].lower()
        if st not in ("running", "scheduled"):
            continue
        ev = row["evidence"] + " " + row["ask"]
        linked = []
        for h in sorted(set(re.findall(r"\bH\d{2,3}\b", ev))):
            # same duplicate_of rule as dashboard.request_rows: a valid
            # duplicate's work lives under the request it resolves to; a
            # broken marker keeps the cited id and is named below
            wid, prob = request_dup.resolve_request(h, by_rid)
            linked += byreq.get(wid, [])
            if prob:
                broken.append(f"row {row['n']} {h}: {prob}")
        for tok in set(re.findall(r"\b[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\b", ev)):
            if tok in ids:
                linked.append(ids[tok])
        if any(j.get("status") in LIVE for j in linked):
            continue
        if any(focus.held(j) for j in linked):
            continue  # parked at its unit's turn: live, shown as held
        (stale if linked else debt).append(row["n"])
    out = []
    if stale:
        out.append(finding("LEDGER", f"{len(stale)} open asks whose jobs are all finished: rows {', '.join(map(str, stale[:12]))}{' …' if len(stale) > 12 else ''}",
                           "DO NOW: Ravi recheck those ledger rows: mark done with delivery evidence, or register the missing job. Done when no open row has only finished jobs.",
                           subject="stale"))
    if broken:
        out.append(finding("LEDGER", f"{len(broken)} open asks cite a broken duplicate marker: {'; '.join(broken[:6])}{' …' if len(broken) > 6 else ''}",
                           "DO NOW: Ravi fix each named request's duplicate_of in jobs.json to name the existing request it duplicates, or remove the marker and define its jobs. Done when drift_check names no broken duplicate marker.",
                           subject="duplicate"))
    if debt:
        out.append(finding("LEDGER", f"{len(debt)} open asks with no job: rows {', '.join(map(str, debt[:12]))}{' …' if len(debt) > 12 else ''}",
                           "DO NOW: Ravi register a job (or a held job with its unit turn) for each row and write its id in the ledger. Done when every open row names a live or held job.",
                           severity="debt", subject="debt"))
    return out


def r_vocab(ctx):
    out = []
    for j in ctx["reg"].get("jobs", []):
        s = j.get("status")
        if s not in STATUSES:
            out.append(finding("VOCAB", f"{j.get('id')} status '{s}'",
                               f"DO NOW: Ravi set {j.get('id')} to one status from the fixed list through jobsdb. Done when jobsdb check passes."))
        elif s == "held":
            # One predicate with jobsdb.validate (SYS-DEAD-WORKER-HELD-
            # STATE): missing/whitespace/short/non-text/disagreeing hold
            # reasons are named here too, for a register written before
            # the write edge refused them.
            for prob in focus.hold_reason_problems(j):
                out.append(finding("VOCAB", f"{j.get('id')}: {prob}",
                                   f"DO NOW: Ravi write {j.get('id')}'s hold reason naming the live blocker through jobsdb. Done when it names one."))
    return out


def r_dead_worker(ctx):
    """A running job whose worker is finished is named in the same run
    (SYS-DEAD-WORKER-HELD-STATE, Dec 26 2026: DAILY-U3-C5 and U3-GEN-C6
    read running with finished/blocked workers, WIP inflated, the
    dailies chain read live while Blender sat idle, and no diagnosis
    named either). Evidence is workers.json, rewritten from the live
    agent list each dashboard run; focus.dead_worker_jobs is the one
    predicate, shared with dashboard.jobs_diag. No workers evidence in
    ctx (file absent) is silent -- absence is not a death; a present
    but malformed container is named, never read as an empty list."""
    raw = ctx.get("workers")
    if raw is None:
        return []
    if isinstance(raw, dict) and isinstance(raw.get("workers"), list):
        workers = raw["workers"]
    elif isinstance(raw, list):
        workers = raw
    else:
        return [finding("DEADWORKER",
                        "workers.json is malformed (no workers list); "
                        "running jobs cannot be judged against live workers",
                        "DO NOW: Ravi rewrite workers.json from the live agent list. Done when it carries a workers list.",
                        subject="workers.json")]
    out = []
    for j, w in focus.dead_worker_jobs(ctx["reg"], workers):
        out.append(finding(
            "DEADWORKER",
            f"{j['id']} reads running but its worker {w['id']} is "
            f"{w['status']} in workers.json",
            f"DO NOW: Ravi set {j['id']}'s status in jobs.json from its "
            f"worker's real state (code-done, held with the live blocker "
            f"named, or relaunched on a live worker). Done when no running "
            f"job names a finished worker.",
            subject=j["id"]))
    return out


# Contradiction patterns from CONSISTENCY-AUDIT-20261225: a line matching `pat`
# is drift unless the same line also matches `ok` (the reconciling qualifier).
CONTRA = [
    ("STREAMCOPY", r"stream[- ]copy (the )?untouched", r"BT\.?709|tagged|classify", "stream-copy only tagged BT.709 files"),
    ("JOBQUEUE", r"read .*job-queue\.md", r"retired|not read|dead", "job-queue.md is retired"),
    ("LIGHTRENDER", r"use the `?light`? renderer|render with `?light`?", r"supersed", "one production method: full Cycles"),
    ("FASTCOMP", r"fast compositor (is|stays) (fine|allowed|ok)", r"supersed", "one production method: full Cycles"),
    ("WHOLEUNIT", r"whole-unit rebuild(s)? (is|are) never the default", r"scene-from-code|spec edit|01:55|regenerat", "Hadi's 01:55 yes: spec edit + regenerate + compare"),
    ("MIN3", r"(at least|minimum) (three|3) workers.{0,40}(whenever|while|when) (any )?parallel", r"WIP|cap|current[- ]unit|focus|independent", "Hadi's 01:55 yes: min three only with >=3 independent focus jobs, cap 6"),
    ("UNSUREOK", r"verdict.*(right|shortcut).*or unsure|mark (it )?unsure", r"never|not allowed|no unsure", "never unsure"),
]
TEXT_FILES = ["~/SOUL.md", "~/AGENTS.md", "~/IDENTITY.md", "~/workspace/custom-skills/*/SKILL.md"]


def r_contra(ctx):
    out = []
    for path, text in ctx["texts"].items():
        for i, line in enumerate(text.splitlines(), 1):
            for name, pat, ok, rule in CONTRA:
                if re.search(pat, line, re.I) and not re.search(ok, line, re.I):
                    out.append(finding("CONTRA", f"{os.path.basename(os.path.dirname(path)) if path.endswith('SKILL.md') else os.path.basename(path)}:{i} {name}: \"{line.strip()[:70]}\"",
                                       f"DO NOW: Ravi reword {path}:{i} to match the current rule ({rule}). Done when drift_check shows no CONTRA {name} there."))
    return out


MIX_VIDEO, MIX_SYSTEM = 3, 2   # Hadi 02:11-02:13 (H132)


def _throughput_verdict(ctx):
    v = ctx.get("throughput")
    if v is None:
        try:
            lines = [l for l in open(os.path.join(HERE, "throughput.jsonl")) if l.strip()]
            v = json.loads(lines[-1]) if lines else {}
        except (OSError, ValueError):
            v = {}
    return v or {}


def _live_reg(ctx):
    """SYS-MIX-STALE: the register MIX judges. With ctx["reg_path"] (wired by
    context(), the auditor/dashboard path) the file is re-read at finding
    time, so a lane refilled after the snapshot was loaded never reads as a
    stale shortfall (Dec 25 15:29/15:50: MIX repeat x2/x3 while 2 system
    jobs ran) and a lane emptied after the snapshot never reads as full.
    An unreadable or wrong-shape live register refuses by name -- it must
    never default to empty lanes and order launches. Without reg_path
    (hermetic fixtures) ctx["reg"] is the register, unchanged."""
    path = ctx.get("reg_path")
    if not path:
        return ctx["reg"]
    try:
        with open(path) as f:
            reg = json.load(f)
    except (OSError, ValueError) as e:
        raise ValueError(f"live register unreadable at {path}: {e}") from e
    if not isinstance(reg, dict) or not isinstance(reg.get("jobs"), list) \
            or not all(isinstance(j, dict) for j in reg["jobs"]):
        raise ValueError(f"live register wrong shape at {path}: "
                         "expected an object with a jobs list of job objects")
    return reg


def _traced_problem(ctx, reg=None):
    """Top problem in roles/process-review.json that carries evidence and has no
    live job yet; None when nothing traced exists."""
    pr = ctx.get("process_review")
    if pr is None:
        pr = _load(os.path.join(HERE, "roles", "process-review.json"), {})
    live = {j.get("id") for j in (reg if reg is not None else ctx["reg"]).get("jobs", [])
            if j.get("status") in ("running", "scheduled", "code-done")}
    for p in (pr or {}).get("problems", []) or []:
        if p.get("problem") and p.get("evidence") and not (p.get("job") in live):
            return p
    return None


def r_mix(ctx):
    """Hadi 02:11-02:13 (H132): at least 3 video jobs and 2 system jobs run at
    once. Hadi 14:51 Dec 25 (two lanes, never traded): the lanes are
    independent; no throughput verdict ever cuts the system lane, and a video
    lane with nothing ready is an order to decompose code-only video jobs
    (review gate respected), never a "no real video job" excuse.
    SYS-MIX-STALE: judged on the live register re-read at finding time
    (_live_reg), never the snapshot the auditor loaded."""
    reg = _live_reg(ctx)
    run = _running(reg)
    vid = [j for j in run if focus.job_kind(j, reg) == "video"]
    sysj = [j for j in run if focus.job_kind(j, reg) == "system"]
    ready = focus.ready_jobs(reg, ctx.get("render"))
    # Review gate (REV-WIP-STAGES-LIVE-2): ready lists pass gated_ready, so
    # at REVIEW_CAP or more awaiting review only reviews are ordered; a
    # shortfall with no ready review is a note, never a build order.
    n_rev = focus.awaiting_review_count(reg)
    rv_all = [j for j in ready if focus.job_kind(j, reg) == "video"]
    rs_all = [j for j in ready if focus.job_kind(j, reg) == "system"]
    # Constraint-chain jobs first (SYS-DAILY-FEEDS-CONSTRAINT): a ready
    # chunk input feeding an open daily/draft is named before other
    # ready jobs in its lane, never behind register order.
    rv = focus.constraint_first(focus.gated_ready(rv_all, n_rev, reg),
                                reg.get("jobs", []))
    rs = focus.constraint_first(focus.gated_ready(rs_all, n_rev, reg),
                                reg.get("jobs", []))
    # Two lanes (Hadi, Dec 25, 2026 14:51): no throughput verdict trades one
    # lane for the other; MIX never reads the throughput verdict.
    out = []
    if len(vid) < MIX_VIDEO:
        if rv:
            ids = ", ".join(j["id"] for j in rv[:MIX_VIDEO - len(vid)])
            out.append(finding("MIX", f"{len(vid)} video jobs running (minimum {MIX_VIDEO}); ready video: {ids}",
                               f"DO NOW: Ravi launch the ready video jobs ({ids}), render-feeding first. Done when {MIX_VIDEO} video jobs run or no ready video job remains.",
                               subject="video"))
        elif rv_all:
            out.append(finding("MIX", f"{len(vid)} video jobs running (minimum {MIX_VIDEO}); review column full "
                                      f"({n_rev}/{focus.REVIEW_CAP} awaiting review), ready video jobs are builds",
                               "No action required: reviews launch before any new build while the review column is full.",
                               severity="note", subject="video"))
        else:
            blk = [j["id"] for j in reg.get("jobs", []) if j.get("status") == "waiting_blender_admission"
                   and focus.in_focus(j, focus.focus_units(reg))]
            why = ("video chain blocked on the Blender slot: " + ", ".join(blk[:4])) if blk else "no ready video job in focus"
            # Hadi 14:51 Dec 25 (two lanes): "no real video job" is a decomposition
            # failure, never an excuse. New builds still respect the review gate.
            if focus.review_gate_binds(n_rev):
                out.append(finding("MIX", f"{len(vid)} video jobs running (minimum {MIX_VIDEO}); none ready ({why}); review column full "
                                          f"({n_rev}/{focus.REVIEW_CAP} awaiting review)",
                                   "No action required: reviews launch before any new build while the review column is full.",
                                   severity="note", subject="video"))
            else:
                out.append(finding("MIX", f"{len(vid)} video jobs running (minimum {MIX_VIDEO}); none ready ({why})",
                                   f"DO NOW: Ravi split the next unit or the next delivery into code-only video jobs (research, spec patterns, kit staging, assembly dry runs) and launch them. Done when {MIX_VIDEO} video jobs run.",
                                   subject="video"))
    if len(sysj) < MIX_SYSTEM:
        if rs:
            ids = ", ".join(j["id"] for j in rs[:MIX_SYSTEM - len(sysj)])
            out.append(finding("MIX", f"{len(sysj)} system jobs running (minimum {MIX_SYSTEM}); ready system: {ids}",
                               f"DO NOW: Ravi launch the ready system jobs ({ids}). Done when {MIX_SYSTEM} system jobs run.",
                               subject="system"))
        elif rs_all or focus.review_gate_binds(n_rev):
            # Ready system builds gated out (review column full, or claim-proof
            # gate SYS-REWORK-GATE), or a traced-problem job would be a new
            # build into a full review column: note, no launch order.
            if rs_all and not focus.review_gate_binds(n_rev):
                out.append(finding("MIX", f"{len(sysj)} system jobs running (minimum {MIX_SYSTEM}); "
                                          "ready system jobs lack complete claim_proof",
                                   "No action required: complete the claim_proof entry named by HYGIENE first.",
                                   severity="note", subject="system"))
            else:
                out.append(finding("MIX", f"{len(sysj)} system jobs running (minimum {MIX_SYSTEM}); review column full "
                                          f"({n_rev}/{focus.REVIEW_CAP} awaiting review)",
                                   "No action required: reviews launch before any new build while the review column is full.",
                                   severity="note", subject="system"))
        else:
            top = _traced_problem(ctx, reg)
            if top:
                out.append(finding("MIX", f"{len(sysj)} system jobs running (minimum {MIX_SYSTEM}); none ready; traced problem: {top['problem'][:70]}",
                                   f"DO NOW: Ravi register and launch one system job for \"{top['problem'][:70]}\" (evidence: {str(top.get('evidence'))[:60]}). Done when 2 system jobs run.",
                                   subject="system"))
            else:   # REV-ROLES defect 11: never order system busywork
                out.append(finding("MIX", f"{len(sysj)} system jobs running (minimum {MIX_SYSTEM}); none ready and no traced problem in process-review.json",
                                   "No action required: no revealed process problem to work on; do not invent system busywork.",
                                   severity="note", subject="system"))
    return out


def r_redo_chain(ctx):
    """SYS-REDO-CHAIN-CAP (process review Dec 25 05:39), tightened
    SYS-REDO-THIRD-PATCH-REFUSE (Dec 26 09:41): change 4 -- two rejected
    rounds on one job-id base stop the chain; Ravi redesigns to remove
    the cause, never a third patch round, and the next entry itself
    carries the rescope/redesign decision. Predicate and boundary in
    redo_chain.py, shared with the jobsdb registration/launch guard;
    chains under two shortcuts never fire, and neither do chains closed
    in the register (latest right-way, superseded_by a done right-way
    successor incl. -REDESIGN/new-base redesign, or a recorded decision
    with the latest round superseded; SYS-REDO-THIRD-PATCH-REFUSE-2)."""
    import redo_chain
    out = []
    for base, st in sorted(redo_chain.capped_chains(ctx["reg"].get("jobs", [])).items()):
        latest = st["latest"]
        out.append(finding(
            "REDOCHAIN",
            f"{base} chain has {st['n_shortcut']} shortcut verdicts "
            f"({', '.join(st['shortcuts'])}), no rescope/redesign decision "
            f"on latest {latest['id']} ({latest.get('status')})",
            f"DO NOW: Ravi stop the {base} redo chain -- no third patch round; "
            f"redesign to remove the cause and carry rescope_decision or "
            f"redesign_decision naming the removed cause on the next {base} "
            f"entry itself through jobsdb before registering or launching it "
            f"(or record the closure decision on {latest['id']} if the chain "
            f"is abandoned). Done when the decision is recorded on that entry "
            f"(or the chain closes right-way) and drift shows no REDOCHAIN {base}.",
            subject=base))
    return out


# A state marker, not the word in prose. Finite marker list
# (SYS-FOCUS-ADVANCE-2): opener "( [ { : ; — – -" + optional aux/adverb
# ("is", "still", "currently", "now", "is still/currently/now") + "running"
# + closer (", ) ] } : ; . ! ?", entry end, "now", "since ..."); plus the
# bare named form "JOB is [still/currently/now] running" (checked in
# _slot_stale against the named job). Bare "JOB running" prose is outside
# the list. Negated forms (not / no longer / never / was / isn't / is not /
# not yet, with aux either side) and future notes ("running after /
# tomorrow / next") are stripped first and never fire.
_RUNNING_MARKER = re.compile(
    r"(?:\(\s*|\[\s*|\{\s*|[:;]\s*|[—–]\s*|-\s+)"
    r"(?:is\s+)?(?:still\s+|currently\s+|now\s+)?running"
    r"(?:\s*[,)\]}:;.!?]|\s*$|\s+(?:now|since)\b)", re.I)
_NEGATED_RUNNING = re.compile(
    r"\b(?:isn't|is\s+not|was|never|no\s+longer|not(?:\s+yet)?|"
    r"still\s+not|currently\s+not|now\s+not)\s+(?:yet\s+)?"
    r"(?:still\s+|currently\s+|now\s+)?running\b", re.I)
_FUTURE_RUNNING = re.compile(r"\brunning\s+(?:after|tomorrow|next)\b", re.I)


def _units_no_bool(v):
    """focus.parse_units with bools stripped at any nesting: bool is int,
    so [True] / [[True]] must never parse as U1 (REV-SYS-FOCUS-ADVANCE)."""
    if isinstance(v, bool):
        return set()
    if isinstance(v, (list, tuple, set)):
        out = set()
        for x in v:
            out |= _units_no_bool(x)
        return out
    if isinstance(v, dict):
        return set()
    return focus.parse_units(v)


def _locked_units(reg):
    """Locked unit set from deliverables.locked_units, every live shape:
    [{'unit': 1, 'name': 'Unit 1 GEN', ...}] (live) or ['U1'] (headline tests).
    A dict entry's unit wins; a missing or None unit falls back to name.
    Unit parsing is focus.parse_units, the one source; bools never parse.
    Malformed deliverables/locked shapes are silent, never raise."""
    out = set()
    d = reg.get("deliverables") if isinstance(reg, dict) else None
    locked = d.get("locked_units") if isinstance(d, dict) else None
    for e in locked if isinstance(locked, (list, tuple)) else [locked]:
        if isinstance(e, dict):
            v = e.get("unit")
            if v is None:
                v = e.get("name")
        else:
            v = e
        out |= _units_no_bool(v)
    return out


def _primary_focus_units(reg):
    """The focus unit itself (focus.unit), not allowed_units: the pipeline
    may allow the next unit while the focus unit renders, but a focus still
    naming a locked unit is stale even when allowed_units moved on."""
    f = reg.get("focus") if isinstance(reg, dict) else None
    v = f.get("unit") if isinstance(f, dict) else f
    return _units_no_bool(v)


def _slot_stale(reg):
    """Slot-order entries naming a job as running when it is not. An entry
    names its session first (live format 'RENDER-S1 (running, ...)',
    'U2-GEN-BUILD (includes ...)'), so the first register job id in the
    entry is the named job; later ids are notes. Entries naming no
    register job (kit/ci.py gate line) and done jobs named without a
    running marker are not stale. Negated/future markers never fire.
    Malformed jobs/slot shapes are silent, never raise."""
    if not isinstance(reg, dict):
        return []
    raw = reg.get("jobs")
    jobs = {j["id"]: j for j in raw if isinstance(j, dict)
            and isinstance(j.get("id"), str) and j["id"]} \
        if isinstance(raw, (list, tuple)) else {}
    order = reg.get("blender_slot_order") or []
    entries = order if isinstance(order, (list, tuple)) else [order]
    out = []
    for e in entries:
        if not isinstance(e, str):
            continue
        named = [(m.start(), jid) for jid in jobs
                 for m in [re.search(r"(?<![A-Za-z0-9-])" + re.escape(jid) + r"(?![A-Za-z0-9-])", e)] if m]
        if not named:
            continue
        jid = min(named)[1]
        text = _FUTURE_RUNNING.sub("", _NEGATED_RUNNING.sub("", e))
        bare = re.compile(
            r"(?<![A-Za-z0-9-])" + re.escape(jid) +
            r"\s+is\s+(?:still\s+|currently\s+|now\s+)?running"
            r"(?:\s*[,)\]}:;.!?]|\s*$|\s+(?:now|since)\b)", re.I)
        if not (_RUNNING_MARKER.search(text) or bare.search(text)):
            continue
        if jobs[jid].get("status") != "running":
            out.append((jid, jobs[jid].get("status"), e))
    return out


def r_focus_advance(ctx):
    """SYS-FOCUS-ADVANCE (process review Dec 25 05:39): focus and the slot
    order are register state that goes stale at a unit lock. Unit 1 locked
    05:16 and RENDER-S1 finished 04:26, yet at 05:39 focus.unit still read
    U1 and blender_slot_order[0] still read 'RENDER-S1 (running, ...)', so
    CONSTRAINT recurred 4 runs naming the idle slot without its upstream
    cause. One finding for both stale shapes, one register edit fixes both;
    choosing the next focus unit stays Ravi/Hadi's, never this rule's."""
    reg = ctx.get("reg") if isinstance(ctx, dict) else None
    stale_focus = sorted(_primary_focus_units(reg) & _locked_units(reg))
    stale_slot = _slot_stale(reg)
    if not stale_focus and not stale_slot:
        return []
    ev = []
    if stale_focus:
        ev.append(f"focus.unit names locked {', '.join(stale_focus)}")
    ev += [f"blender_slot_order names {jid} as running, status {st}: \"{e[:70]}\""
           for jid, st, e in stale_slot]
    return [finding("STALEFOCUS", "; ".join(ev),
                    "DO NOW: Ravi fix the stale focus and slot order in one register edit through jobsdb: "
                    "advance focus.unit off any locked unit and rewrite blender_slot_order so no entry "
                    "names a job that is not running as running. Done when drift shows no STALEFOCUS.",
                    subject="focus")]


# ---------- ADMIT: proven film never waits on check-code reviews ----------
# Evidence (SYS-ADMIT-RULE): GATE-U2-GEN shortcut fin 12:26, -2 12:32,
# -3 12:57 Dec 25; the proven Unit 2 film waited ~1.5 h (12:00-13:26)
# on check-code reviews while the Blender slot sat idle. Admission rule
# (Ravi 13:26): once the film is proven the render is admitted and
# check-code redos run alongside. This rule is the mechanical guard.
_SHA256 = re.compile(r"[0-9a-f]{64}")


def _sha256_hex(v):
    """Exact lowercase 64-hex sha256 as gate/compare/hexdigest write it;
    any other spelling is not proven (fail closed)."""
    return v if isinstance(v, str) and _SHA256.fullmatch(v) else None


def _admit_proven(admit, unit):
    """Blend sha256 when `admit` proves the focus unit's film, else None.

    Proven = gate proof result PASS and compare proof verdict PASS with
    n_fails exactly int 0 and fails empty, and the gate hash, the
    compare's gate_binding hash and the CURRENT blend file hash all the
    same 64-hex sha256. Any missing/malformed field or differing hash
    (stale proof: the blend changed after the gate ran) is not proven.
    Fail closed, never raise, on any shape."""
    if not isinstance(admit, dict):
        return None
    if admit.get("unit") != unit:
        return None
    gate, compare = admit.get("gate"), admit.get("compare")
    if not isinstance(gate, dict) or gate.get("result") != "PASS":
        return None
    if not isinstance(compare, dict) or compare.get("verdict") != "PASS":
        return None
    if type(compare.get("n_fails")) is not int or compare.get("n_fails") != 0:
        return None
    if compare.get("fails") != []:
        return None
    binding = compare.get("gate_binding")
    hashes = {_sha256_hex(gate.get("blend_sha256")),
              _sha256_hex(binding.get("blend_sha256")
                          if isinstance(binding, dict) else None),
              _sha256_hex(admit.get("blend_sha256"))}
    if None in hashes or len(hashes) != 1:
        return None
    return hashes.pop()


def _render_job_unit(j):
    """Unit set of a render job: its unit field, else the U<n> in its id
    (RENDER-U2). Empty when neither names one."""
    units = _units_no_bool(j.get("unit"))
    if units:
        return units
    m = re.search(r"(?<![A-Z0-9])U(\d+)(?![0-9])", str(j.get("id", "")).upper())
    return {f"U{int(m.group(1))}"} if m else set()


def r_admit(ctx):
    """ADMIT (SYS-ADMIT-RULE): the focus unit's film is proven
    (_admit_proven: live gate PASS + compare PASS bound to the current
    blend hash), its render job is open but not running, and no Blender
    process has held the slot for over ADMIT_IDLE_MIN minutes -> order
    the render admitted; check-code redos run alongside, never as a
    gate on admission. Silent when the render is running, a Blender
    process is live, the proof is missing/stale, the hash differs, the
    render job is done/held/absent, or the wait is still inside
    ADMIT_IDLE_MIN. The waiting clock starts at the proof time
    (admit.proven_at) or the first idle observation recorded in
    drift-state `admit_idle` (advanced by commit_state, like the
    estimate streak), whichever the state holds; it clears whenever the
    proven-and-waiting shape breaks."""
    if not isinstance(ctx, dict):
        return []
    nxt = ctx.setdefault("_next", {}).setdefault("admit_idle", {})
    reg = ctx.get("reg")
    if not isinstance(reg, dict):
        return []
    focus_units = _primary_focus_units(reg)
    if len(focus_units) != 1:
        return []
    unit = next(iter(focus_units))
    sha = _admit_proven(ctx.get("admit"), unit)
    if not sha or ctx.get("blender_live"):
        return []
    raw = reg.get("jobs")
    jobs = [j for j in raw if isinstance(j, dict)] \
        if isinstance(raw, (list, tuple)) else []
    renders = [j for j in jobs if _is_render_job(j)
               and _render_job_unit(j) == {unit} and isinstance(j.get("id"), str)]
    if any(_status(j) == "running" for j in renders):
        return []
    open_renders = sorted(
        (j for j in renders
         if _status(j) in ("scheduled", "waiting_blender_admission", "code-done")
         and not focus.held(j) and not render_policy.held_by_policy(j, reg)),
        key=lambda j: j["id"])
    if not open_renders:
        return []
    now = _finite_epoch(ctx.get("now"))
    if now is None:
        return []
    admit = ctx.get("admit") if isinstance(ctx.get("admit"), dict) else {}
    state = ctx.get("state")
    idle = state.get("admit_idle") if isinstance(state, dict) else None
    key = f"{unit}@{sha[:12]}"
    since = _finite_epoch(idle.get(key)) if isinstance(idle, dict) else None
    if since is None or since > now:
        since = _finite_epoch(admit.get("proven_at"))
    if since is None or since > now:
        since = now
    nxt[key] = since
    if now - since <= ADMIT_IDLE_MIN * 60:
        return []
    rid = open_renders[0]["id"]
    return [finding(
        "ADMIT",
        f"{unit} film proven (gate PASS + compare PASS, blend {sha[:12]}), "
        f"{rid} {_status(open_renders[0])} not running, Blender slot idle, "
        f"proven and waiting {(now - since) / 60:.0f} min",
        "DO NOW: Ravi admit the render; check-code redos run alongside. "
        "Done when the render's blender process is running.",
        subject=rid)]


def r_final_policy(ctx):
    """FINALPOLICY (SYS-DRAFT-POLICY, Hadi Dec 25 2026 15:29, H143): drafts
    until lock; final renders only for locked units, queued until all video
    work is done. render_policy.findings is the one predicate (finite rule
    list in its docstring); each code is one finding with a binding order."""
    if not isinstance(ctx, dict):
        return []
    out = []
    for code, subj, ev, order in render_policy.findings(
            ctx.get("reg"), ctx.get("render"), bool(ctx.get("blender_live")),
            ctx.get("promises")):
        out.append(finding("FINALPOLICY", f"{code}: {ev}", order, subject=f"{code}:{subj}"))
    return out


def _stale_hold_evidence(j, byid, allowed, reg, render=None, now=None):
    """Evidence string when held job j's named blocker has cleared, else
    None (SYS-STALE-HOLD-RELEASE, process review Dec 25 17:42: U3-DUMP
    stayed held 71 min after its only dep RENDER-U2 finished 16:15 and
    focus advanced to U3 16:31, blocking three scheduled U3 jobs while
    the Blender slot sat idle and MIX read none ready).

    Fires only when every mechanical blocker is gone: focus.held(j) (the
    one held predicate: status held, or scheduled/waiting carrying a hold
    reason), not final_queue (bool True only, render_policy convention),
    the job's units (focus.item_units, the one source) non-empty and
    inside allowed, every depends_on entry done/superseded (no deps at
    all also fires: the prose hold is then the only blocker, and the
    live U1-era holds on U3/U4 jobs are exactly that shape), and no
    unmet structured trigger. A trigger already met fires (the hold was
    the trigger and it fired); a malformed trigger fires by name (it can
    never read met, so the wait would sit silent forever); a depends_on
    entry naming no register job fires by name for the same reason.
    Silent: open dep, unit out of focus or touching an out-of-focus
    unit, unit none/unproven (fail closed, focus.py), final_queue,
    unmet trigger, no focus recorded, or a well-formed structured
    waiting-on-Hadi blocker (focus.waiting_on_hadi: who/since/delivered
    jobs already in front of Hadi, SYS-STALEHOLD-HADI-WAIT -- LOCK-U3
    waited on Hadi's watch with every dep done and this rule ordered it
    released unseen). A malformed waiting_on fires by name like a
    malformed trigger. Re-holding silences the finding only by naming
    the live blocker mechanically (depends_on job, structured
    trigger, structured waiting_on, or final_queue), never by prose
    alone."""
    if not isinstance(j, dict) or not isinstance(j.get("id"), str) or not j["id"]:
        return None
    if not isinstance(j.get("status"), (str, type(None))):
        return None   # malformed status: validate names it; never raise here
    if not allowed or not focus.held(j) or j.get("final_queue") is True:
        return None
    units = focus.item_units(j)
    if not units or not units <= allowed:
        return None
    deps = _dep_ids(j)
    missing = [d for d in deps if d not in byid or d == j["id"]]
    open_deps = [d for d in deps if d in byid and d != j["id"]
                 and _status(byid[d]) not in ("done", "superseded")]
    if open_deps:
        return None
    trig_note = ""
    if j.get("trigger") is not None:
        st = focus.trigger_state(j, reg, render, now)
        if st["state"] == "unmet":
            return None
        if st["state"] == "malformed":
            trig_note = f"; trigger malformed ({st['detail']})"
        elif st["state"] == "met":
            trig_note = f"; trigger {st['condition']} on {st['job']} met"
    if j.get("waiting_on") is not None:
        bad = focus.hadi_wait_problems(j, byid, _finite_epoch(now))
        if not bad:
            return None   # the live blocker is Hadi; named mechanically
        trig_note += f"; waiting_on malformed ({'; '.join(bad)})"
    hold = str(j.get("hold") or j.get("held_reason") or "").strip()
    dep_note = ("depends_on " + ", ".join(
        f"{d} {_status(byid[d])}" for d in deps if d in byid)
        if deps else "no depends_on")
    if missing:
        dep_note += "; depends_on can never clear (no other register job): " \
            + ", ".join(missing)
    return (f"{j['id']} held, unit {','.join(sorted(units))} in focus "
            f"{','.join(sorted(allowed))}, {dep_note}{trig_note}"
            + (f"; hold: \"{hold[:70]}\"" if hold else ""))


def r_stale_hold(ctx):
    """STALEHOLD (SYS-STALE-HOLD-RELEASE): a held job whose deps are all
    done/superseded and whose unit is in focus is released or re-held
    with a live mechanical blocker in the same edit; it never sits
    silently. Predicate and silent shapes: _stale_hold_evidence."""
    reg = ctx.get("reg") if isinstance(ctx, dict) else None
    if not isinstance(reg, dict):
        return []
    raw = reg.get("jobs")
    jobs = [j for j in raw if isinstance(j, dict)] \
        if isinstance(raw, (list, tuple)) else []
    byid = {j["id"]: j for j in jobs
            if isinstance(j.get("id"), str) and j["id"]}
    allowed = _allowed(reg)
    out = []
    for j in jobs:
        ev = _stale_hold_evidence(j, byid, allowed, reg,
                                  ctx.get("render"), ctx.get("now"))
        if ev:
            out.append(finding(
                "STALEHOLD", ev,
                f"DO NOW: Ravi release {j['id']} through jobsdb, or re-hold it "
                f"naming the live blocker as a depends_on job, a structured "
                f"trigger, a structured waiting_on Hadi blocker, or "
                f"final_queue. Done when {j['id']} is not held "
                f"with its blockers cleared, or drift shows no STALEHOLD "
                f"for {j['id']}.",
                subject=j["id"]))
    return out


def admit_context(reg):
    """Live proof inputs for r_admit: the focus unit's gate + compare
    proof JSON and the current blend file's sha256. Missing files load
    as None and the rule stays silent (proof missing). The blend path
    comes from the gate proof and must stay inside the project."""
    units = _primary_focus_units(reg) if isinstance(reg, dict) else set()
    if len(units) != 1:
        return {}
    unit = next(iter(units))
    n = int(unit[1:])
    base = os.path.join(renderstat.PROJ, f"unit{n}-build", "proof")
    gate_p = os.path.join(base, f"gate-u{n}-gen.json")
    compare_p = os.path.join(base, "gen-vs-fix1.json")
    gate, compare = _load(gate_p, None), _load(compare_p, None)
    current = None
    if isinstance(gate, dict) and isinstance(gate.get("blend"), str):
        p = os.path.normpath(os.path.join(renderstat.PROJ, gate["blend"]))
        if p.startswith(renderstat.PROJ + os.sep):
            try:
                with open(p, "rb") as fh:
                    current = hashlib.sha256(fh.read()).hexdigest()
            except OSError:
                current = None
    mtimes = []
    for p in (gate_p, compare_p):
        try:
            mtimes.append(os.path.getmtime(p))
        except OSError:
            pass
    return {"unit": unit, "gate": gate, "compare": compare,
            "blend_sha256": current,
            "proven_at": max(mtimes) if len(mtimes) == 2 else None}


RULES = [r_voice, r_focus, r_wip, r_hygiene, r_verdict, r_unsure, r_render_deps, r_overrun,
         r_constraint, r_admit, r_dailies, r_estimate, r_promises, r_ledger, r_vocab, r_contra, r_mix,
         r_redo_chain, r_focus_advance, r_final_policy, r_stale_hold, r_dead_worker]


# ---------- live context ----------
def render_progress(folder=RENDER_DIR, total=1356, now=None, window=None):
    """One number for every panel and rule: renderstat (done frame = assemble_u1
    test; whole-run mean with 10-90th pct range). REV-DASH-V2 S1."""
    import renderstat
    if folder == RENDER_DIR:
        return renderstat.progress()
    return renderstat.progress(dict(folder=folder, total=total))


def _read(p):
    try:
        return open(p).read()
    except OSError:
        return ""


def read_texts(patterns=TEXT_FILES):
    out = {}
    for pat in patterns:
        for p in glob.glob(os.path.expanduser(pat)):
            try:
                out[p] = open(p).read()
            except OSError:
                pass
    return out


def context(now=None):
    reg = _load("jobs.json", {"jobs": []})
    # workers.json evidence for r_dead_worker: absent file = no evidence
    # (silent); present but unparseable = malformed, named by the rule.
    workers = _load("workers.json", None)
    if workers is None and os.path.exists(os.path.join(HERE, "workers.json")):
        workers = {"malformed": True}
    # voice-outages.json evidence for r_voice: absent = no outage records
    # (replies fire as before); present but unparseable = named malformed.
    outages = _load("voice-outages.json", None)
    if outages is None and os.path.exists(os.path.join(HERE, "voice-outages.json")):
        outages = {"malformed": True}
    return {"reg": reg, "reg_path": os.path.join(HERE, "jobs.json"),
            "workers": workers,
            "voice_outages": outages,
            "admit": admit_context(reg), "chat": _load("chat-scan.json", []),
            "dailies": _load("dailies.json", {}), "promises": _load("promises.json", {}),
            "state": _load("drift-state.json", {}), "now": now or time.time(),
            "blender_live": blender_live(), "ledger": parse_ledger(_read(os.path.join(HERE, "asks-ledger.md"))), "render": render_progress(now=now), "texts": read_texts()}


def run(ctx):
    findings, per = [], {}
    for rule in RULES:
        try:
            f = rule(ctx)
        except Exception as e:  # a broken rule is itself a finding, never silent
            f = [finding("RULE-ERROR", f"{rule.__name__}: {e!r}",
                         f"DO NOW: Ravi fix {rule.__name__} in drift_check.py and rerun test_drift.py. Done when tests pass.")]
        per[rule.__name__] = len([x for x in f if x.get("severity") != "note"])
        findings += f
    res = {"t": ctx["now"], "rules": len(RULES), "rules_clean": sum(1 for v in per.values() if v == 0),
           "per_rule": per, "findings": findings}
    track(res, ctx)
    return res


# ---------- recurrence (REV-DASH-V2 S3, ISO 19011 / APG nonconformity follow-up) ----------
_VOLATILE = re.compile(r"\b\d+(\.\d+)?\s*(min|s|h)\b|\b\d{1,2}:\d{2}\b|~\S+|\b\d+ runs in a row")


_NUM = re.compile(r"\d+(\.\d+)?")


def finding_key(f):
    """rule + stable subject (REV-ROLES defect 4). An explicit `subject` (job
    id, promise id, "" for count rules) wins; otherwise the evidence with clock
    times, durations, run counts and EVERY bare number removed, so a changing
    count never makes a persistent finding look new."""
    if "subject" in f:
        return f["rule"] + ":" + str(f["subject"])
    ev = _VOLATILE.sub("#", f.get("evidence", ""))
    ev = re.sub(r"(?<![A-Za-z0-9.-])" + _NUM.pattern + r"(?![A-Za-z0-9])", "#", ev)
    return f["rule"] + ":" + re.sub(r"(#[\s,]*)+", "# ", re.sub(r"\s+", " ", ev)).strip()


def track(res, ctx):
    """Repeat count per finding key (read-only on state). Second consecutive
    run -> the order becomes cause + corrective action. A finding closes only
    when it is absent on the run after (verified effectiveness)."""
    st = (ctx["state"] or {}).get("findings", {})
    last_t = (ctx["state"] or {}).get("last_run_t")
    nxt = ctx.setdefault("_next", {})
    seen = {}
    for f in res["findings"]:
        if f.get("severity") == "note":
            continue
        k = finding_key(f)
        prev = st.get(k)
        n = (prev["runs"] + 1) if prev and last_t and prev.get("last_seen") == last_t else 1
        f["key"], f["repeat"] = k, n
        if n >= 2:
            f["instance_order"] = f["order"]
            f["severity"] = "recurring"
            f["order"] = (f"DO NOW: Ravi write the cause and the corrective action that stops {f['rule']} recurring "
                          f"for \"{f['evidence'][:70]}\" into jobs.json (a job with cause and fix fields), then {f['instance_order'][8:]} "
                          f"Done when the finding is absent on the next run.")
        seen[k] = dict(first_seen=(prev or {}).get("first_seen", ctx["now"]) if n > 1 else ctx["now"],
                       last_seen=ctx["now"], runs=n, rule=f["rule"])
    closed = [dict(key=k, first_seen=v.get("first_seen"), closed_at=ctx["now"], runs=v.get("runs"))
              for k, v in st.items() if k not in seen and last_t and v.get("last_seen") == last_t]
    nxt["findings"], nxt["closed"] = seen, closed
    res["closed"] = closed
    res["recurring"] = sum(1 for f in res["findings"] if f.get("repeat", 1) >= 2)


def write_result(res, path=None):
    """Write drift.json atomically (DASH-PROBLEM-STALE-2): unique temp file in
    the same directory, fsync, os.replace — a reader sees the old result or the
    new one, never a truncated half (POSIX rename is atomic)."""
    import tempfile
    path = path or os.path.join(HERE, "drift.json")
    fd, tmp = tempfile.mkstemp(prefix=".drift.", suffix=".tmp", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(res, f, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def commit_state(ctx, path=None):
    """Advance drift-state.json (repeat counts, estimate streaks). Only the
    standards-auditor role (and `drift_check.py --commit`) calls this."""
    path = path or os.path.join(HERE, "drift-state.json")
    st = dict(ctx["state"] or {})
    nx = ctx.get("_next", {})
    st["findings"] = nx.get("findings", {})
    st["estimate_off"] = {k: v for k, v in nx.get("estimate_off", {}).items() if v}
    st["admit_idle"] = {k: v for k, v in nx.get("admit_idle", {}).items() if v}
    log = (st.get("closed_log") or []) + nx.get("closed", [])
    st["closed_log"] = log[-100:]
    st["last_run_t"] = ctx["now"]
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f, indent=1)
    os.replace(tmp, path)
    return st


def strip_lines(res, max_lines=5):
    """Compact Drift strip for the dashboard image."""
    n = len(res["findings"])
    head = f"Standards drift: {n} finding{'s' if n != 1 else ''} · {res['rules_clean']} of {res['rules']} rules clean"
    rows = [f"• {f['rule']}{' repeat ×' + str(f['repeat']) if f.get('repeat', 1) >= 2 else ''}: {f['evidence']}"
            for f in res["findings"][:max_lines]]
    if n > max_lines:
        rows.append(f"• +{n - max_lines} more in drift.json")
    return [head] + rows


def main(argv):
    now = None
    if "--now" in argv:
        now = float(argv[argv.index("--now") + 1])
    ctx = context(now)
    res = run(ctx)
    write_result(res)
    if "--commit" in argv:
        commit_state(ctx)
    if "--json" in argv:
        print(json.dumps(res, indent=1))
    else:
        for line in strip_lines(res, max_lines=40):
            print(line)
        for f in res["findings"]:
            print("  " + f["order"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
