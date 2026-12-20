#!/usr/bin/env python3
"""D16 draft: validate one OPS-LANE-TLDR + OPS-LANE-RESPOND pair.

Checks (exit 1 on any failure):
- response decision/flow exact shapes (OPS-LANE-RESPOND v5 regexes) and
  accept <=> flow none;
- one a<k> line per numbered TLDR action, in order;
- session-id inequality: TLDR `session:` vs response `session:` must both
  be present and differ, and each named session-log path must exist
  (D16, DESIGN_LOG; Noema n-2008 caveat: self-reported id raises the bar,
  log-path binding stops a copied id without its log).
Session fields are not in the types yet, so absence is a failure only with
--strict-session; same-id is always a failure. Wiring into the RESPOND
deliverable check rides the next type bump (agreed order n-2025/r-952).
"""
import argparse, os, re, sys, tempfile

DECISION = re.compile(r"accept|blocked — .{10,}|rerun — .{10,}")
FLOW = re.compile(r"none|redo \S+-R|reactivated \S+|escalated .{3,}")
# MAIN-0441: lane jobcommit id families: TLDR-<HHMM> (Context), TLDR-B<HHMM> (TestB), TLDR-P<HHMM>
# (Production), each optionally with a batch letter; documented in lanes/*.md and the lane cron bodies.
TLDR_ID = r"TLDR-[BP]?[0-9]{4}[a-z]?"
# v11 (r8-2): done cites its jobcommit job id (done queued <JOBID> / done
# <JOBID>, any family except an invented TLDR-X); old bare queued/sha forms
# still pass this mirror during the transition (resp_bind_check refuses
# them; tightening parked in job_types/_later/OPS-LANE-RESPOND.md).
JOBID = r"(?!TLDR-(?![BP]?[0-9]{4}[a-z]?$))[A-Za-z][A-Za-z0-9]*(-[A-Za-z0-9]+)+"
A_LINE = re.compile(r"a(\d+): (done (queued( " + JOBID + r")?|" + TLDR_ID + r"|[0-9a-f]{12,40}|" + JOBID + r")|routed .{3,})")

def field(text, key):
    return [l[len(key) + 2:].strip() for l in text.splitlines() if l.startswith(key + ": ")]

