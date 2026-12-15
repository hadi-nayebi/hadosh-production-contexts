#!/usr/bin/env python3
"""time_audit.py: where Ravi-main's wall-clock time goes, hour by hour.

Input: JSON pages returned by the db tool running
  ~/workspace/goals/section-zero-polish-through-language-space/tldr/dash/time_turns.sql
(one row per main-agent turn: start/end epoch, trigger text, trigger body, reply text)
plus an optional spawns JSON (subagent child, c_at, done_at, head).

Output: TIME_LEDGER.md (newest hour first, "Today so far" on top, rules printed)
        TIME_LEDGER.json

Usage:
  python3 hq/time_audit.py --turns p1.json p2.json [--spawns spawns.json]
         [--from "2026-12-14 08:00"] [--until "2026-12-14 18:00"] [--out hq/]
  python3 hq/time_audit.py --selftest

Every rule that decides a category is in RULES below and is printed into the ledger.
"""
import argparse, json, re, sys, os
from datetime import datetime, timezone, timedelta
try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("America/New_York")
except Exception:  # pragma: no cover
    TZ = timezone(timedelta(hours=-5))

# ============================ RULES (printed into the ledger) ============================
# Plan-first stage (2026-12-15): catalog work is the critical path, not supervision/reporting.
# CATALOG = job-type files, reviews, owner fixes, gate/checker scripts, claims, manifest.
# SYSTEM = pusher/queue/cron repair, dashboard build. REPORTING = TLDR/manifesto/dashboard
# reports, inbox notes, voice notes. FILM = live-film changes. Old names kept where unchanged.
CATEGORIES = ["CATALOG", "FILM", "SYSTEM", "SUPERVISE", "COMMS-PLUMBING", "REPORTING", "SIDE-QUEST", "SPIRAL", "IDLE"]

# Budget per 60-min hour from plans/hq/PLAN.md (45 critical path / 10 supervision / 5 side quests).
# REPORTING is counted inside the supervision 10; COMMS-PLUMBING inside the side-quest 5;
# SPIRAL and IDLE have no budget (any minute of SPIRAL is a deviation).
BUDGET = {"CATALOG+FILM": 45, "SUPERVISE+REPORTING": 10, "SYSTEM+SIDE-QUEST+COMMS-PLUMBING": 5, "SPIRAL": 0}
BUDGET_GROUPS = {"CATALOG+FILM": ["CATALOG", "FILM"], "SUPERVISE+REPORTING": ["SUPERVISE", "REPORTING"],
                 "SYSTEM+SIDE-QUEST+COMMS-PLUMBING": ["SYSTEM", "SIDE-QUEST", "COMMS-PLUMBING"], "SPIRAL": ["SPIRAL"]}
OFF_BUDGET_MIN = 15  # an hour whose |actual-plan| summed over groups exceeds this needs a named cause

# Rule 1. Scheduled-job deliveries take the job's category (unless rule 3 makes them SPIRAL).
CRON_CATEGORY = {
    # sz-tldr-5min is the prep sprint since 2026-12-15 11:57: ~25-min catalog work blocks,
    # report is its last line. Bucketing it REPORTING made 88% of 2026-12-15 "reporting".
    "sz-tldr-5min": "CATALOG", "sz-manifesto-hourly": "REPORTING",
    "sz-dashboard-30min": "REPORTING",
    "sz-context-converge": "REPORTING", "sz-noema-liaison": "REPORTING",
    "sz-dispatch-5min": "SUPERVISE", "sz-noema-mailbox-switch-check": "COMMS-PLUMBING",
}

