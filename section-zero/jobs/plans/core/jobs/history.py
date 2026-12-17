#!/usr/bin/env python3
"""history.py — the HISTORY injection a worker gets when the picker hands it a job that was tried before
(Hadi 2026-12-15 23:34: a recreated job keeps its link to the previous attempt in git, and the picking script
injects extra instructions so the worker reads that history and doesn't repeat the same mistakes;
same mechanism as the standards injection). Generic, video-agnostic.

Sources, all in git:
  1. this instance's own past: reactivations (`changes`, `killed_count`) and `attempt_history`
  2. its redo chain: `redo_of` -> previous instance file (reviewer_cause, review evidence, who failed)
  3. every lane TLDR / response / session log that names a previous attempt id (plans/hq/lane_tldr/*/)
  4. type-level history: other REJECTED/KILLED/ESCALATED instances of the same type (newest 3 causes)
     and the type's parked problems file job_types/_later/<TYPE>.md
Usage:  history.py <instance_id>      prints the block (empty output = no history)
        history.py --selftest
"""
import os, sys, glob, re, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jobs

LANE_TLDR = os.environ.get("JOBS_LANE_TLDR_DIR", "plans/hq/lane_tldr")
BAD = ("REJECTED", "KILLED", "ESCALATED", "BLOCKED")
# objquest147 plants: lifecycle 'rejected' escaped the injection entirely;
# review-as-string / history-as-dict / redo_of-as-list / numeric done_at /
# numeric type_id crashed it; attempt_history-as-string printed one line per
# character; redo_of '../../x' would read outside the instance dir. A history
# block that crashes or cannot see a peer is a recorded mistake repeated.
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")

def _safe_id(v):
    return isinstance(v, str) and bool(_ID.match(v)) and ".." not in v

def _lc(fm):
    v = fm.get("lifecycle") if isinstance(fm, dict) else None
    return v.strip().upper() if isinstance(v, str) else ""

def _review(fm):
    rv = fm.get("review") if isinstance(fm, dict) else None
    if isinstance(rv, dict): return rv
    if isinstance(rv, str) and rv.strip(): return {"evidence": rv}
    return {}

def _cause(ofm):
    c = _review(ofm).get("evidence") or ofm.get("reviewer_cause")
    if c: return c
    hist = ofm.get("history")
    if isinstance(hist, str): return hist
    if isinstance(hist, list) and hist: return hist[-1]
    if isinstance(hist, dict): return hist.get("cause") or hist.get("evidence") or ""
    return ""

def _inst(iid):
    if not _safe_id(iid): return None
    p = jobs.inst_path(iid)
    return jobs.read(p)[0] if os.path.exists(p) else None

def chain(fm):
    out, seen, cur = [], set(), fm.get("redo_of") if isinstance(fm, dict) else None
    while cur:
        if not _safe_id(cur):
            out.append((str(cur), None)); break
        if cur in seen: break
        seen.add(cur); prev = _inst(cur); out.append((cur, prev))
        cur = (prev or {}).get("redo_of") if isinstance(prev, dict) else None
    return out

def lane_files(ids):
    # wake2338 plants: bare substring claimed JOB-R10's log for JOB-R1 and
    # type T-EXTENDED's log for type T. Ids match on token boundaries only.
    pats = [re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(i) + r"(?![A-Za-z0-9_-])") for i in ids if isinstance(i, str) and i]
    if not pats: return []
    hits = []
    for f in sorted(glob.glob(os.path.join(LANE_TLDR, "*", "*")) + glob.glob(os.path.join(os.path.dirname(LANE_TLDR.rstrip("/")), "lane_wakeup", "*", "*"))):  # WAKEUP rename: legacy lane_tldr + new lane_wakeup (Hadi 22:19-22:22)
        if not os.path.isfile(f): continue
        try: txt = open(f, errors="replace").read()
        except Exception: continue
        if any(p.search(txt) for p in pats): hits.append(f)
    return hits

