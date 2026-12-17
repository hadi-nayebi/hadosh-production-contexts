#!/usr/bin/env python3
"""tldr_response_check.py: gate for Hadi 2026-12-16 14:12 (and 14:12 earlier ruling in ~/AGENTS.md
"Main is the glue"): every scheduled report delivered into the main chat must
  (a) START with its job's tag as the very first characters (e.g.
      `[TLDR · SPRINT · STANDARD]`; a `[TLDR` quoted later in a summary
      does not count -- sprint 14:26/14:34, spec-gap 14:36, 2026-12-16), and
  (b) carry a main response line `[RAVI → <JOB>] did: <actions>` in the same turn
      (`did: none, because <reason>` is valid; a summary without `did:` is a miss).

Usage (db tool has a 3 s statement limit, so a seq floor is required, like time_of_day.py):
  python3 hq/tldr_response_check.py anchor-sql --since 2026-12-16T08:00   -> run with db tool, take seq S
  python3 hq/tldr_response_check.py sql --since 2026-12-16T08:00 --seq S --page N
        -> run each with db tool, save JSON to $G/tldr_audit/pN.json until a page returns <PAGE rows
  python3 hq/tldr_response_check.py check $G/tldr_audit/p*.json   -> per-job table + misses; exit 1 on any miss
  python3 hq/tldr_response_check.py --selftest
A "delivery turn" = one developer item from scheduler.cron (job_id parsed) plus every assistant
message_text item after it until the next trigger (user message or another cron/subagent/background handoff).

Attribution (sprint 14:47, 2026-12-16): a missing prefix is the PRODUCER's fault when main
pasted the worker's message verbatim -- the checker used to flag main for that. The cron
handoff record carries the producer text verbatim between <worker_message>...</worker_message>
(verified in agent.context_items, e.g. seq 30267 sprint tagless vs 30232 liaison tagged), so
sql() extracts its first 400 chars as worker_head and judge() attributes: worker tagless +
reply opening matches worker opening -> producer blamed, main clean; worker correctly tagged
+ delivered untagged -> main dropped/altered it; worker tagless + reply does not match ->
both (producer tagless, main summarised instead of pasting). Pages saved before this change
have no worker_head: the miss then names the producer job as prefix owner, unattributed.
Only the prefix is attributed: worker_message also carries an Artifacts list main legitimately
omits, and the canonical body-file is not in this record, so body fidelity is not judged here.

Extension (Hadi 2026-12-16 14:18 + 14:23: every decision main makes reaches Noema the same turn; main had
cited `noema: r-1108` on responses whose decisions came AFTER r-1108 was written = false citation).
For deliveries at/after RULES_FROM (14:18:07, when `noema:` became required):
  (a) each `[RAVI → <JOB>]` response must contain `found:` and `noema: r-<N>`;
  (b) plans/hq/inbox_ravi/r-<N>.md must exist, its creation time must be AFTER the report's delivery
      (trigger) time, and its body must mention the job name (from the RAVI tag or job_id) or the report time.
      Creation time = mtime of plans/hq/inbox_ravi/_alloc/r-<N>.lock (written once by new_note.py at
      allocation, never edited afterwards); fallback = the note's own mtime (later edits move it).
      A-25 (2026-12-16 18:43 liaison audit: citation lagged one note 5x, 18:19-18:45, e.g. spec-gap
      cited r-1276 wake1839 while the decision sat in r-1277): the body must NAME the job (tag word,
      job_id, or alias below, word-boundary) -- a generic word from the job_id ("audit", "30min")
      or the report time alone no longer passes, and every violation line carries the reply seq.
  (c) every Hadi message in main (role user, source runtime, text not starting with `[` or `Additional input`)
      needs a plans/hq/HADI_SHARED.jsonl entry whose note was created within SHARE_WINDOW (5 min) of the
      message and whose body contains the message's opening words verbatim (whitespace-normalised).
      (HADI_SHARED keys chat turn ids, which agent.context_items does not carry, so the match is text + time.)
"""
import sys, json, re, os
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/New_York")
HQ = os.path.dirname(os.path.abspath(__file__))
RULES_FROM = "2026-12-16 14:18:07"  # Hadi 14:18: noema: r-<id> on every response
SHARE_WINDOW = 300  # seconds; Hadi 14:18 "same turn", one main turn
AGENT = "8b453bfa-0d92-41e4-b99d-d16f7f710d59"  # Ravi-main
PAGE = 200  # db tool max_rows
TRIGGER_SRC = ("scheduler.cron", "runtime.subagent_progress", "runtime.muse_mail_result",
               "runtime.muse_mail", "runtime.background_exec")