# Rule 2. Topic threads. A turn's thread = the thread with most keyword hits in
# (trigger text + trigger body + reply + heads of subagents it spawned), lowercased.
# Ties go to the earlier thread in this list. The thread decides the category.
THREADS = [
    ("Job-type catalog / deep review (plan-first critical path)", "CATALOG",
     ["catalog", "job type", "job-type", "job_types", "deep review", "review_check", "check_types",
      "producer_check", "review_census", "asset_checks", "type file", "_reviews", "claim.py",
      "claims", "gate script", "checker", "planted", "verdict", "accepted", "convergence",
      "manifest", "assignment.md", "standards", "round that changes nothing", "ready-for-planning",
      "owner fix", "deliverable"]),
    ("System: pusher / queue / cron repair / dashboard build", "SYSTEM",
     ["pusher", "jobcommit", "queue repair", "cron body", "cron repair", "draw.py", "compute.py",
      "dashboard panel", "burn-up", "work vs paperwork", "storage", "shared pack", "license"]),
    ("Noema channel (Drive/git/email/approval cards)", "COMMS-PLUMBING",
     ["mailbox", "drive limit", "email", "e-mail", "muse mail", "muse_mail", "approval card", "card",
      "approve every reply", "reply approval", "always allow", "trusted",
      "git wording", "proactive", "bug report", "noema-hn", "ravi-hn", "append-only",
      "talk to noema in git", "switch to git", "mail ", "communicat", "noima", "cannot pull",
      "talk to noema", "liaison"]),
    ("Slot machine look / renders", "FILM",
     ["slot", "blender", "mock-up", "mockup", "collage", "render", "aesthetic", "8/10", "6 out of 10"]),
    ("Unit PDFs (Unit 6/7 panels, arrows)", "FILM",
     ["unit 6", "unit six", "unit 7", "pdf", "panel", "arrows", "local origin", "approve uni"]),
    ("Compartments / timing chain", "FILM",
     ["compartment", "schema", "timing chain", "hierarchy", "internal consistency", "self-consistency",
      "word table", "void", "scene layer", "background", "lens"]),
    ("Audio gate / ear checks / live audio", "FILM",
     ["ear", "audio gate", "audio-base", "audio base", "pulse", "b005", "b103.4", "loudness", "voice mode",
      "pace", "take", "live video", "live film", "player", "cue", "staging audio"]),
    ("Bottlenecks / holds / job limits", "SUPERVISE",
     ["bottleneck", "parked", "hold", "time limit", "job limit", "timed out", "diagnos",
      "background jobs are parked", "my jobs"]),
    ("Noema queue / rows / lanes", "SUPERVISE",
     ["queue", "lane", "row 2400", "2400", "takeover", "noema's lane", "rows to noema", "nudge",
      "side chat", "prefix", "supervisor", "dispatcher"]),
    ("Rule layers (soul/identity/stale instructions)", "SIDE-QUEST",
     ["soul", "identity", "stale instruction", "agents rule", "mistakes", "learned", "mature", "80"]),
    ("Planning / time allocation", "SIDE-QUEST",
     ["time allocation", "plan ahead", "multi day", "multi-day", "spiral", "allocate time", "consent",
      "plan for the week", "days ahead", "weird plan"]),
    ("Misc / github", "SIDE-QUEST",
     ["github"]),
    ("TLDR / manifesto / notes / voice", "REPORTING",
     ["tldr", "manifesto", "chart", "legible", "image more", "times of day", "minimal",
      "voice note", "inbox note", "inbox_ravi", "inbox_noema", "time of day", "time_of_day"]),
]

# Rule 3. SPIRAL = a turn that corrects or redoes an earlier turn's claim on the same topic:
# a correction marker in the reply OR a "you did it again" marker in Hadi's trigger,
# AND the turn's thread already appeared in an EARLIER turn today.
REPLY_CORRECTION = ["you're right", "you are right", "my mistake", "my fault", "my miss", "a correction",
                    "one correction", "that was wrong", "did it again", "i told you",
                    "was my mistake", "that was my", "not ready to show"]
HADI_REDO = ["again", "still approving", "bs question", "stop doing that", "i don't like any",
             "this happens a lot", "cannot pull", "weird plan", "fuck up"]

# Rule 2b. Continuation: a background-command / mail / subagent completion whose own text has
# fewer than INHERIT_MIN_HITS keyword hits continues the previous non-scheduled turn's thread.
INHERIT_MIN_HITS = 2
CONTINUATION_SOURCES = ("runtime.background_exec", "runtime.muse_mail_result", "runtime.muse_mail",
                        "runtime.subagent_progress")