def history_flags(fm):
    """(own, type) history for the --top candidate flag (r-913: HAS HISTORY
    saturated — every candidate had type history, so the flag said nothing).
    own = this instance / its redo chain was tried before (the signal);
    type = only other instances of the type, parked problems, or type lane
    files. Peer-only history must never print OWN (planted in selftest)."""
    iid = fm.get("instance_id") if isinstance(fm, dict) else None
    tid = fm.get("type_id") if isinstance(fm, dict) else None
    if not isinstance(tid, str): tid = None
    ch = chain(fm)
    own = bool(fm.get("changes") or fm.get("killed_count") or fm.get("attempt_history")
               or ch or fm.get("reviewer_cause"))
    typ = bool(tid and _safe_id(tid) and os.path.exists(os.path.join(jobs.TYPES, "_later", f"{tid}.md"))) or bool(lane_files([tid]))
    if not typ:
        for ofm in (o for _, o, _ in jobs.all_inst()):
            if isinstance(ofm, dict) and tid and ofm.get("type_id") == tid and ofm.get("instance_id") != iid and \
               _lc(ofm) in BAD + ("DONE", "SUBMITTED", "SEALED"):
                typ = True; break
    return own, typ

def history_block(fm):
    iid = fm.get("instance_id") if isinstance(fm, dict) else None
    tid = fm.get("type_id") if isinstance(fm, dict) else None
    if not isinstance(tid, str): tid = None
    lines, read = [], []
    if fm.get("changes") or fm.get("killed_count"):
        lines.append(f"- this instance was reactivated {fm.get('attempts', 0)}x, killed {fm.get('killed_count', 0)}x; changes made: {fm.get('changes')}")
    _ah = fm.get("attempt_history")
    for h in (_ah if isinstance(_ah, list) else [_ah] if _ah else []):
        if isinstance(h, dict):
            lines.append(f"- earlier attempt {h.get('id')} by {h.get('by')} at {h.get('at')}: {h.get('verdict')} — {h.get('cause')}")
        else: lines.append(f"- earlier attempt: {h}")   # wake2338 plant: string entry crashed the injection
    ch = chain(fm)
    for pid, prev in ch:
        if _safe_id(pid): read.append(jobs.inst_path(pid))
        if prev is None: lines.append(f"- previous attempt {pid}: file missing in git (link broken — report it as a finding)"); continue
        rv = _review(prev)
        lines.append(f"- previous attempt {pid} ({prev.get('lifecycle')}) by {prev.get('claimed_by')}: "
                     f"reviewer {rv.get('by')} said: {rv.get('evidence') or prev.get('reviewer_cause')}")
    if fm.get("reviewer_cause") and not ch:
        lines.append(f"- reviewer cause carried on this redo: {fm['reviewer_cause']}")
    own_ids = ([iid] if isinstance(iid, str) else []) + [pid for pid, _ in ch] if (ch or fm.get("changes") or fm.get("killed_count")) else [pid for pid, _ in ch]
    lf = lane_files(own_ids) if own_ids else []
    read += lf
    peers, done, allfm = [], [], [ofm for _, ofm, _ in jobs.all_inst() if isinstance(ofm, dict)]  # wake2338: one scan, was two (1.5s/block on 36 instances)
    for ofm in allfm:
        if tid and ofm.get("type_id") == tid and isinstance(ofm.get("instance_id"), str) and ofm["instance_id"] != iid and _lc(ofm) in BAD:
            peers.append((str(ofm.get("done_at") or ofm.get("claimed_at") or ""), ofm["instance_id"], _lc(ofm), str(_cause(ofm))[:240]))
    peers.sort(reverse=True)
    for _, pid, lc, cause in peers[:3]:
        lines.append(f"- same type, other job {pid} ({lc}): {cause}")
    done = sorted(((str(ofm.get("done_at") or ""), ofm["instance_id"], _review(ofm).get("evidence"))
                   for ofm in allfm if tid and ofm.get("type_id") == tid and isinstance(ofm.get("instance_id"), str) and ofm["instance_id"] != iid
                   and _lc(ofm) in ("DONE", "SUBMITTED", "SEALED")), reverse=True)[:2]
    for _, pid, ev in done:
        if _safe_id(pid): read.append(jobs.inst_path(pid))
        if ev: lines.append(f"- earlier round {pid} passed; reviewer noted: {str(ev)[:240]}")
    read += lane_files([tid])[-3:]          # newest lane TLDR/response/session files that ran this type
    if tid and _safe_id(tid):
        later = os.path.join(jobs.TYPES, "_later", f"{tid}.md")
        if os.path.exists(later): read.append(later)
    # queueR287 (r-1122 picker history manifest mismatch, twice = gate): a cause
    # carrying an embedded "\n- " inflated the manifest line count in lane_wake.
    # One history entry = one physical line, always.
    lines = ["- " + " ".join(l[2:].split()) for l in lines]
    if not lines and not read: return ""
    out = ["HISTORY — this job (or its type) has been tried before. Read it BEFORE step 2 so you don't repeat it:"]
    out += lines
    if read: out.append("READ these files first (git): " + ", ".join(dict.fromkeys(read)))
    out.append("In your TLDR add `history_read:` naming each file you read and, per earlier problem, what you did differently "
               "(or `n/a — <why it does not apply>`). Repeating a recorded mistake is a finding against you, not the type.")
    return "\n".join(out) + "\n"