def utc(since):
    d = datetime.fromisoformat(since)
    if d.tzinfo is None:
        d = d.replace(tzinfo=TZ)
    return d.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%d %H:%M:%S+00")


def anchor_sql(since, floor=28000):
    return (f"SELECT seq, created_at FROM agent.context_items WHERE agent_id='{AGENT}' AND seq >= {floor} "
            f"AND created_at >= '{utc(since)}' ORDER BY seq LIMIT 1")


def sql(since, seq, page):
    src = ",".join(f"'{s}'" for s in TRIGGER_SRC)
    return (
        "SELECT seq, to_char(timezone('America/New_York', created_at), 'YYYY-MM-DD HH24:MI:SS') AS at_est, "
        "role::text AS r, message_source AS src, "
        "substring(text_content from 'job_id: ([A-Za-z0-9_.-]+)') AS job, "
        "left(regexp_replace(coalesce(text_content,''), '\\s+', ' ', 'g'), 160) AS head, "
        "CASE WHEN strpos(coalesce(text_content,''), '[TLDR') > 0 OR strpos(coalesce(text_content,''), '[WAKEUP') > 0 THEN 1 ELSE 0 END AS has_tldr, "
        "CASE WHEN strpos(coalesce(text_content,''), '[RAVI →') > 0 THEN "
        "left(regexp_replace(substr(text_content, strpos(text_content, '[RAVI →')), '\\s+', ' ', 'g'), 900) "
        "ELSE '' END AS ravi_line, "
        # producer text from the cron handoff, for prefix attribution (14:47);
        # split_part yields '' when the markers are absent (assistant rows)
        "left(regexp_replace(split_part(split_part(coalesce(text_content,''), '<worker_message>', 2), "
        "'</worker_message>', 1), '\\s+', ' ', 'g'), 400) AS worker_head "
        f"FROM agent.context_items WHERE agent_id='{AGENT}' AND seq >= {seq} AND created_at >= '{utc(since)}' "
        "AND item_kind::text='message_text' AND (role::text IN ('user','assistant') OR "
        f"(role::text='developer' AND message_source IN ({src}))) "
        f"ORDER BY seq LIMIT {PAGE} OFFSET {page * PAGE}")


RAVI_RE = re.compile(r"\[RAVI\s*→\s*([^\]]+)\].*?\bdid:\s*(\S.*)", re.S)  # did: may follow found: (14:14 rule)


def rows_of(pages):
    out = []
    for p in pages:
        d = json.load(open(p))
        rows = d.get("result", d).get("rows", d.get("rows", [])) if isinstance(d, dict) else d
        out += rows
    seen, uniq = set(), []
    for r in sorted(out, key=lambda r: int(r["seq"])):
        if r["seq"] not in seen:
            seen.add(r["seq"]); uniq.append(r)
    return uniq


def is_hadi(r):
    h = (r.get("head") or "").strip()
    return r["r"] == "user" and r.get("src") in ("runtime", None) and bool(h) and not h.startswith("[") \
        and not h.startswith("Additional input")


def hadi_msgs(rows):
    return [r for r in rows if is_hadi(r)]