def _read(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return None

def check_pair(tldr_text, resp_text, strict_session=False, exists=os.path.exists, tldr_path="", read_text=None, resp_path=""):
    errs = []
    # Bound values (OPS-LANE-RESPOND v9; wake0243): picked/tldr_commit copy
    # the TLDR lines exactly, session_log names the derived worker log,
    # agent_session differs from worker_session. Context 0240/0250 resp
    # passed shape-only gates with all three wrong.
    for rk, tk in (("picked", "picked"), ("tldr_commit", "commit")):
        rv, tv = field(resp_text, rk), field(tldr_text, tk)
        if len(rv) != 1:
            errs.append(f"resp needs exactly one {rk}: line (found {len(rv)})")
        elif len(tv) != 1:
            errs.append(f"TLDR needs exactly one {tk}: line (found {len(tv)})")
        elif rv[0] != tv[0]:
            errs.append(f"resp {rk} {rv[0]!r} != TLDR {tk} {tv[0]!r} (exact copy)")
    ag, wk = field(resp_text, "agent_session"), field(tldr_text, "worker_session")
    # queueR377: duplicate bound session lines slipped -- a second
    # worker_session naming the agent (or a second session: line naming
    # the other side) passed, and len(wk)!=1 also skipped the log
    # first-line binding below. Exactly one non-empty each, fail closed.
    if len(ag) != 1 or not ag[0]:
        errs.append(f"resp needs exactly one non-empty agent_session: line (found {len(ag)})")
    if len(wk) != 1 or not wk[0]:
        errs.append(f"WAKEUP needs exactly one non-empty worker_session: line (found {len(wk)})")
    elif len(ag) == 1 and ag[0] == wk[0]:
        errs.append("D16: agent_session == worker_session (layer crossing)")
    slog = field(resp_text, "session_log")
    if len(slog) != 1:
        errs.append(f"resp needs exactly one session_log: line (found {len(slog)})")
    elif tldr_path:
        m = re.search(r"(hq/lane_(?:tldr|wakeup)/[^/]+/[^/]+)\.md$", tldr_path)
        if m and slog[0] != "plans/" + m.group(1) + ".session.log":
            errs.append(f"resp session_log {slog[0]!r} != worker log {'plans/' + m.group(1) + '.session.log'!r}")
    dec, flow = field(resp_text, "decision"), field(resp_text, "flow")
    if len(dec) != 1 or not DECISION.fullmatch(dec[0] if dec else ""):
        errs.append(f"decision shape refuses: {dec!r} (want accept | blocked — … | rerun — …)")
    if len(flow) != 1 or not FLOW.fullmatch(flow[0] if flow else ""):
        errs.append(f"flow shape refuses: {flow!r}")
    if dec and flow and (dec[0] == "accept") != (flow[0] == "none"):
        errs.append("accept requires flow none; blocked/rerun requires a non-none flow")
    acts = re.findall(r"^([0-9]+)\. ", tldr_text.split("\nactions:\n", 1)[1], re.M) \
        if "\nactions:\n" in tldr_text else []
    if [int(a) for a in acts] != list(range(1, len(acts) + 1)):
        errs.append(f"WAKEUP actions numbered {acts}, want 1..{len(acts)} in order")
    alines = [l for l in resp_text.splitlines() if re.match(r"a[0-9]+: ", l)]
    if len(alines) != len(acts) or any(
            not A_LINE.fullmatch(alines[i]) or int(A_LINE.fullmatch(alines[i]).group(1)) != i + 1
            for i in range(len(alines))):
        errs.append(f"a-lines {len(alines)} do not match {len(acts)} TLDR actions in order/shape")
    ts, rs = field(tldr_text, "session"), field(resp_text, "session")
    if len(ts) > 1 or len(rs) > 1:
        errs.append(f"D16: duplicate session: lines (WAKEUP {len(ts)}, resp {len(rs)})")
    if ts and rs and ts[0].split() and rs[0].split() and ts[0].split()[0] == rs[0].split()[0]:
        errs.append("D16: worker and agent session ids are the same (layer crossing)")
    elif strict_session and not (ts and rs):
        errs.append("D16: session: line missing on TLDR or response")
    for label, vals in (("tldr", ts), ("resp", rs)):
        for v in vals:
            m = re.search(r"(\S+\.session\.log)", v)
            if m and not exists(m.group(1)):
                errs.append(f"D16: {label} session log path does not exist: {m.group(1)}")
    # First-line binding (OPS-LANE-RESPOND v6/v7, TLDR step 3): each log's
    # FIRST line is exactly `session_id: <that side's id>`, no second
    # session_id line. Context 0300/0310 resp logs lacked it and this gate
    # still passed (existence only) — the check the type promises was absent
    # here [L:engine]. Logs are derived from the TLDR path, same folder.
    if tldr_path.endswith(".md"):
        stem = tldr_path[:-3]
        reader = read_text or _read
        # sprint0027 (n-2775/n-2776): agent log derives from the RESP
        # file stem, not the shared report stem, so side-disjoint
        # TEST-<instance>-resp.md copies answering one report never share
        # <stamp>-resp.session.log. Normal <stamp>-resp.md is unchanged;
        # no resp_path (legacy callers) keeps the old derivation.
        rstem = resp_path[:-3] if resp_path.endswith(".md") else stem + "-resp"
        for label, log_path, ids in (("worker", stem + ".session.log", wk),
                                     ("agent", rstem + ".session.log", ag)):
            if len(ids) != 1:
                continue
            text = reader(log_path)
            if text is None:
                errs.append(f"D16: {label} session log missing: {log_path}")
                continue
            lines = text.splitlines()
            if not lines or lines[0].strip() != f"session_id: {ids[0]}":
                errs.append(f"D16: {label} log first line is not 'session_id: {ids[0]}': {log_path}")
            if sum(1 for l in lines if l.startswith("session_id:")) != 1:
                errs.append(f"D16: {label} log needs exactly one session_id line: {log_path}")
    # C406/A-1206 stamp-vs-seal mirror (ops_checks lane-pair is the
    # RESPOND deliverable path; this keeps the pair checker honest too).
    if re.search(r"^stamps: ", tldr_text, re.M):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import stamp_seal_gate
        reader = read_text or _read
        pm = stamp_seal_gate.PICKED.search(tldr_text)
        inst = None
        if pm and pm.group(1) != "none" and tldr_path:
            cand = os.path.normpath(os.path.join(
                os.path.dirname(os.path.abspath(tldr_path)),
                "..", "..", "..", "job_instances", pm.group(1) + ".md"))
            inst = reader(cand)
            if inst is None:
                inst = stamp_seal_gate.resolve_instance(tldr_path, tldr_text)
        errs.extend(stamp_seal_gate.check(tldr_text, inst))
    return errs

WAKE_RX = re.compile(r"^(\d{8}-\d{4})\.md$")
def census(names_by_lane):
    """Missing-resp census (watchdog1813): pair check validates pairs that
    exist; nothing counted pairs that never happened, so Reviews sat at
    5 wakes / 0 resps and Forward 4 recent missing, visible only in prose.
    A wake is debt when a LATER wake in the same lane exists (the newest
    wake may still be awaiting its resp); xreview files are not wakes."""
    rows = []
    for lane in sorted(names_by_lane):
        names = set(names_by_lane[lane])
        wakes = sorted(m.group(1) for n in names if (m := WAKE_RX.match(n)))
        debt = [w for w in wakes[:-1] if w + "-resp.md" not in names]
        pending = wakes[-1:] if wakes and wakes[-1] + "-resp.md" not in names else []
        rows.append((lane, len(wakes), debt, pending))
    return rows

def blocked_lanes(rows):
    """watchdog1828: resp-debt is not just a count -- OPS-LANE-TLDR
    do_not_pick_when makes a lane with debt claim nothing, so debt
    cascades: Reviews 6 wakes/0 resps blocked itself, then Execute
    1819 debt blocked Execute 1825 (picked none) while SUBMITTED work
    waited. A census that prints debt but not the pick-block lets the
    next wake re-derive the mechanism from prose. Blocked = debt
    non-empty (resp missing with a later wake already landed)."""
    return [(lane, debt) for lane, _n, debt, _p in rows if debt]

def census_selftest():
    cases = [
        ("clean lane no debt", {"L": ["20261216-1000.md", "20261216-1000-resp.md", "20261216-1010.md"]}, []),
        ("older missing is debt", {"L": ["20261216-1000.md", "20261216-1010.md", "20261216-1010-resp.md"]}, ["20261216-1000"]),
        ("newest missing is pending not debt", {"L": ["20261216-1000.md", "20261216-1000-resp.md", "20261216-1010.md"]}, []),
        ("xreview not a wake", {"L": ["20261216-1000-xreview-noema.md", "20261216-1010.md", "20261216-1010-resp.md"]}, []),
        ("reviews shape 5/0 debt 4", {"Reviews": [f"20261216-{h}.md" for h in ("1728","1738","1748","1758","1808")]},
         ["20261216-1728","20261216-1738","20261216-1748","20261216-1758"]),
    ]
    # watchdog1828 pick-blocked plants: debt lane blocked, pending-only not
    rows = census({"Reviews": [f"20261216-{h}.md" for h in ("1728","1738","1818")],
                   "Forward": ["20261216-1809.md", "20261216-1809-resp.md", "20261216-1824.md"]})
    assert blocked_lanes(rows) == [("Reviews", ["20261216-1728", "20261216-1738"])], blocked_lanes(rows)
    assert blocked_lanes(census({"L": ["20261216-1000.md"]})) == []
    fails = 0
    for name, inp, want in cases:
        got = census(inp)[0][2]
        print(("PASS " if got == want else "FAIL ") + name + (f" {got}" if got != want else ""))
        fails += got != want
    return fails, len(cases)

def selftest():
    good_t = "picked: X (T@v1)\ncommit: queued TLDR-0150\nworker_session: sess-worker-1\nsession: sess-worker plans/hq/lane_tldr/Context/20261216-0150.session.log\nactions:\n1. do\n2. route\n"
    good_r = "picked: X (T@v1)\ntldr_commit: queued TLDR-0150\nagent_session: sess-agent-1\nsession_log: plans/hq/lane_tldr/Context/20261216-0150.session.log\ndecision: accept\nflow: none\nsession: sess-agent plans/hq/lane_tldr/Context/20261216-0150-resp.session.log\na1: done TLDR-0150\na2: routed owner\n"
    cases = [
        ("clean pair passes", good_t, good_r, True, 0),
        ("accept (landed) refuses", good_t, good_r.replace("decision: accept", "decision: accept (landed)"), True, 1),
        ("same session refuses", good_t, good_r.replace("sess-agent", "sess-worker"), True, 1),
        ("missing session strict refuses", good_t.replace("session: sess-worker plans/hq/lane_tldr/Context/20261216-0150.session.log\n", ""), good_r, True, 1),
        ("missing session lax passes", good_t.replace("session: sess-worker plans/hq/lane_tldr/Context/20261216-0150.session.log\n", ""), good_r.replace("session: sess-agent plans/hq/lane_tldr/Context/20261216-0150-resp.session.log\n", ""), False, 0),
        ("copied id, dead log refuses", good_t, good_r.replace("20261216-0150-resp.session.log", "20990101-0000-resp.session.log"), True, 1),
        ("accept with redo flow refuses", good_t, good_r.replace("flow: none", "flow: redo X-R"), True, 1),
        ("missing a-line refuses", good_t, good_r.replace("a2: routed owner\n", ""), True, 1),
        ("inexact picked refuses", good_t, good_r.replace("picked: X (T@v1)", "picked: X"), True, 1),
        ("inexact tldr_commit refuses", good_t, good_r.replace("tldr_commit: queued TLDR-0150", "tldr_commit: 95d32cf9"), True, 1),
        ("resp-log session_log refuses", good_t, good_r.replace("20261216-0150.session.log\ndecision", "20261216-0150-resp.session.log\ndecision"), True, 1),
        ("missing bound lines refuses", good_t, "decision: accept\nflow: none\na1: done TLDR-0150\na2: routed owner\n", True, 1),
        ("TestB TLDR-B id passes", good_t.replace("TLDR-0150", "TLDR-B0150"), good_r.replace("TLDR-0150", "TLDR-B0150"), True, 0),
        ("Production TLDR-P id passes", good_t.replace("TLDR-0150", "TLDR-P0150a"), good_r.replace("TLDR-0150", "TLDR-P0150a"), True, 0),
        ("unknown TLDR-X family refuses", good_t, good_r.replace("a1: done TLDR-0150", "a1: done TLDR-X0150"), True, 1),
        ("v11 done queued <JOBID> passes", good_t, good_r.replace("a1: done TLDR-0150", "a1: done queued TLDR-0150"), True, 0),
        ("v11 done queued DEV id passes", good_t, good_r.replace("a1: done TLDR-0150", "a1: done queued DEV-0150a"), True, 0),
        ("dup worker_session=agent refuses", good_t + "worker_session: sess-agent-1\n", good_r, True, 1),
        ("dup resp session=worker refuses", good_t, good_r + "session: sess-worker x.session.log\n", True, 1),
        ("dup WAKEUP session=agent refuses", good_t + "session: sess-agent x.session.log\n", good_r, True, 1),
        ("actions numbered 1,3 refuses", good_t.replace("2. route", "3. route"), good_r, True, 1),
        ("actions numbered 2,3 refuses", good_t.replace("1. do", "2. do").replace("2. route", "3. route"), good_r, True, 1),
    ]
    # First-line binding cases (Context 0300/0310: resp log started with a
    # step line, gate passed). Planted: that exact shape must refuse.
    stem = "plans/hq/lane_tldr/Context/20261216-0150"
    good_logs = {stem + ".session.log": "session_id: sess-worker-1\nstep 1 RUN x\n",
                 stem + "-resp.session.log": "session_id: sess-agent-1\nstep 1 RUN y\n"}
    log_cases = [
        ("resp log missing session_id first line refuses", {**good_logs, stem + "-resp.session.log": "03:13:14 step 1 RUN read\n"}, 1),
        ("worker log wrong session_id refuses", {**good_logs, stem + ".session.log": "session_id: someone-else\n"}, 1),
        ("buried second session_id refuses", {**good_logs, stem + "-resp.session.log": "session_id: sess-agent-1\nsession_id: sess-agent-1\n"}, 1),
        ("agent log missing refuses", {stem + ".session.log": good_logs[stem + ".session.log"]}, 1),
    ]
    fails = 0
    for name, logs, want in log_cases:
        errs = check_pair(good_t, good_r, True, exists=lambda p: True,
                          tldr_path=stem + ".md", read_text=logs.get)
        got = 1 if errs else 0
        print(("PASS " if got == want else "FAIL ") + name + (f" {errs}" if got != want else ""))
        fails += got != want
    # sprint0027 planted: both sides answer the same report; each
    # side-disjoint resp binds its own log, shared log belongs to neither.
    for side, agid in (("ravi", "sess-ravi-12"), ("noema", "sess-noema-12")):
        side_resp = stem.replace("20261216-0150", f"TEST-OPS-LANE-RESPOND-{side}-R12-resp")
        side_logs = {stem + ".session.log": good_logs[stem + ".session.log"],
                     side_resp + ".session.log": f"session_id: {agid}\nstep 1 RUN {side}\n"}
        side_r = good_r.replace("sess-agent-1", agid)
        errs = check_pair(good_t, side_r, True, exists=lambda p: True,
                          tldr_path=stem + ".md", read_text=side_logs.get,
                          resp_path=side_resp + ".md")
        print(("PASS " if not errs else "FAIL ") + f"side-disjoint {side} resp log passes" + (f" {errs}" if errs else ""))
        fails += bool(errs)
    orphan = stem.replace("20261216-0150", "TEST-OPS-LANE-RESPOND-noema-R99-resp")
    errs = check_pair(good_t, good_r, True, exists=lambda p: True,
                      tldr_path=stem + ".md", read_text=good_logs.get,
                      resp_path=orphan + ".md")
    print(("PASS " if errs else "FAIL ") + "side resp without own log refused (no shared fallback)")
    fails += not errs
    # log existence: run from plans/ parent so relative paths resolve; fall back to always-true for the clean cases
    for name, t, r, strict, want in cases:
        errs = check_pair(t, r, strict, exists=lambda p: "2099" not in p,
                          tldr_path=stem + ".md", read_text=good_logs.get)
        got = 1 if errs else 0
        print(("PASS " if got == want else "FAIL ") + name + (f" {errs}" if got != want else ""))
        fails += got != want
    cf, cn = census_selftest()
    print(f"selftest {len(cases)+len(log_cases)+cn+3-fails-cf}/{len(cases)+len(log_cases)+cn+3}")
    return 1 if fails + cf else 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tldr", nargs="?"); ap.add_argument("resp", nargs="?")
    ap.add_argument("--strict-session", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--census", metavar="LANE_TLDR_DIR", help="missing-resp census over lane dirs; exit 1 if any debt")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if a.census:
        by = {d: os.listdir(os.path.join(a.census, d)) for d in os.listdir(a.census)
              if os.path.isdir(os.path.join(a.census, d))}
        debt_total = 0
        rows = census(by)
        for lane, n, debt, pending in rows:
            debt_total += len(debt)
            print(f"{lane}: wakes {n} resp-debt {len(debt)} {debt} pending {pending}")
        for lane, debt in blocked_lanes(rows):
            print(f"RED LANE PICK-BLOCKED {lane}: resp-debt {len(debt)} oldest {debt[0]} -- noema do_not_pick_when claims nothing until resps close (ravi lanes: debt named, own rule)")
        print("lane_pair_check census:", "RED debt" if debt_total else "PASS", debt_total)
        sys.exit(1 if debt_total else 0)
    errs = check_pair(open(a.tldr).read(), open(a.resp).read(), a.strict_session, tldr_path=a.tldr, resp_path=a.resp)
    for e in errs:
        print("REFUSE", e)
    print("lane_pair_check:", "FAIL" if errs else "PASS", a.tldr, a.resp)
    sys.exit(1 if errs else 0)