# Rule 1b. Non-SPIRAL scheduled deliveries are grouped under thread "delivery: <job_id>".
# Rule 4. Turns with no keyword hit: subagent/background/mail completions -> REPORTING
# (delivery of a result); Hadi messages -> SIDE-QUEST (misc).
# Rule 5. IDLE = wall-clock between one turn's last item and the next turn's trigger.
# Time is wall-clock of the main chat only; subagent minutes are shown separately and are
# NOT main time (workers run in parallel).
# ==========================================================================================


def norm(s):
    return (s or "").lower()


def thread_hits(text):
    best, best_n = None, 0
    for i, (name, cat, kws) in enumerate(THREADS):
        n = sum(text.count(k) for k in kws)
        if n > best_n:
            best, best_n = i, n
    return best, best_n


def thread_of(text):
    return thread_hits(text)[0]


def classify(turns, spawns=None):
    """Adds 'category', 'thread', 'why' to each turn (sorted by start). Returns turns."""
    spawns = spawns or []
    turns = sorted(turns, key=lambda t: t["start_epoch"])
    seen = set()
    prev_th = None  # thread of the previous non-scheduled turn (for rule 2b)
    for t in turns:
        trig = norm(t.get("trigger_text"))
        body = norm(t.get("trigger_body"))
        reply = norm(t.get("reply_text"))
        # TLDR/manifesto reports carry a standing "my mistakes:" line; it is not a correction.
        reply_c = re.sub(r"my (own )?mistakes", "", reply)
        heads = " ".join(norm(s.get("head")) for s in spawns
                         if t["start_epoch"] - 5 <= s["c_at"] <= t["end_epoch"] + 5)
        is_hadi = t.get("trigger_role") == "user"
        m = re.search(r"job_id: (\S+)", t.get("trigger_text") or "")
        job = m.group(1) if m else None
        text = " ".join([trig if is_hadi else "", body, reply, heads])
        th, hits = thread_hits(text)
        if (not is_hadi and not job and t.get("trigger_src") in CONTINUATION_SOURCES
                and hits < INHERIT_MIN_HITS and prev_th is not None):
            th = prev_th
        corr = any(k in reply_c for k in REPLY_CORRECTION) or (is_hadi and any(k in trig for k in HADI_REDO))
        if corr and th is not None and th in seen:
            cat, why = "SPIRAL", "rule3: correction marker + thread seen earlier"
        elif job in CRON_CATEGORY:
            cat, why = CRON_CATEGORY[job], f"rule1: job {job}"
        elif th is not None:
            cat, why = THREADS[th][1], "rule2: thread keywords"
        else:
            cat = "SIDE-QUEST" if is_hadi else "REPORTING"
            why = "rule4: no keyword hit"
        if th is not None:
            seen.add(th)
            if not job:
                prev_th = th
        tname = THREADS[th][0] if th is not None else "(none)"
        if why.startswith("rule1"):
            tname = f"delivery: {job}"
        t.update(category=cat, thread=tname, why=why, job=job)
    return turns


def split_hours(a, b):
    """Yield (hour_start_epoch, seconds) for interval [a,b) split at local hour boundaries."""
    while a < b:
        dt = datetime.fromtimestamp(a, TZ)
        hs = dt.replace(minute=0, second=0, microsecond=0)
        he = int((hs + timedelta(hours=1)).timestamp())
        e = min(b, he)
        yield int(hs.timestamp()), e - a
        a = e