def selftest():
    d = tempfile.mkdtemp(); jobs.INST = os.path.join(d, "inst"); jobs.TYPES = os.path.join(d, "types")
    global LANE_TLDR; LANE_TLDR = os.path.join(d, "lane"); os.makedirs(os.path.join(LANE_TLDR, "X")); os.makedirs(jobs.INST)
    os.makedirs(os.path.join(jobs.TYPES, "_later"))
    w = lambda i, fm: jobs.write(jobs.inst_path(i), dict(instance_id=i, type_id="T", **fm), "# b\n")
    ok = 0
    w("A", {"lifecycle": "CLAIMABLE", "type_id_x": 1}); assert history_block(jobs.read(jobs.inst_path("A"))[0]) == ""; ok += 1     # fresh job: no block
    w("B", {"lifecycle": "REJECTED", "claimed_by": "w1", "review": {"by": "agent", "evidence": "segment ended mid-sentence at B9"}})
    open(os.path.join(LANE_TLDR, "X", "s.session.log"), "w").write("RUN claim B\nSKIP step 3\n")
    w("B-R", {"lifecycle": "CLAIMABLE", "redo_of": "B", "reviewer_cause": "segment ended mid-sentence at B9"})
    h = history_block(jobs.read(jobs.inst_path("B-R"))[0])
    assert "mid-sentence" in h and "s.session.log" in h and "B.md" in h and "history_read:" in h; ok += 1       # redo: cause + session log + link
    w("C", {"lifecycle": "CLAIMABLE"})
    assert "same type, other job B" in history_block(jobs.read(jobs.inst_path("C"))[0]); ok += 1                # type history reaches a fresh peer
    w("D", {"lifecycle": "CLAIMABLE", "redo_of": "GONE"})
    assert "link broken" in history_block(jobs.read(jobs.inst_path("D"))[0]); ok += 1                         # broken link is visible
    w("E", {"lifecycle": "CLAIMABLE", "attempts": 1, "killed_count": 1, "changes": ["split step 4"]})
    assert "split step 4" in history_block(jobs.read(jobs.inst_path("E"))[0]); ok += 1                        # reactivation change shown
    open(os.path.join(jobs.TYPES, "_later", "T.md"), "w").write("parked")
    assert "_later/T.md" in history_block(jobs.read(jobs.inst_path("B-R"))[0]); ok += 1                       # parked problems file linked
    for i, pr in (("P1", 50), ("P2", 5)): w(i, {"lifecycle": "CLAIMABLE", "default_lane": "X", "priority": pr})
    for i in "ABCDE": w(i, {"lifecycle": "DONE"})
    w("B-R", {"lifecycle": "DONE"})
    assert jobs.next_for("X")[2] == "P2" and [c[2] for c in jobs.next_for("X", top=2)] == ["P2", "P1"]; ok += 1  # picker sorts by priority (guards against a sync overwriting it)
    open(os.path.join(LANE_TLDR, "X", "r10.log"), "w").write("RUN B-R10 only\n")
    assert "r10.log" not in history_block(jobs.read(jobs.inst_path("B-R"))[0]); ok += 1  # wake2338: R1 must not claim R10's log
    w("F", {"lifecycle": "CLAIMABLE", "attempt_history": ["w1 failed: mid-sentence"]})
    assert "mid-sentence" in history_block(jobs.read(jobs.inst_path("F"))[0]); ok += 1   # wake2338: string attempt entry, no crash
    w("G", {"lifecycle": "KILLED", "history": "killed: checker timed out"})
    assert "checker timed out" in history_block(jobs.read(jobs.inst_path("F"))[0]); ok += 1  # wake2338: string history is the cause, not its last char
    assert history_flags(jobs.read(jobs.inst_path("F"))[0]) == (True, True); ok += 1   # r-913: own attempt_history + type peers
    w("H", {"lifecycle": "CLAIMABLE"})
    assert history_flags(jobs.read(jobs.inst_path("H"))[0]) == (False, True); ok += 1  # r-913 plant: peer-only history is TYPE, never OWN
    w("I", {"lifecycle": "KILLED", "history": "first\n- fake second entry"})
    h = history_block(jobs.read(jobs.inst_path("C"))[0])
    assert sum(1 for l in h.splitlines() if l.strip().startswith("- ")) == 2 and "fake second entry" in h; ok += 1  # queueR287 embedded newline cannot inflate manifest count
    w("J", {"lifecycle": "rejected", "review": "string evidence cause"})
    assert "string evidence cause" in history_block(jobs.read(jobs.inst_path("C"))[0]); ok += 1  # objquest147: case lifecycle + string review bind
    w("K", {"lifecycle": "KILLED", "history": {"cause": "dict cause"}})
    assert "dict cause" in history_block(jobs.read(jobs.inst_path("C"))[0]); ok += 1  # objquest147: dict history, no KeyError
    w("L", {"lifecycle": "CLAIMABLE", "attempt_history": "w9 failed once"})
    h = history_block(jobs.read(jobs.inst_path("L"))[0])
    assert "w9 failed once" in h and "\n- earlier attempt: w\n" not in h + "\n"; ok += 1  # objquest147: string attempt_history is one entry
    w("M", {"lifecycle": "CLAIMABLE", "redo_of": ["B"]})
    assert "link broken" in history_block(jobs.read(jobs.inst_path("M"))[0]); ok += 1  # objquest147: list redo_of, no crash
    w("N", {"lifecycle": "CLAIMABLE", "redo_of": "../../secret"})
    assert "link broken" in history_block(jobs.read(jobs.inst_path("N"))[0]); ok += 1  # objquest147: traversal redo_of never read
    w("O", {"lifecycle": "REJECTED", "done_at": 123, "reviewer_cause": "numeric date cause"})
    assert "numeric date cause" in history_block(jobs.read(jobs.inst_path("C"))[0]); ok += 1  # objquest147: numeric done_at sorts
    assert history_flags({"instance_id": "X", "type_id": 7}) == (False, False); ok += 1  # objquest147: numeric type_id, no crash
    assert _cli_ok(["--selftest"]) and _cli_ok(["B-R"]) and not _cli_ok(["--selftest", "extra"]) and not _cli_ok(["--bogus"]) and not _cli_ok(["../../secret"]); ok += 1  # objquest147: exact CLI
    print(f"history selftest PASS {ok}/21")

def _cli_ok(argv):
    return argv == ["--selftest"] or (len(argv) == 1 and _safe_id(argv[0]))

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: selftest()
    elif _cli_ok(sys.argv[1:]):
        _p = jobs.inst_path(sys.argv[1])
        if not os.path.exists(_p): print(f"history: no such instance {sys.argv[1]}", file=sys.stderr); sys.exit(1)
        print(history_block(jobs.read(_p)[0]), end="")
    else:
        print("usage: history.py <instance_id> | --selftest", file=sys.stderr); sys.exit(2)
