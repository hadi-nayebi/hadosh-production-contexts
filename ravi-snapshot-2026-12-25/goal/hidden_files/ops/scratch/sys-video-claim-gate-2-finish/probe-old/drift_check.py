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
import datetime as _dt, glob, json, os, re, subprocess, sys, time
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
TZ = ZoneInfo("America/New_York")
sys.path.insert(0, HERE)
import focus  # noqa: E402  (one source for focus/WIP rules)

STATUSES = {"scheduled", "held", "running", "code-done", "done", "superseded",
            "waiting_blender_admission"}
DAILIES_MAX_MIN = 60
ESTIMATE_SLACK_MIN = 15
import renderstat  # noqa: E402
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
        return float(v)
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

def r_voice(ctx):
    """SOUL.md: every reply to Hadi carries a voice note. In the message store a
    voice note is a main-chat presentation event whose text starts "Voice note"
    within ~2 min of the reply (measured Dec 25: 0-1 s apart)."""
    voices = [parse_t(m.get("t")) for m in ctx["chat"]
              if m.get("kind") == "voice" or str(m.get("text") or "").lower().startswith("voice note")]
    voices = [v for v in voices if v]
    out = []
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
            out.append(finding("WIP", f"{len(stages['awaiting_review'])} awaiting review > {focus.REVIEW_CAP}: {ids}",
                               f"DO NOW: Ravi launch reviews for the code-done jobs ({ids}) before any new build. Done when awaiting review is at or under {focus.REVIEW_CAP}.", subject="awaiting_review"))
    elif n_open > focus.WIP_CAP:
        out.append(finding("WIP", f"{n_open} started in-focus jobs (running+code-done+waiting for Blender) > cap {focus.WIP_CAP}"
                           f" (in progress {len(stages['in_progress'])}, awaiting review {len(stages['awaiting_review'])}, waiting for Blender {len(stages['waiting_blender'])})",
                           "DO NOW: Ravi launch nothing new and finish started in-focus jobs, reviews of code-done jobs first. Done when started in-focus jobs are at or under the cap.",
                           subject="cap"))
    byid = {j.get("id"): j for j in jobs}
    def deps_done(j):
        return all(byid.get(d, {}).get("status") in ("done", "code-done", "superseded")
                   for d in _list(j.get("depends_on")))
    ready = [j for j in jobs if j.get("status") == "scheduled" and focus.in_focus(j, allowed) and deps_done(j)]
    running_f = [j for j in _running(reg) if focus.in_focus(j, allowed) and j.get("worker") != "ravi-slot"]
    # Review gate (REV-WIP-STAGES-LIVE-2): at REVIEW_CAP or more awaiting
    # review this order names reviews only; a shortfall with no ready
    # review is a note, never a build order into a full column.
    n_rev = len(stages["awaiting_review"])
    gated = focus.gated_ready(ready, n_rev, reg)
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
        ready = j.get("status") == "scheduled" and focus.in_focus(j, _allowed(reg)) \
            and all(byid.get(d, {}).get("status") in ("done", "code-done", "superseded")
                    for d in _list(j.get("depends_on")))
        if ready or j.get("status") == "running":
            bad = focus.claim_proof_problems(j, reg)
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


def r_render_deps(ctx):
    """A render job's depends_on names the recheck and gate jobs (lesson Dec 25 01:03)."""
    out = []
    for j in ctx["reg"].get("jobs", []):
        if not str(j.get("id", "")).upper().startswith("RENDER") or j.get("status") not in ("running", "scheduled"):
            continue
        if focus.held(j):
            continue
        deps = " ".join(_list(j.get("depends_on"))).upper()
        miss = [n for n, pats in (("recheck", ("RECHECK",)), ("gate", ("GATE", "EVALDUMP", "PROOF")))
                if not any(p in deps for p in pats)]
        if miss:
            out.append(finding("RENDERDEPS", f"{j['id']} depends_on lacks {', '.join(miss)}",
                               f"DO NOW: Ravi add the {' and '.join(miss)} job ids to {j['id']} depends_on. Done when depends_on names them."))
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
    if not need:
        return []
    ids = ", ".join(j["id"] for j in need[:4])
    return [finding("CONSTRAINT", f"no Blender process while {len(need)} in-focus Blender jobs wait: {ids}",
                    f"DO NOW: Ravi admit the next proven Blender session or render on the focus unit ({ids}). Done when a blender process is running.",
                    subject="")]