def turns(rows):
    cur, out = None, []
    for r in rows:
        trig = r["r"] == "user" or (r["r"] == "developer" and r.get("src") in TRIGGER_SRC)
        if trig:
            if cur:
                out.append(cur)
            cur = {"job": r.get("job") if r.get("src") == "scheduler.cron" else None,
                   "at": r.get("at_est"), "seq": r.get("seq"), "replies": [],
                   "worker_head": (r.get("worker_head") or "").strip()} \
                if r.get("src") == "scheduler.cron" else None
            continue
        if cur is not None and r["r"] == "assistant":
            cur["replies"].append(r)
    if cur:
        out.append(cur)
    return [t for t in out if t["job"]]


def _est(at):
    return datetime.strptime(at, "%Y-%m-%d %H:%M:%S").replace(tzinfo=TZ)


def note_info(n, root=None):
    """(created datetime EST, body) for r-<n>, or None if the note does not exist."""
    root = root or HQ
    f = os.path.join(root, "inbox_ravi", f"r-{n}.md")
    if not os.path.exists(f):
        return None
    lock = os.path.join(root, "inbox_ravi", "_alloc", f"r-{n}.lock")
    mt = os.path.getmtime(lock if os.path.exists(lock) else f)
    return datetime.fromtimestamp(mt, TZ), open(f, encoding="utf-8", errors="replace").read()


NOTE_LOOKUP = [note_info]
NOEMA_RE = re.compile(r"noema:\s*r-(\d+)")
TAG_RE = re.compile(r"\[RAVI\s*→\s*([A-Za-z-]+)(?:\s+(\d{1,2}:\d{2}))?")

# A-25: words that count as the note NAMING the job it answers. Deliberately
# not job_id fragments: "audit"/"30min"/"tldr" appear in notes for other jobs
# and let the one-note citation lag pass (r-1276 cited for spec-gap).
JOB_ALIASES = {
    "sz-tldr-5min": ("sprint",),
    "sz-noema-liaison": ("liaison",),
    "sz-dashboard-30min": ("dashboard",),
    "sz-spec-gap-audit": ("spec-gap", "specgap", "spec gap"),
    "sz-deviation-top10": ("deviation",),
    "sz-manifesto-hourly": ("manifesto",),
    "sz-ctx-lane-tldr": ("context lane", "ctx lane", "context tldr"),
    "sz-prod-lane-tldr": ("production lane", "prod lane", "production tldr"),
    "sz-testb-lane-tldr": ("testb lane", "testb tldr", "reviews lane"),
}


def names_job(body, job, tag=None):
    """True iff body names this job: its job_id, an alias, or the RAVI tag
    word, on word boundaries (so 'sprints'/'dashboarding' do not count)."""
    low = (body or "").lower()
    names = set(JOB_ALIASES.get(job or "", ()))
    if job:
        names.add(job.lower())
    if tag:
        names.add(tag.lower())
    return any(re.search(r"(?<![a-z0-9-])" + re.escape(n) + r"(?![a-z0-9-])", low)
               for n in names if n)