def ledger(turns, t_from, t_until, spawns=None):
    spawns = spawns or []
    hours = {}

    def add(h, cat, sec, thread=None):
        H = hours.setdefault(h, {"sec": {c: 0 for c in CATEGORIES}, "spiral_threads": {}, "worker_sec": {}})
        H["sec"][cat] += sec
        if cat == "SPIRAL" and thread:
            H["spiral_threads"][thread] = H["spiral_threads"].get(thread, 0) + sec

    cursor = t_from
    turns = [t for t in turns if t["end_epoch"] > t_from and t["start_epoch"] < t_until]
    for t in turns:
        s, e = max(t["start_epoch"], t_from), min(t["end_epoch"], t_until)
        if s > cursor:
            for h, sec in split_hours(cursor, s):
                add(h, "IDLE", sec)
        s = max(s, cursor)
        for h, sec in split_hours(s, e):
            add(h, t["category"], sec, t["thread"])
        cursor = max(cursor, e)
    if cursor < t_until:
        for h, sec in split_hours(cursor, t_until):
            add(h, "IDLE", sec)
    # worker minutes (parallel, not main time)
    wtot = {}
    for sp in spawns:
        a = max(sp["c_at"], t_from)
        b = min(sp.get("done_at") or t_until, t_until)
        if b <= a:
            continue
        th = thread_of(norm(sp.get("head")))
        cat = THREADS[th][1] if th is not None else "SIDE-QUEST"
        sp["category"] = cat
        for h, sec in split_hours(a, b):
            H = hours.setdefault(h, {"sec": {c: 0 for c in CATEGORIES}, "spiral_threads": {}, "worker_sec": {}})
            H["worker_sec"][cat] = H["worker_sec"].get(cat, 0) + sec
        wtot[cat] = wtot.get(cat, 0) + (b - a)
    out = []
    for h in sorted(hours, reverse=True):
        H = hours[h]
        tot = sum(H["sec"].values())
        mins = {c: round(H["sec"][c] / 60, 1) for c in CATEGORIES}
        pct = {c: (round(100 * H["sec"][c] / tot, 1) if tot else 0.0) for c in CATEGORIES}
        span = tot / 3600.0
        pva = {}
        dev = 0.0
        for g, cats in BUDGET_GROUPS.items():
            act = sum(H["sec"][c] for c in cats) / 60
            plan = BUDGET[g] * span
            pva[g] = {"plan_min": round(plan, 1), "actual_min": round(act, 1), "delta_min": round(act - plan, 1)}
            dev += abs(act - plan)
        top = sorted(H["spiral_threads"].items(), key=lambda x: -x[1])[:3]
        out.append({"hour": datetime.fromtimestamp(h, TZ).strftime("%Y-%m-%d %H:00"),
                    "span_min": round(tot / 60, 1), "minutes": mins, "pct": pct,
                    "active_min": round((tot - H["sec"]["IDLE"]) / 60, 1),
                    "spiral_top3": [{"thread": k, "min": round(v / 60, 1)} for k, v in top],
                    "plan_vs_actual": pva, "deviation_min": round(dev, 1),
                    "needs_named_cause": dev > OFF_BUDGET_MIN,
                    "worker_min": {k: round(v / 60, 1) for k, v in sorted(H["worker_sec"].items())}})
    tot = sum(sum(H["sec"].values()) for H in hours.values())
    totc = {c: sum(H["sec"][c] for H in hours.values()) for c in CATEGORIES}
    active = tot - totc["IDLE"]
    sinks = {}
    for t in turns:
        if t["category"] == "IDLE":
            continue
        key = f'{t["category"]} · {t["thread"]}'
        s, e = max(t["start_epoch"], t_from), min(t["end_epoch"], t_until)
        rec = sinks.setdefault(key, {"sec": 0, "turns": 0, "first": s, "last": e})
        rec["sec"] += max(0, e - s); rec["turns"] += 1
        rec["first"] = min(rec["first"], s); rec["last"] = max(rec["last"], e)
    top_sinks = sorted(sinks.items(), key=lambda x: -x[1]["sec"])[:3]
    fmt = lambda ep: datetime.fromtimestamp(ep, TZ).strftime("%H:%M")
    thread_total = {}
    for t in turns:
        if t["thread"].startswith("delivery:"):
            continue
        thread_total[t["thread"]] = thread_total.get(t["thread"], 0) + max(0, min(t["end_epoch"], t_until) - max(t["start_epoch"], t_from))
    spiral_by_thread = {}
    for t in turns:
        if t["category"] == "SPIRAL":
            spiral_by_thread[t["thread"]] = spiral_by_thread.get(t["thread"], 0) + max(0, min(t["end_epoch"], t_until) - max(t["start_epoch"], t_from))
    today = {
        "window": f"{datetime.fromtimestamp(t_from, TZ):%Y-%m-%d %H:%M} – {datetime.fromtimestamp(t_until, TZ):%H:%M} EST",
        "span_min": round(tot / 60, 1), "active_min": round(active / 60, 1),
        "pct_of_wallclock": {c: (round(100 * totc[c] / tot, 1) if tot else 0.0) for c in CATEGORIES},
        "pct_of_active": {c: (round(100 * totc[c] / active, 1) if active else 0.0) for c in CATEGORIES if c != "IDLE"},
        "minutes": {c: round(totc[c] / 60, 1) for c in CATEGORIES},
        "spiral_min": round(totc["SPIRAL"] / 60, 1),
        "spiral_by_thread_min": {k: round(v / 60, 1) for k, v in sorted(spiral_by_thread.items(), key=lambda x: -x[1])},
        "thread_total_min_incl_spiral": {k: round(v / 60, 1) for k, v in sorted(thread_total.items(), key=lambda x: -x[1])},
        "top3_sinks": [{"sink": k, "min": round(v["sec"] / 60, 1), "turns": v["turns"],
                        "from": fmt(v["first"]), "to": fmt(v["last"])} for k, v in top_sinks],
        "worker_min_by_category": {k: round(v / 60, 1) for k, v in sorted(wtot.items(), key=lambda x: -x[1])},
        "turns": len(turns),
    }
    return today, out


