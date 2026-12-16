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

def _inst(iid):
    p = jobs.inst_path(iid)
    return jobs.read(p)[0] if os.path.exists(p) else None

def chain(fm):
    out, seen, cur = [], set(), fm.get("redo_of")
    while cur and cur not in seen:
        seen.add(cur); prev = _inst(cur); out.append((cur, prev))
        cur = (prev or {}).get("redo_of")
    return out

def lane_files(ids):
    # wake2338 plants: bare substring claimed JOB-R10's log for JOB-R1 and
    # type T-EXTENDED's log for type T. Ids match on token boundaries only.
    pats = [re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(i) + r"(?![A-Za-z0-9_-])") for i in ids if i]
    if not pats: return []
    hits = []
    for f in sorted(glob.glob(os.path.join(LANE_TLDR, "*", "*"))):
        try: txt = open(f, errors="replace").read()
        except Exception: continue
        if any(p.search(txt) for p in pats): hits.append(f)
    return hits

def history_flags(fm, allfm=None, _lane_cache=None):
    """(own, type) history split for lane_wake --top (r-913, wake2348): own/redo
    history is the signal a picker must not miss; type-level history saturates
    (36/36 sweep), so one HAS HISTORY flag hid the difference. own = this
    instance reactivated/killed, attempt_history, redo chain, carried reviewer
    cause. type = other instances of the type (BAD or passed-with-evidence),
    parked _later file, lane logs naming the type. Peer-only must never read own."""
    iid, tid = fm["instance_id"], fm.get("type_id")
    own = bool(fm.get("changes") or fm.get("killed_count") or fm.get("attempt_history")
               or fm.get("redo_of") or fm.get("reviewer_cause"))
    if allfm is None: allfm = [ofm for _, ofm, _ in jobs.all_inst()]
    typ = any(ofm.get("type_id") == tid and ofm["instance_id"] != iid and
              (ofm.get("lifecycle") in BAD or
               (ofm.get("lifecycle") in ("DONE", "SUBMITTED", "SEALED") and (ofm.get("review") or {}).get("evidence")))
              for ofm in allfm)
    if not typ and tid:
        if os.path.exists(os.path.join(jobs.TYPES, "_later", f"{tid}.md")): typ = True
        elif _lane_cache is not None:
            if tid not in _lane_cache: _lane_cache[tid] = bool(lane_files([tid]))
            typ = _lane_cache[tid]
        else: typ = bool(lane_files([tid]))
    return own, typ

def history_block(fm):
    iid, tid = fm["instance_id"], fm.get("type_id")
    lines, read = [], []
    if fm.get("changes") or fm.get("killed_count"):
        lines.append(f"- this instance was reactivated {fm.get('attempts', 0)}x, killed {fm.get('killed_count', 0)}x; changes made: {fm.get('changes')}")
    for h in fm.get("attempt_history") or []:
        if isinstance(h, dict):
            lines.append(f"- earlier attempt {h.get('id')} by {h.get('by')} at {h.get('at')}: {h.get('verdict')} — {h.get('cause')}")
        else: lines.append(f"- earlier attempt: {h}")   # wake2338 plant: string entry crashed the injection
    ch = chain(fm)
    for pid, prev in ch:
        p = jobs.inst_path(pid); read.append(p)
        if prev is None: lines.append(f"- previous attempt {pid}: file missing in git (link broken — report it as a finding)"); continue
        rv = prev.get("review") or {}
        lines.append(f"- previous attempt {pid} ({prev.get('lifecycle')}) by {prev.get('claimed_by')}: "
                     f"reviewer {rv.get('by')} said: {rv.get('evidence') or prev.get('reviewer_cause')}")
    if fm.get("reviewer_cause") and not ch:
        lines.append(f"- reviewer cause carried on this redo: {fm['reviewer_cause']}")
    own_ids = [iid] + [pid for pid, _ in ch] if (ch or fm.get("changes") or fm.get("killed_count")) else [pid for pid, _ in ch]
    lf = lane_files(own_ids) if own_ids else []
    read += lf
    peers, done, allfm = [], [], [ofm for _, ofm, _ in jobs.all_inst()]  # wake2338: one scan, was two (1.5s/block on 36 instances)
    for ofm in allfm:
        if ofm.get("type_id") == tid and ofm["instance_id"] != iid and ofm.get("lifecycle") in BAD:
            hist = ofm.get("history")
            cause = ((ofm.get("review") or {}).get("evidence") or ofm.get("reviewer_cause")
                     or (hist if isinstance(hist, str) else (hist or [""])[-1]))  # wake2338: string history gave last char
            peers.append((ofm.get("done_at") or ofm.get("claimed_at") or "", ofm["instance_id"], ofm.get("lifecycle"), str(cause)[:240]))
    peers.sort(reverse=True)
    for _, pid, lc, cause in peers[:3]:
        lines.append(f"- same type, other job {pid} ({lc}): {cause}")
    done = sorted(((ofm.get("done_at") or "", ofm["instance_id"], (ofm.get("review") or {}).get("evidence"))
                   for ofm in allfm if ofm.get("type_id") == tid and ofm["instance_id"] != iid
                   and ofm.get("lifecycle") in ("DONE", "SUBMITTED", "SEALED")), reverse=True)[:2]
    for _, pid, ev in done:
        read.append(jobs.inst_path(pid))
        if ev: lines.append(f"- earlier round {pid} passed; reviewer noted: {str(ev)[:240]}")
    read += lane_files([tid])[-3:]          # newest lane TLDR/response/session files that ran this type
    later = os.path.join(jobs.TYPES, "_later", f"{tid}.md")
    if os.path.exists(later): read.append(later)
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
    w = lambda i, fm: jobs.write(jobs.inst_path(i), {"instance_id": i, "type_id": "T", **fm}, "# b\n")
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
    # wake2348 r-913 split plants: peer-only is TYPE not OWN; redo is OWN; fresh peer of clean type is neither
    w("H", {"lifecycle": "CLAIMABLE", "type_id": "T2"}); w("H-PEER", {"lifecycle": "KILLED", "type_id": "T2", "history": "x"})
    assert history_flags(jobs.read(jobs.inst_path("H"))[0]) == (False, True); ok += 1   # peer-only: TYPE, never OWN
    w("H-R", {"lifecycle": "CLAIMABLE", "type_id": "T3", "redo_of": "H"})
    assert history_flags(jobs.read(jobs.inst_path("H-R"))[0])[0] is True; ok += 1       # redo chain: OWN
    w("H-FRESH", {"lifecycle": "CLAIMABLE", "type_id": "T4"})
    assert history_flags(jobs.read(jobs.inst_path("H-FRESH"))[0]) == (False, False); ok += 1  # clean type: neither
    w("H-BOTH", {"lifecycle": "CLAIMABLE", "type_id": "T2", "killed_count": 1, "changes": ["split"]})
    assert history_flags(jobs.read(jobs.inst_path("H-BOTH"))[0]) == (True, True); ok += 1    # reactivated + peers: both
    print(f"history selftest PASS {ok}/14")

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: selftest()
    elif len(sys.argv) == 2: print(history_block(jobs.read(jobs.inst_path(sys.argv[1]))[0]), end="")
    else: sys.exit(__doc__)