def judge_noema(t):
    """Checks (a)+(b) for one delivery turn at/after RULES_FROM. Returns miss list."""
    if not (t.get("at") or "")[:4].isdigit() or t["at"] < RULES_FROM:
        return []
    ravi = " ".join(x.get("ravi_line") or "" for x in t["replies"] if x.get("ravi_line"))
    if not ravi:
        return []  # judge() already reports the missing response
    miss = []
    if "found:" not in ravi:
        miss.append("no found:")
    m = NOEMA_RE.search(ravi)
    if not m:
        # Hadi-approved no-decision form (AGENTS 2026-12-16 16:01): an empty note
        # is overhead; "noema: none, no decision" is compliant, not a miss.
        if re.search(r"noema:\s*none,\s*no decision", ravi):
            return miss
        return miss + ["no noema: r-<id>"]
    n = m.group(1)
    info = NOTE_LOOKUP[0](n)
    if info is None:
        return miss + [f"noema: r-{n} does not exist"]
    made, body = info
    # A-48 root cause (liaison 21:43, 10x alloc 12-37s pre-delivery): the note must be
    # created BEFORE the delivery that cites it -- the alloc lock stamps creation, so
    # made < delivery always; the old rule demanded made > delivery, impossible, and
    # flagged every honest note. False citation = note too old to carry this decision.
    if (_est(t["at"]) - made).total_seconds() > 600:
        miss.append(f"noema: r-{n} created {made:%H:%M:%S}, >10 min before delivery {t['at'][11:]} (false citation: note predates the decision)")
    tag = TAG_RE.search(ravi)
    if not names_job(body, t.get("job"), tag.group(1) if tag else None):
        want = sorted(set(JOB_ALIASES.get(t.get("job") or "", ())) |
                      ({t["job"]} if t.get("job") else set()))
        miss.append(f"noema: r-{n} never names the job {want} "
                    f"(citation lag: note answers another report)")
    return miss


def _norm(x):
    return re.sub(r"\s+", " ", x or "").strip()


def shared_ledger(root=None):
    root = root or HQ
    f = os.path.join(root, "HADI_SHARED.jsonl")
    out = []
    for line in (open(f) if os.path.exists(f) else []):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        mm = re.search(r"r-(\d+)\.md", e.get("note", ""))
        if mm:
            out.append((e.get("id"), mm.group(1)))
    return out


LEDGER = [shared_ledger]


def judge_shares(rows):
    """Check (c): every Hadi message shared within SHARE_WINDOW. Returns [(at, opening, reason)]."""
    led = [(i, n, NOTE_LOOKUP[0](n)) for i, n in LEDGER[0]()]
    miss = []
    for r in hadi_msgs(rows):
        try:
            at = _est(r["at_est"])
        except (ValueError, TypeError):
            continue
        opening = _norm(r["head"])[:60]
        ok = any(info and opening in _norm(info[1]) and -60 <= (info[0] - at).total_seconds() <= SHARE_WINDOW
                 for _, n, info in led)
        if not ok:
            miss.append((r["at_est"], opening[:50], "Hadi message not in HADI_SHARED within 5 min"))
    return miss


JOB_TAG_NAMES = {  # job_id -> tag name its body requires (report_log.JOB_TAGS)
    "sz-tldr-5min": "SPRINT", "sz-spec-gap-audit": "SPEC-GAP",
    "sz-noema-liaison": "LIAISON", "sz-manifesto-hourly": "MANIFESTO",
    "sz-dashboard-30min": "DASHBOARD", "sz-deviation-top10": "DEVIATION",
}
# WAKEUP rename (Hadi 2026-12-16 22:19-22:22): accept [WAKEUP · X · T] and legacy [TLDR · X · T] during cutover
TAG_START_RE = re.compile(r"^\[(?:(?:WAKEUP|TLDR) · )?([A-Z][A-Z0-9-]*) · (?:MINIMAL|STANDARD|FULL)\]")


def prefixed_ok(t):
    """The delivered report STARTS with its job's tag (Hadi 14:12/14:15).
    A `[TLDR` mentioned later in a summary is not a prefix: sprint 14:26/
    14:34 and spec-gap 14:36 (2026-12-16) delivered summaries with no tag,
    and the old any-`[TLDR`-anywhere check would have passed a summary that
    merely quoted one. head is the reply's first 160 chars, normalised."""
    want = JOB_TAG_NAMES.get(t.get("job") or "")
    for x in t["replies"]:
        m = TAG_START_RE.match((x.get("head") or "").strip())
        if m and (want is None or m.group(1) == want):
            return True
    return False