def rules_text():
    L = ["## Classification rules (verbatim from time_audit.py)", "",
         f"Categories: {', '.join(CATEGORIES)}", "",
         "Budget per hour (PLAN.md 45/10/5): " + "; ".join(f"{g}={BUDGET[g]} min" for g in BUDGET) +
         f". An hour more than {OFF_BUDGET_MIN} min off (sum of |actual−plan| over groups) needs a named cause.", "",
         "1. Scheduled-job deliveries take the job's category unless rule 3 fires: " +
         ", ".join(f"{k}→{v}" for k, v in CRON_CATEGORY.items()) + ".",
         "2. Thread = most keyword hits in Hadi's message + trigger body + reply + spawned-worker heads (ties → earlier thread). Thread decides category:"]
    for name, cat, kws in THREADS:
        L.append(f"   - **{name}** → {cat}: " + ", ".join(f"`{k}`" for k in kws))
    L += ["2b. Continuation: a completion (" + ", ".join(CONTINUATION_SOURCES) + f") with < {INHERIT_MIN_HITS} keyword hits continues the previous non-scheduled turn's thread. 1b: non-SPIRAL scheduled deliveries are grouped as thread `delivery: <job_id>`.",
          "3. SPIRAL = correction marker in the reply (" + ", ".join(f"`{k}`" for k in REPLY_CORRECTION) +
          ") or redo marker in Hadi's message (" + ", ".join(f"`{k}`" for k in HADI_REDO) +
          "), AND the same thread already appeared in an earlier turn today.",
          "4. No keyword hit: completions → REPORTING, Hadi messages → SIDE-QUEST.",
          "5. IDLE = wall-clock gap between turns. Turn time = trigger timestamp → last item of that turn. "
          "Worker (subagent) minutes run in parallel and are shown separately; they are NOT main time.", ""]
    return "\n".join(L)