def r_dailies(ctx):
    """Dailies: Hadi sees something new at least hourly while work runs."""
    items = (ctx["dailies"] or {}).get("items", [])
    ts = [x.get("t") or parse_t(x.get("when")) for x in items]
    ts = [t for t in ts if t]
    working = any(j.get("status") == "running" for j in ctx["reg"].get("jobs", []))
    if not working:
        return []
    last = max(ts) if ts else None
    age = (ctx["now"] - last) / 60 if last else None
    if age is None or age > DAILIES_MAX_MIN:
        return [finding("DAILIES", f"last watchable thing {'never' if age is None else f'{age:.0f} min ago'}",
                        "DO NOW: Ravi send Hadi a preview of the latest changed stretch and log it in dailies.json. Done when the newest dailies entry is under 60 min old.",
                        subject="")]
    return []


ESTIMATE_RUNS = 2   # consecutive runs beyond the slack before a correction is ordered


def r_estimate(ctx):
    """A finish told to Hadi is corrected only when the whole-run-mean finish
    differs by >15 min on ESTIMATE_RUNS consecutive runs (hysteresis,
    REV-DASH-V2 S1). The streak lives in drift-state.json `estimate_off`; it is
    advanced only by commit_state (the standards-auditor role)."""
    out = []
    r = ctx["render"] or {}
    streak = (ctx["state"] or {}).get("estimate_off", {})
    nxt = ctx.setdefault("_next", {}).setdefault("estimate_off", {})
    for p in (ctx["promises"] or {}).get("items", []):
        if p.get("kind") != "estimate" or p.get("status") == "closed" or p.get("tracks") != "render":
            continue
        told = parse_t(p.get("told_finish"))
        meas = r.get("finish_effective") or r.get("finish")   # recent projection while a level shift lasts
        pid = p.get("id") or p.get("what")
        key = f"{pid}@{p.get('told_finish')}"
        if told and meas and abs(meas - told) / 60 > ESTIMATE_SLACK_MIN:
            n = int(streak.get(key, 0)) + 1
            nxt[key] = n
            if n >= ESTIMATE_RUNS:
                rng = (f" (range {clock(r.get('finish_lo'))}-{clock(r.get('finish_hi'))})"
                       if r.get("finish_lo") else "")
                basis = "recent-rate finish (level shift)" if r.get("level_shift") else "whole-run finish"
                out.append(finding("ESTIMATE", f"told Hadi {p.get('what')} ~{clock(told)}; {basis} ~{clock(meas)}{rng}, {n} runs in a row",
                                   f"DO NOW: Ravi tell Hadi the corrected time (~{clock(meas)}, estimate) with a voice note and update told_finish in promises.json. Done when the chat shows the correction.",
                                   subject=str(pid)))
        else:
            nxt[key] = 0
    return out


def r_promises(ctx):
    """Comprehensive gaps: a promise to Hadi past its due time and still open is DEBT."""
    out = []
    for p in (ctx["promises"] or {}).get("items", []):
        if p.get("kind") == "estimate" or p.get("status") in ("done", "closed"):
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
    stale, debt = [], []
    for row in ctx["ledger"]:
        st = row["status"].lower()
        if st not in ("running", "scheduled"):
            continue
        ev = row["evidence"] + " " + row["ask"]
        linked = []
        for h in set(re.findall(r"\bH\d{2,3}\b", ev)):
            linked += byreq.get(h, [])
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
        elif s == "held" and not (j.get("held_reason") or j.get("hold")):
            out.append(finding("VOCAB", f"{j.get('id')} held with no reason",
                               f"DO NOW: Ravi write {j.get('id')}'s held_reason. Done when it has one."))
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