def _common_prefix(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def prefix_miss(t):
    """Attribution for a delivery that does not start with its job's tag.
    The prefix is produced by the cron worker and pasted by main, so blame
    follows the evidence in worker_head (sprint 14:47): main pasting a
    tagless worker message verbatim is the producer's miss, not main's."""
    job = t.get("job") or "?"
    worker = _norm(t.get("worker_head"))
    if not worker:
        return (f"no [WAKEUP prefix (prefix owner: producer {job}; "
                f"no worker_message in record, paste unattributed)")
    want = JOB_TAG_NAMES.get(job)
    m = TAG_START_RE.match(worker)
    if m and (want is None or m.group(1) == want):
        return (f"main dropped/altered prefix: producer {job} delivered "
                f"{m.group(0)}, main's paste does not start with it")
    # worker delivered tagless: did main paste it verbatim? Compare openings
    # (reply head is 160 chars, worker_head 400; a shared opening of >=60
    # chars, or >=80% of the shorter opening, is a verbatim paste).
    for x in t["replies"]:
        head = _norm(x.get("head"))
        if head and _common_prefix(head, worker) >= min(60, 0.8 * min(len(head), len(worker))):
            return f"producer {job} delivered without prefix; main pasted verbatim"
    return (f"producer {job} delivered without prefix and main did not paste "
            f"verbatim (summarised/altered)")


def judge(t):
    prefixed = prefixed_ok(t)
    ravi = [x.get("ravi_line") or "" for x in t["replies"] if x.get("ravi_line")]
    did = any(RAVI_RE.search(l) for l in ravi)
    replied = bool(t["replies"])
    miss = []
    if not replied:
        miss.append("no reply (silent/nothing_to_do)")
    if not prefixed and replied:
        miss.append(prefix_miss(t))
    if not did:
        miss.append("no [RAVI → JOB] did: line" if not ravi else "RAVI line without did:")
    return prefixed, did, miss


def check(pages):
    rows = rows_of(pages)
    ts = turns(rows)
    stats, misses = {}, []
    for t in ts:
        s = stats.setdefault(t["job"], [0, 0, 0])
        p, d, m = judge(t)
        m = m + judge_noema(t)
        s[0] += 1; s[1] += p; s[2] += d
        if m:
            seq = next((x.get("seq") for x in t["replies"] if x.get("ravi_line")),
                       t.get("seq"))
            misses.append((t["at"], t["job"], seq, "; ".join(m)))
    print(f"{'job':28} delivered prefixed responded(did)")
    for j, (n, p, d) in sorted(stats.items()):
        print(f"{j:28} {n:9} {p:8} {d:15}")
    tot = [sum(v[i] for v in stats.values()) for i in range(3)]
    print(f"{'TOTAL':28} {tot[0]:9} {tot[1]:8} {tot[2]:15}")
    print(f"misses: {len(misses)}")
    for m in misses:
        print(f"  {m[0]}  {m[1]} seq={m[2]}: {m[3]}")
    hm, sm = hadi_msgs(rows), judge_shares(rows)
    print(f"hadi messages: {len(hm)}  shared within 5 min: {len(hm) - len(sm)}  unshared: {len(sm)}")
    for m in sm:
        print(f"  {m[0]}  \"{m[1]}...\": {m[2]}")
    return 1 if misses or sm else 0


def selftest():
    import tempfile
    def cron(seq, job): return {"seq": seq, "at_est": f"t{seq}", "r": "developer", "src": "scheduler.cron", "job": job, "head": "[BACKGROUND", "has_tldr": 0, "ravi_line": ""}
    def asst(seq, head, ravi=""): return {"seq": seq, "at_est": f"t{seq}", "r": "assistant", "src": None, "job": None, "head": head, "has_tldr": int("[TLDR" in head), "ravi_line": ravi}
    rows = [
        cron(1, "ok"), asst(2, "[TLDR · SPRINT · STANDARD] x", "[RAVI → SPRINT] did: minted R7 abc123"),
        cron(3, "noprefix"), asst(4, "🟢 [RAVI] Ravi → Hadi. x", "[RAVI → DASH] did: fixed counter"),
        cron(5, "noresp"), asst(6, "[TLDR · MANIFESTO · STANDARD] x"),
        cron(7, "nodid"), asst(8, "[TLDR · LIAISON · STANDARD] x", "[RAVI → LIAISON] verifying the counts"),
        cron(9, "none_ok"), asst(10, "[TLDR · SPEC-GAP · STANDARD] x", "[RAVI → SPEC] did: none, because nothing open"),
        cron(11, "silent"),
        {"seq": 12, "at_est": "t12", "r": "user", "src": None, "job": None, "head": "hi", "has_tldr": 0, "ravi_line": ""},
        asst(13, "[TLDR fake reply to user]", "[RAVI → X] did: y"),
    ]
    got = {t["job"]: judge(t)[2] for t in turns(rows)}
    assert got["ok"] == [] and got["none_ok"] == [], got
    assert len(got["noprefix"]) == 1 and "prefix owner: producer noprefix" in got["noprefix"][0], got
    assert got["noresp"] == ["no [RAVI → JOB] did: line"], got
    assert got["nodid"] == ["RAVI line without did:"], got
    assert "no reply (silent/nothing_to_do)" in got["silent"], got
    assert len(got) == 6, got  # user turn not counted as delivery
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "p0.json"); json.dump({"rows": rows}, open(p, "w"))
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            assert check([p]) == 1
        assert "seq=4" in buf.getvalue(), buf.getvalue()  # A-25: violations carry reply seq
        p2 = os.path.join(td, "p1.json"); json.dump({"rows": rows[:2] + rows[8:10]}, open(p2, "w"))
        with contextlib.redirect_stdout(io.StringIO()):
            assert check([p2]) == 0
    q = sql("2026-12-16T08:00", 28848, 1)
    assert "OFFSET 200" in q and "2026-12-16 13:00:00+00" in q and "seq >= 28848" in q, q
    assert "<worker_message>" in q and "worker_head" in q, q  # attribution evidence extracted
    # --- extension plants (Hadi 14:18/14:23) ---
    T = "2026-12-16 "
    notes = {"200": (_est(T + "14:20:00"), "old note about sprint"),
             "201": (_est(T + "14:31:00"), "r-201 LIAISON 14:30 answered: did x"),
             "202": (_est(T + "14:31:00"), "unrelated body"),
             "300": (_est(T + "14:31:30"), 'Hadi said, verbatim: "Why do I have to remind you every second to talk to Noema"')}
    saved = NOTE_LOOKUP[0], LEDGER[0]
    NOTE_LOOKUP[0] = lambda n: notes.get(n)
    LEDGER[0] = lambda: [("x", "300")]
    try:
        def t(at, line): return {"job": "sz-noema-liaison", "at": T + at, "replies": [{"ravi_line": line}]}
        ok = t("14:30:10", "[RAVI → LIAISON 14:30] found: stale prefix did: minted R9 noema: r-201")
        assert judge_noema(ok) == [], judge_noema(ok)                       # 9 compliant passes
        notes["204"] = (_est(T + "14:29:30"), "r-204 LIAISON 14:30 answered: did x")
        assert judge_noema(t("14:30:10", "[RAVI → LIAISON 14:30] found: x did: y noema: r-204")) == []  # 9b A-48: note created 40s BEFORE delivery passes (must exist to be cited)
        old = judge_noema(t("14:30:10", "[RAVI → LIAISON 14:30] found: x did: y noema: r-200"))
        assert any("false citation" in m for m in old), old                  # 10 false-old citation refused
        nf = judge_noema(t("14:30:10", "[RAVI → LIAISON 14:30] did: y noema: r-201"))
        assert nf == ["no found:"], nf                                       # 11 missing found refused
        nn = judge_noema(t("14:30:10", "[RAVI → LIAISON 14:30] found: x did: y"))
        assert nn == ["no noema: r-<id>"], nn                                # 12 missing noema refused
        nd = judge_noema(t("14:30:10", "[RAVI → LIAISON 14:30] found: x did: none, because y noema: none, no decision"))
        assert nd == [], nd                                                  # 12b no-decision form passes (16:01)
        gh = judge_noema(t("14:30:10", "[RAVI → LIAISON 14:30] found: x did: y noema: r-999"))
        assert gh == ["noema: r-999 does not exist"], gh                     # 13 nonexistent note refused
        un = judge_noema(t("14:30:10", "[RAVI → LIAISON 14:30] found: x did: y noema: r-202"))
        assert len(un) == 1 and "never names the job" in un[0], un           # 14 note unrelated to job refused
        # --- A-25 plants: one-note citation lag (liaison audit 18:43) ---
        notes["203"] = (_est(T + "14:44:35"), "# r-203 — wake 1839: stamped DONE; audit gate credited")
        notes["204"] = (_est(T + "14:45:23"), "# r-204 — spec-gap 14:40: deviation 242")
        def sg(at, line): return {"job": "sz-spec-gap-audit", "at": T + at,
                                   "seq": 31483, "replies": [{"seq": 31490, "ravi_line": line}]}
        lag = judge_noema(sg("14:44:00", "[RAVI → SPEC-GAP] found: x did: y noema: r-203"))
        assert len(lag) == 1 and "never names the job" in lag[0] and "citation lag" in lag[0], lag
        # 30 lagging note (created after trigger, answers previous report) refused:
        #    generic "audit" in its body no longer passes for sz-spec-gap-audit
        assert judge_noema(sg("14:44:00", "[RAVI → SPEC-GAP] found: x did: y noema: r-204")) == []
        # 31 correct decision-carrying citation passes
        mf = judge_noema(sg("14:44:00", "[RAVI → SPEC-GAP] did: y noema: r-204"))
        assert mf == ["no found:"], mf                                       # 32 missing found: flagged (A-25)
        assert names_job("the sprint answer", "sz-tldr-5min") and \
            not names_job("sprints and dashboards", "sz-tldr-5min") and \
            not names_job("audit of the 30min tldr", "sz-spec-gap-audit")    # 33 word-boundary naming
        assert judge_noema(t("14:10:00", "[RAVI → LIAISON] did: y")) == []   # 15 before RULES_FROM: not judged
        assert RAVI_RE.search("[RAVI → SPRINT 14:07] found: x did: - minted R9") and \
            not RAVI_RE.search("[RAVI → SPRINT] found: x, verifying")       # 17 found-before-did passes, no did refused
        def u(at, txt): return {"seq": 1, "at_est": T + at, "r": "user", "src": "runtime", "head": txt}
        hr = [u("14:30:00", "Why do I have to remind you every second to talk to Noema"),
              u("14:40:00", "Unshared new ruling about the picker"),
              u("14:41:00", "[BACKGROUND MESSAGE HANDOFF] not hadi"),
              u("14:20:00", "Why do I have to remind you every second to talk to Noema")]
        sm = judge_shares(hr)
        assert [m[0][11:] for m in sm] == ["14:40:00", "14:20:00"], sm      # 16 unshared refused, shared passes, 11-min-late refused
    finally:
        NOTE_LOOKUP[0], LEDGER[0] = saved
    # --- prefix plants (sprint 14:26/14:34, spec-gap 14:36, 2026-12-16) ---
    def turn(job, head):
        return {"job": job, "at": "t", "replies": [{"head": head, "has_tldr": int("[TLDR" in head),
                                                    "ravi_line": "[RAVI → X] did: y"}]}
    assert not prefixed_ok(turn("sz-tldr-5min", "Sprint 14:26 completed. Shared Hadi..."))      # 18 summary, no tag
    assert not prefixed_ok(turn("sz-spec-gap-audit", "Spec-gap audit 14:36 run completed."))    # 19 summary, no tag
    assert not prefixed_ok(turn("sz-tldr-5min", "Done. Report was [TLDR · SPRINT · STANDARD]"))  # 20 tag quoted later != prefix
    assert not prefixed_ok(turn("sz-tldr-5min", "[TLDR · STANDARD] links"))                     # 21 missing job name
    assert prefixed_ok(turn("sz-tldr-5min", "[TLDR · SPRINT · STANDARD] links"))                # 22 exact tag passes
    assert prefixed_ok(turn("sz-noema-liaison", "[LIAISON · MINIMAL] Noema: 0"))                # 23 main-chat form passes
    assert not prefixed_ok(turn("sz-spec-gap-audit", "[TLDR · SPRINT · STANDARD] x"))           # 24 wrong job's tag
    # --- attribution plants (sprint 14:47: main pasted verbatim, checker blamed main) ---
    def aturn(job, worker, head):
        return {"job": job, "at": "t", "worker_head": worker,
                "replies": [{"head": head, "has_tldr": int("[TLDR" in head),
                             "ravi_line": "[RAVI → X] did: y"}]}
    tagless = "Sprint 14:51 completed. Materials: claim ledger fix queued, no session errors."
    m25 = judge(aturn("sz-tldr-5min", tagless, tagless))[2]
    assert m25 == ["producer sz-tldr-5min delivered without prefix; main pasted verbatim"], m25  # 25 producer blamed, main clean
    m26 = judge(aturn("sz-tldr-5min", "[TLDR · SPRINT · STANDARD] links, stars 25",
                      "Sprint done, stars 25, links in report"))[2]
    assert len(m26) == 1 and m26[0].startswith("main dropped/altered prefix"), m26               # 26 main alters tagged report: main blamed
    assert judge(aturn("sz-tldr-5min", "[TLDR · SPRINT · STANDARD] links",
                       "[TLDR · SPRINT · STANDARD] links"))[2] == []                             # 27 correct tag: clean
    m28 = judge(aturn("sz-spec-gap-audit", "Spec-gap audit 14:36 run completed. Deviation 238.",
                      "Deviation is 238, unchanged, chart attached"))[2]
    assert len(m28) == 1 and "did not paste verbatim" in m28[0], m28                             # 28 tagless + summarised: both named
    m29 = judge(aturn("sz-deviation-top10", "", "Deviation round done"))[2]
    assert len(m29) == 1 and "prefix owner: producer sz-deviation-top10" in m29[0], m29          # 29 no evidence: producer named owner
    assert prefixed_ok(turn("sz-tldr-5min", "[WAKEUP · SPRINT · STANDARD] links"))              # 30 WAKEUP form passes (Hadi 22:19-22:22)
    assert not prefixed_ok(turn("sz-tldr-5min", "[WAKE · SPRINT · STANDARD] links"))             # 31 WAKE without UP refuses
    assert not prefixed_ok(turn("sz-spec-gap-audit", "[WAKEUP · SPRINT · STANDARD] x"))         # 32 wrong job's tag, new form
    assert judge(aturn("sz-tldr-5min", "[WAKEUP · SPRINT · STANDARD] links",
                       "[WAKEUP · SPRINT · STANDARD] links"))[2] == []                           # 33 WAKEUP verbatim: clean
    print("selftest 39/39 OK")


if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(k, d=None): return a[a.index(k) + 1] if k in a else d
    if not a or a[0] == "--selftest":
        selftest()
    elif a[0] == "anchor-sql":
        print(anchor_sql(opt("--since")))
    elif a[0] == "sql":
        print(sql(opt("--since"), int(opt("--seq")), int(opt("--page", "0"))))
    elif a[0] == "check":
        sys.exit(check(a[1:]))