def write_md(today, hours, turns, path, src_note):
    L = ["# TIME LEDGER — Ravi-main wall clock", "",
         f"Generated by `hq/time_audit.py` from the db (main agent context items). {src_note}", "",
         f"## Today so far ({today['window']})", "",
         f"Wall clock {today['span_min']} min · main active {today['active_min']} min · {today['turns']} turns.", "",
         "| Category | min | % of wall clock | % of active |", "|---|---:|---:|---:|"]
    for c in CATEGORIES:
        pa = today["pct_of_active"].get(c, "—")
        L.append(f"| {c} | {today['minutes'][c]} | {today['pct_of_wallclock'][c]} | {pa} |")
    L += ["", f"**Spiralling: {today['spiral_min']} min** "
          f"({today['pct_of_active'].get('SPIRAL', 0)}% of active main time). By thread: " +
          (", ".join(f"{k} {v} min" for k, v in today["spiral_by_thread_min"].items()) or "none") + ".", "",
          "**3 biggest sinks (category · thread):**"]
    for i, s in enumerate(today["top3_sinks"], 1):
        L.append(f"{i}. {s['sink']} — {s['min']} min over {s['turns']} turns ({s['from']}–{s['to']})")
    L += ["", "**Topic threads, all categories incl. SPIRAL (scheduled deliveries excluded):** " +
          ", ".join(f"{k} {v}" for k, v in list(today["thread_total_min_incl_spiral"].items())[:6])]
    L += ["", "**Worker minutes by category** (parallel subagents spawned by main, not main time): " +
          ", ".join(f"{k} {v}" for k, v in today["worker_min_by_category"].items()), "", rules_text(),
          "## Hours (newest first)", ""]
    for H in hours:
        L.append(f"### {H['hour']} — active {H['active_min']} of {H['span_min']} min · deviation {H['deviation_min']} min"
                 + (" · **NEEDS NAMED CAUSE**" if H["needs_named_cause"] else ""))
        L.append("| " + " | ".join(CATEGORIES) + " |")
        L.append("|" + "---:|" * len(CATEGORIES))
        L.append("| " + " | ".join(f"{H['minutes'][c]} ({H['pct'][c]}%)" for c in CATEGORIES) + " |")
        L.append("Plan vs actual: " + "; ".join(f"{g} {v['actual_min']}/{v['plan_min']} ({v['delta_min']:+})"
                                               for g, v in H["plan_vs_actual"].items()))
        L.append("Spiral threads: " + (", ".join(f"{s['thread']} {s['min']} min" for s in H["spiral_top3"]) or "none"))
        if H["worker_min"]:
            L.append("Worker minutes: " + ", ".join(f"{k} {v}" for k, v in H["worker_min"].items()))
        L.append("")
    L += ["## Turn log (oldest first)", "", "| start | min | category | thread | rule | trigger |", "|---|---:|---|---|---|---|"]
    for t in turns:
        if t.get("n_nothing") and (t["end_epoch"] - t["start_epoch"]) < 20:
            continue
        trig = t.get("job") or ("Hadi: " + (t.get("trigger_text") or "")[:60] if t.get("trigger_role") == "user"
                                else (t.get("trigger_src") or ""))
        trig = trig.replace("|", "/")
        L.append(f"| {datetime.fromtimestamp(t['start_epoch'], TZ):%H:%M} | {round((t['end_epoch']-t['start_epoch'])/60,1)} | "
                 f"{t['category']} | {t['thread']} | {t['why'].split(':')[0]} | {trig} |")
    L.append("\n(Empty acknowledgement turns under 20 s are counted in the totals but not listed.)\n")
    L.append(_history_section(path))
    open(path, "w").write("\n".join(L))


HIST_HEAD = "## Time-of-day reports (appended, newest last; never overwritten)"


def _history_section(path):
    try:
        old = open(path).read()
    except OSError:
        return HIST_HEAD + "\n"
    i = old.find(HIST_HEAD)
    return old[i:] if i >= 0 else HIST_HEAD + "\n"


def append_history(today, path, label, hours=None):
    """Append one compact time-of-day block to TIME_LEDGER.md (history section) + a JSONL line."""
    L = [f"### {label} — {today['window']}", "",
         f"Wall clock {today['span_min']} min · main active {today['active_min']} min · {today['turns']} turns.", "",
         "| Category | min | % of wall clock | % of active |", "|---|---:|---:|---:|"]
    for c in CATEGORIES:
        L.append(f"| {c} | {today['minutes'][c]} | {today['pct_of_wallclock'][c]} | {today['pct_of_active'].get(c, '—')} |")
    sp = list(today["spiral_by_thread_min"].items())[:3]
    L += ["", f"Spiral {today['spiral_min']} min; top: " + (", ".join(f"{k} {v} min" for k, v in sp) or "none") + ".",
          "Biggest sinks: " + ("; ".join(f"{s['sink']} {s['min']} min" for s in today["top3_sinks"]) or "none") + ".",
          "Worker minutes (parallel, not main time): " + (", ".join(f"{k} {v}" for k, v in today["worker_min_by_category"].items()) or "none") + ".", ""]
    try:
        old = open(path).read()
    except OSError:
        old = ""
    if HIST_HEAD not in old:
        old = old.rstrip("\n") + "\n\n" + HIST_HEAD + "\n"
    open(path, "w").write(old.rstrip("\n") + "\n\n" + "\n".join(L))
    with open(os.path.join(os.path.dirname(path), "TIME_LEDGER_HISTORY.jsonl"), "a") as f:
        f.write(json.dumps({"label": label, "today": today, "hours": hours or []}) + "\n")