def _traced_problem(ctx):
    """Top problem in roles/process-review.json that carries evidence and has no
    live job yet; None when nothing traced exists."""
    pr = ctx.get("process_review")
    if pr is None:
        pr = _load(os.path.join(HERE, "roles", "process-review.json"), {})
    live = {j.get("id") for j in ctx["reg"].get("jobs", []) if j.get("status") in ("running", "scheduled", "code-done")}
    for p in (pr or {}).get("problems", []) or []:
        if p.get("problem") and p.get("evidence") and not (p.get("job") in live):
            return p
    return None


def r_mix(ctx):
    """Hadi 02:11-02:13 (H132): at least 3 video jobs and 2 system jobs run at
    once. Never busywork: when the video chain is blocked, say so (note, no
    order). Hadi 02:14: when THROUGHPUT says system work is not paying off,
    system work drops to the one job aimed at the measured bottleneck."""
    reg = ctx["reg"]
    run = _running(reg)
    vid = [j for j in run if focus.job_kind(j, reg) == "video"]
    sysj = [j for j in run if focus.job_kind(j, reg) == "system"]
    ready = focus.ready_jobs(reg)
    # Review gate (REV-WIP-STAGES-LIVE-2): ready lists pass gated_ready, so
    # at REVIEW_CAP or more awaiting review only reviews are ordered; a
    # shortfall with no ready review is a note, never a build order.
    n_rev = focus.awaiting_review_count(reg)
    rv_all = [j for j in ready if focus.job_kind(j, reg) == "video"]
    rs_all = [j for j in ready if focus.job_kind(j, reg) == "system"]
    rv = focus.gated_ready(rv_all, n_rev, reg)
    rs = focus.gated_ready(rs_all, n_rev, reg)
    tv = _throughput_verdict(ctx)
    cut = tv.get("verdict") == "cut_system"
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
            out.append(finding("MIX", f"{len(vid)} video jobs running; no real video job available ({why})",
                               "No action required: do not invent video busywork.", severity="note"))
    if cut:
        if len(sysj) > 1:
            out.append(finding("MIX", f"{len(sysj)} system jobs running while THROUGHPUT says video throughput stayed flat or worse for 2 windows",
                               f"DO NOW: Ravi cut system jobs to the one aimed at the measured bottleneck ({tv.get('bottleneck') or 'see throughput.jsonl'}). Done when 1 system job runs.",
                               subject="cut"))
    elif len(sysj) < MIX_SYSTEM:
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
            top = _traced_problem(ctx)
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
    """SYS-REDO-CHAIN-CAP (process review Dec 25 05:39): the third shortcut
    verdict on one job-id base stops the chain for a re-scope of the claim
    enumeration and Ravi's decision before any further redo launches
    (WIP-STAGES-LIVE reached 6, U2-DUMP-ACCEPT 5). Predicate and boundary
    in redo_chain.py, shared with the jobsdb registration guard; chains
    closed right-way and chains of 1-2 shortcuts never fire."""
    import redo_chain
    out = []
    for base, st in sorted(redo_chain.capped_chains(ctx["reg"].get("jobs", [])).items()):
        latest = st["latest"]
        out.append(finding(
            "REDOCHAIN",
            f"{base} chain has {st['n_shortcut']} shortcut verdicts "
            f"({', '.join(st['shortcuts'])}), no rescope_decision; "
            f"latest {latest['id']} is {latest.get('status')}",
            f"DO NOW: Ravi stop the {base} redo chain (hold any scheduled or running "
            f"redo past the third shortcut) and write rescope_decision on a {base} "
            f"chain job through jobsdb, re-scoping the claim enumeration with Ravi's "
            f"decision, before launching any further redo. Done when rescope_decision "
            f"is recorded on the {base} chain and drift shows no REDOCHAIN {base}.",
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


RULES = [r_voice, r_focus, r_wip, r_hygiene, r_verdict, r_unsure, r_render_deps, r_overrun,
         r_constraint, r_dailies, r_estimate, r_promises, r_ledger, r_vocab, r_contra, r_mix,
         r_redo_chain, r_focus_advance]


# ---------- live context ----------
def blender_live():
    try:
        out = subprocess.run(["pgrep", "-f", "blender-4.3.2/blender"], capture_output=True, text=True).stdout
        return bool(out.strip())
    except OSError:
        return False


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
    return {"reg": _load("jobs.json", {"jobs": []}), "chat": _load("chat-scan.json", []),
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