def parse_local(s):
    return int(datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=TZ).timestamp())


def load_rows(paths):
    rows = []
    for p in paths:
        d = json.load(open(p))
        if isinstance(d, dict):
            d = d.get("result", d).get("rows", d.get("rows", []))
        rows += d
    seen, out = set(), []
    for r in rows:
        if r["turn_no"] in seen:
            continue
        seen.add(r["turn_no"]); out.append(r)
    return out


def selftest():
    base = parse_local("2030-01-07 10:00")
    T = lambda m: base + m * 60
    turns = [
        {"turn_no": 1, "start_epoch": T(0), "end_epoch": T(20), "trigger_role": "user",
         "trigger_text": "fix the slot machine render", "reply_text": "rendering slot v2"},          # FILM 20
        {"turn_no": 2, "start_epoch": T(20), "end_epoch": T(30), "trigger_role": "user",
         "trigger_text": "the slot render is wrong again", "reply_text": "you're right, slot redo"},   # SPIRAL 10
        {"turn_no": 3, "start_epoch": T(30), "end_epoch": T(36), "trigger_role": "developer",
         "trigger_text": "job_id: sz-tldr-5min run", "trigger_body": "tldr done", "reply_text": "TLDR"},  # CATALOG 6 (prep sprint)
        {"turn_no": 4, "start_epoch": T(36), "end_epoch": T(42), "trigger_role": "user",
         "trigger_text": "email approval card to noema", "reply_text": "mailbox fixed"},             # COMMS 6
        {"turn_no": 5, "start_epoch": T(42), "end_epoch": T(45), "trigger_role": "developer",
         "trigger_text": "job_id: sz-dispatch-5min", "trigger_body": "queue claimed", "reply_text": ""},  # SUPERVISE 3
        # 45-60 idle 15
        {"turn_no": 6, "start_epoch": T(70), "end_epoch": T(100), "trigger_role": "user",
         "trigger_text": "noema queue rows", "reply_text": "queue claimed by lane"},                 # SUPERVISE 30 (10:10-10:40)
        {"turn_no": 7, "start_epoch": T(100), "end_epoch": T(103), "trigger_role": "user",
         "trigger_text": "hello", "reply_text": "hi"},                                               # SIDE-QUEST 3 (rule4)
        {"turn_no": 8, "start_epoch": T(103), "end_epoch": T(109), "trigger_role": "user",
         "trigger_text": "still approving every email card again", "reply_text": "my fault, the card"},  # SPIRAL 6 (comms thread seen)
    ]
    spawns = [{"child": "x", "c_at": T(5), "done_at": T(65), "head": "slot machine render v2"}]
    classify(turns, spawns)
    cats = [t["category"] for t in turns]
    assert cats == ["FILM", "SPIRAL", "CATALOG", "COMMS-PLUMBING", "SUPERVISE", "SUPERVISE", "SIDE-QUEST", "SPIRAL"], cats  # turn 3 = prep sprint -> CATALOG
    today, hours = ledger(turns, base, T(120), spawns)
    h10 = [h for h in hours if h["hour"].endswith("10:00")][0]
    h11 = [h for h in hours if h["hour"].endswith("11:00")][0]
    exp10 = {"FILM": 33.3, "SPIRAL": 16.7, "CATALOG": 10.0, "REPORTING": 0.0, "COMMS-PLUMBING": 10.0, "SUPERVISE": 5.0, "IDLE": 25.0, "SIDE-QUEST": 0.0}
    for c, v in exp10.items():
        assert h10["pct"][c] == v, (c, h10["pct"][c], v)
    exp11 = {"SUPERVISE": 50.0, "SIDE-QUEST": 5.0, "SPIRAL": 10.0, "IDLE": 35.0, "FILM": 0.0}
    for c, v in exp11.items():
        assert h11["pct"][c] == v, ("h11", c, h11["pct"][c], v)
    assert h10["plan_vs_actual"]["CATALOG+FILM"]["delta_min"] == -19.0  # FILM 20 + CATALOG 6 vs plan 45
    assert h10["needs_named_cause"] is True
    assert h10["spiral_top3"][0]["thread"].startswith("Slot machine")
    assert today["spiral_min"] == 16.0, today["spiral_min"]
    assert today["minutes"]["IDLE"] == 36.0, today["minutes"]["IDLE"]   # 45-70 (25) + 109-120 (11)
    assert today["worker_min_by_category"]["FILM"] == 60.0
    # Planted plan-first rows (2026-12-15 re-bucket): review commit, TLDR report,
    # pusher fix, live-film commit, sprint delivery.
    planted = [
        {"turn_no": 101, "start_epoch": T(200), "end_epoch": T(210), "trigger_role": "developer",
         "trigger_src": "runtime.subagent_progress",
         "trigger_body": "review landed job_types/_reviews/PDF-ASSEMBLE-ravi-r6.md verdict change, claim.py lock, check_types 0 defects",
         "reply_text": "catalog review committed"},                                            # CATALOG
        {"turn_no": 102, "start_epoch": T(210), "end_epoch": T(215), "trigger_role": "developer",
         "trigger_text": "job_id: sz-manifesto-hourly", "trigger_body": "manifesto",
         "reply_text": "[TLDR] manifesto report, voice note attached"},                        # REPORTING
        {"turn_no": 103, "start_epoch": T(215), "end_epoch": T(225), "trigger_role": "developer",
         "trigger_src": "runtime.subagent_progress",
         "trigger_body": "pusher repair: jobcommit queue wedged, cron body fixed",
         "reply_text": "pusher draining again"},                                               # SYSTEM
        {"turn_no": 104, "start_epoch": T(225), "end_epoch": T(240), "trigger_role": "user",
         "trigger_text": "live film: slot machine render in the player",
         "reply_text": "slot render live in player"},                                          # FILM
        {"turn_no": 105, "start_epoch": T(240), "end_epoch": T(265), "trigger_role": "developer",
         "trigger_text": "job_id: sz-tldr-5min", "trigger_body": "[TLDR] sprint report",
         "reply_text": "reviews and owner fixes landed"},                                      # CATALOG (sprint)
    ]
    classify(planted, [])
    pcats = [t["category"] for t in planted]
    assert pcats == ["CATALOG", "REPORTING", "SYSTEM", "FILM", "CATALOG"], pcats
    print("SELFTEST PASS: 8 planted turns + 5 plan-first rows (CATALOG/REPORTING/SYSTEM/FILM/sprint), categories + hourly % + plan deltas + spiral threads + worker minutes asserted")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--turns", nargs="*", default=[])
    ap.add_argument("--spawns")
    ap.add_argument("--from", dest="t_from", default="2026-12-14 08:00")
    ap.add_argument("--until", dest="t_until")
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--append", metavar="LABEL",
                    help="history mode: append a compact block for this window to TIME_LEDGER.md + TIME_LEDGER_HISTORY.jsonl; never rewrites the full ledger")
    a = ap.parse_args()
    if a.selftest:
        selftest(); return
    rows = load_rows(a.turns)
    spawns = load_rows_sp(a.spawns) if a.spawns else []
    t_from = parse_local(a.t_from)
    t_until = parse_local(a.t_until) if a.t_until else max(r["end_epoch"] for r in rows)
    turns = classify(rows, spawns)
    today, hours = ledger(turns, t_from, t_until, spawns)
    md = os.path.join(a.out, "TIME_LEDGER.md")
    if a.append:
        append_history(today, md, a.append, hours)
        print(json.dumps(today, indent=1)); return
    write_md(today, hours, turns, md, f"Inputs: {', '.join(os.path.basename(p) for p in a.turns)}"
             + (f" + {os.path.basename(a.spawns)}" if a.spawns else "") + ".")
    json.dump({"today": today, "hours": hours, "rules": rules_text(),
               "turns": [{k: t.get(k) for k in ("turn_no", "start_epoch", "end_epoch", "category", "thread", "why", "job", "trigger_role")}
                         for t in turns]},
              open(os.path.join(a.out, "TIME_LEDGER.json"), "w"), indent=1)
    print(json.dumps(today, indent=1))


def load_rows_sp(p):
    d = json.load(open(p))
    return d["rows"] if isinstance(d, dict) else d


if __name__ == "__main__":
    main()
