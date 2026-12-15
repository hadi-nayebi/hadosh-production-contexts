#!/usr/bin/env python3
"""Severity is agreed between the two leads, never set by one side (Hadi 2026-12-15 18:33). Video-agnostic.

  dispute_state.py <TYPE> [--reviews DIR] [--disputes FILE]   print every finding line's state, exit 0
  dispute_state.py --check-resp <TYPE>-<owner>-resp<N>.md       exit 0 = valid owner response, 3 = refused
  dispute_state.py --selftest

Flow per finding (finding id = r<N>-<k>: the k-th `change:`/`later:` line of review round N):
 1. Reviewer, in review `<TYPE>-<reviewer>-r<N>.md`: scores it and labels it
      change: (k) <defect>, <planted cmd> exit <n>, risk L<a>xI<b>=<s> why: <reason>      -> claims MAJOR (s >= bar)
      later:  (k) <defect>, risk L<a>xI<b>=<s> why: <reason>                               -> claims MINOR (s <  bar)
 2. Owner, in `<TYPE>-<owner>-resp<N>.md`, one line per finding id of round N:
      r<N>-<k>: agree
      r<N>-<k>: counter major|minor L<a>xI<b>=<s> why: <reason> evidence: <command/file/fact>
 3. Agreed minor -> PARKED (archived in _later/<TYPE>.md). Agreed major -> FIX-OWED until the reviewer's later
    round writes `r<N>-<k>: verified <planted cmd> exit <n>` (-> FIXED) or `r<N>-<k>: not-fixed ... exit <n>`.
    Disputed -> the reviewer's next round answers each disputed line:
      r<N>-<k>: agree                                   (adopts the owner's label/score)
      r<N>-<k>: hold major|minor L<a>xI<b>=<s> why: ... evidence: ...
    and the owner's next resp answers holds with agree / counter. Exchanges alternate.
 4. Loop: each side has made two dispute moves on the line, and in the last exchange neither side changed its
    score nor brought new evidence (evidence text equal to its own previous move). That line is ESCALATED:
    it goes to _plan_jobs/HADI_DISPUTES.md; the other lines keep moving. Hadi's ruling is a line in that file:
      <TYPE> r<N>-<k>: hadi major|minor <ref>
 A type is ACCEPTED when every scored line is PARKED or FIXED. Lines without a risk score predate the gate and are
 not findings (legacy).
"""
import os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RISK_BAR = 9
REV = re.compile(r"^([A-Z0-9]+(?:-[A-Z0-9]+)+)-(ravi|noema)-r(\d+)\.md$")
RESP = re.compile(r"^([A-Z0-9]+(?:-[A-Z0-9]+)+)-(ravi|noema)-resp(\d+)\.md$")
RISK = re.compile(r"\bL([1-5])\s*[x\u00d7*]\s*I([1-5])\s*=\s*(\d+)", re.I)
WHY = re.compile(r"\bwhy:\s*(\S+(?:\s+\S+){2,})", re.I)
EVID = re.compile(r"\bevidence:\s*(.+)$", re.I)
FIND = re.compile(r"^(change|later):\s*(?:\((\d+)\))?", re.M)
MOVE = re.compile(r"^(r\d+-\d+):\s*(agree|counter|hold|verified|not-fixed|escalate)\b(.*)$", re.M)
OPEN_STATES = ("AWAITING-OWNER", "DISPUTED-OWNER", "DISPUTED-REVIEWER", "FIX-OWED", "ESCALATED")


def norm(s):
    return " ".join(s.lower().split())


def findings(text, n):
    """[(id, label, score, line)] for scored change/later lines of round n."""
    out, k = [], 0
    for line in text.splitlines():
        m = FIND.match(line)
        if not m:
            continue
        k += 1
        r = RISK.search(line)
        if not r:
            continue  # legacy, unscored
        out.append((f"r{n}-{m.group(2) or k}", "major" if m.group(1) == "change" else "minor", int(r.group(3)), line))
    return out


def parse_move(rest):
    lab = re.search(r"\b(major|minor)\b", rest)
    r = RISK.search(rest)
    e = EVID.search(rest)
    return dict(label=lab.group(1) if lab else None, score=int(r.group(3)) if r else None,
                LI=(int(r.group(1)), int(r.group(2))) if r else None,
                why=bool(WHY.search(rest)), evidence=norm(e.group(1)) if e and len(e.group(1).split()) >= 3 else None,
                exit=bool(re.search(r"\bexits?\s*\[?\d", rest, re.I)))


def move_errors(mid, kind, rest, side):
    """Shape errors for one move line."""
    p = parse_move(rest)
    errs = []
    if kind in ("counter", "hold"):
        if (side == "owner") != (kind == "counter"):
            errs.append(f"{mid}: `{kind}` is a {'reviewer' if kind == 'hold' else 'owner'} move")
        if not p["label"]:
            errs.append(f"{mid}: {kind} without major|minor")
        if p["score"] is None:
            errs.append(f"{mid}: {kind} without L<a>xI<b>=<s>")
        elif p["LI"][0] * p["LI"][1] != p["score"]:
            errs.append(f"{mid}: {kind} arithmetic L{p['LI'][0]}xI{p['LI'][1]} is {p['LI'][0] * p['LI'][1]}, not {p['score']}")
        elif p["label"] and (p["label"] == "major") != (p["score"] >= RISK_BAR):
            errs.append(f"{mid}: {kind} label {p['label']} contradicts score {p['score']} (bar {RISK_BAR})")
        if not p["why"]:
            errs.append(f"{mid}: {kind} without why: (>=3 words)")
        if not p["evidence"]:
            errs.append(f"{mid}: {kind} without evidence: (>=3 words: command, file or fact)")
    if kind in ("verified", "not-fixed"):
        if side != "reviewer":
            errs.append(f"{mid}: `{kind}` is a reviewer move")
        if not p["exit"]:
            errs.append(f"{mid}: {kind} without planted command exit code")
    return errs, p


def load(tid, rdir, owner=None):
    """Chronological events for a type: ('find'|'move', round, side, ...)."""
    revs, resps = {}, {}
    for f in os.listdir(rdir):
        m = REV.match(f)
        if m and m.group(1) == tid:
            revs.setdefault(m.group(2), {})[int(m.group(3))] = os.path.join(rdir, f)
        m = RESP.match(f)
        if m and m.group(1) == tid:
            resps.setdefault(m.group(2), {})[int(m.group(3))] = os.path.join(rdir, f)
    return revs, resps


def base_set(rdir):
    try:
        return set(x.strip() for x in open(os.path.join(rdir, ".convergence_baseline"), encoding="utf-8") if x.strip())
    except OSError:
        return set()


def hadi_rulings(path, tid):
    out = {}
    try:
        for line in open(path, encoding="utf-8"):
            m = re.match(rf"^\s*-?\s*{re.escape(tid)}\s+(r\d+-\d+):\s*hadi\s+(major|minor)\b", line)
            if m:
                out[m.group(1)] = m.group(2)
    except OSError:
        pass
    return out


def state(tid, rdir=None, disputes=None, upto=None):
    """Return ({finding_id: dict(state, label, score, history, reviewer)}, errors).
    upto=(reviewer, round) ignores that reviewer's review round >= round (used to judge an accept)."""
    rdir = rdir or os.path.join(HERE, "_reviews")
    disputes = disputes or os.path.join(HERE, "_plan_jobs", "HADI_DISPUTES.md")
    base = base_set(rdir)
    revs, resps = load(tid, rdir)
    hadi = hadi_rulings(disputes, tid)
    lines, errs = {}, []
    for reviewer, rounds in revs.items():
        owner = "noema" if reviewer == "ravi" else "ravi"
        timeline = []
        for n, f in rounds.items():
            if os.path.basename(f) in base:
                continue
            if upto and reviewer == upto[0] and n >= upto[1]:
                continue
            timeline.append((n, 0, "reviewer", f))
        for n, f in resps.get(owner, {}).items():
            timeline.append((n, 1, "owner", f))
        for n, order, side, f in sorted(timeline):
            text = open(f, encoding="utf-8").read()
            for mid, kind, rest in MOVE.findall(text):
                L = lines.get((reviewer, mid))
                if not L:
                    if side == "owner" or kind != "agree":
                        errs.append(f"{os.path.basename(f)}: {mid} answers no scored finding")
                    continue
                e, p = move_errors(mid, kind, rest, side)
                errs += [f"{os.path.basename(f)}: {x}" for x in e]
                if e:
                    continue
                L["history"].append((side, kind, p, os.path.basename(f)))
                st = L["state"]
                if kind == "escalate":
                    if not loop(L):
                        errs.append(f"{os.path.basename(f)}: {mid} escalate before two no-new-evidence exchanges")
                    else:
                        L["state"] = "ESCALATED"
                    continue
                if side == "owner":
                    if st not in ("AWAITING-OWNER", "DISPUTED-OWNER"):
                        errs.append(f"{os.path.basename(f)}: {mid} owner move while line is {st}")
                        continue
                    if kind == "agree":
                        L["state"] = "PARKED" if L["label"] == "minor" else "FIX-OWED"
                    else:
                        L["label"], L["score"] = p["label"], p["score"]
                        L["state"] = "ESCALATED" if loop(L) else "DISPUTED-REVIEWER"
                else:
                    if kind in ("verified", "not-fixed"):
                        if st != "FIX-OWED":
                            errs.append(f"{os.path.basename(f)}: {mid} {kind} while line is {st}")
                        elif kind == "verified":
                            L["state"] = "FIXED"
                        continue
                    if st != "DISPUTED-REVIEWER":
                        errs.append(f"{os.path.basename(f)}: {mid} reviewer {kind} while line is {st}")
                        continue
                    if kind == "agree":
                        L["state"] = "PARKED" if L["label"] == "minor" else "FIX-OWED"
                    else:
                        L["label"], L["score"] = p["label"], p["score"]
                        L["state"] = "ESCALATED" if loop(L) else "DISPUTED-OWNER"
            if side == "reviewer":
                for fid, label, score, line in findings(text, n):
                    lines[(reviewer, fid)] = dict(state="AWAITING-OWNER", label=label, score=score, line=line,
                                                  history=[], reviewer=reviewer, src=os.path.basename(f))
            if side == "owner":
                for (rv, fid), L in lines.items():
                    if rv == reviewer and fid.startswith(f"r{n}-") and L["state"] == "AWAITING-OWNER":
                        errs.append(f"{os.path.basename(f)}: {fid} unanswered (each finding of r{n} needs agree or counter)")
    for (rv, fid), L in lines.items():
        if fid in hadi and L["state"] == "ESCALATED":
            L["label"] = hadi[fid]
            L["state"] = "PARKED" if hadi[fid] == "minor" else "FIX-OWED"
    return lines, errs


def loop(L):
    """Two exchanges each, last exchange with no score change and no new evidence on both sides."""
    disp = [(s, p) for s, k, p, _ in L["history"] if k in ("counter", "hold")]
    own = [p for s, p in disp if s == "owner"]
    rev = [p for s, p in disp if s == "reviewer"]
    if len(own) < 2 or len(rev) < 2:
        return False
    same = lambda a, b: a["score"] == b["score"] and a["evidence"] == b["evidence"]
    return same(own[-1], own[-2]) and same(rev[-1], rev[-2])


def accepted(lines):
    return all(L["state"] in ("PARKED", "FIXED") for L in lines.values())


def resp_errors(path, rdir=None):
    name = os.path.basename(path)
    m = RESP.match(name)
    if not m:
        return [f"{name}: not named <TYPE>-<owner>-resp<N>.md"]
    tid = m.group(1)
    lines, errs = state(tid, rdir or os.path.dirname(os.path.abspath(path)))
    mine = [e for e in errs if e.startswith(name + ":")]
    if not MOVE.search(open(path, encoding="utf-8").read()):
        mine.append(f"{name}: no `r<N>-<k>: agree|counter ...` line")
    return mine


# ---------------------------------------------------------------- selftest
W = " why: an honest worker hits this"
def rv(n, body, verdict="change"):
    return f"# X-ONE review r{n} — v2\nverdict: {verdict}\n{body}"


def selftest():
    cases = []
    def run(label, files, check, want):
        d = tempfile.mkdtemp()
        for f, t in files.items():
            open(os.path.join(d, f), "w").write(t)
        got = check(d)
        ok = got == want
        print(("PASS " if ok else "FAIL ") + label + ("" if ok else f" (got {got!r})"))
        cases.append(ok)
    MAJ = "change: (1) empty render passes, exit 0, risk L3xI4=12" + W + "\n"
    MIN = "later: (2) fullwidth key passes, risk L1xI4=4" + W + "\n"
    r1 = {"X-ONE-noema-r1.md": rv(1, MAJ + MIN)}
    st = lambda d: {k[1]: v["state"] for k, v in state("X-ONE", d, os.path.join(d, "H.md"))[0].items()}
    er = lambda d: state("X-ONE", d, os.path.join(d, "H.md"))[1]
    rc = lambda f: (lambda d: not resp_errors(os.path.join(d, f), d))
    run("finding without owner reply = AWAITING-OWNER", r1, st, {"r1-1": "AWAITING-OWNER", "r1-2": "AWAITING-OWNER"})
    run("unanswered finding in a resp refused", {**r1, "X-ONE-ravi-resp1.md": "r1-1: agree\n"}, rc("X-ONE-ravi-resp1.md"), False)
    run("agree major -> FIX-OWED, agree minor -> PARKED", {**r1, "X-ONE-ravi-resp1.md": "r1-1: agree\nr1-2: agree\n"}, st,
        {"r1-1": "FIX-OWED", "r1-2": "PARKED"})
    run("valid resp accepted", {**r1, "X-ONE-ravi-resp1.md": "r1-1: agree\nr1-2: agree\n"}, rc("X-ONE-ravi-resp1.md"), True)
    run("counter without evidence refused", {**r1, "X-ONE-ravi-resp1.md": "r1-1: counter minor L2xI4=8" + W + "\nr1-2: agree\n"},
        rc("X-ONE-ravi-resp1.md"), False)
    run("counter label contradicting score refused", {**r1, "X-ONE-ravi-resp1.md": "r1-1: counter minor L3xI4=12" + W + " evidence: crash output is never empty here\nr1-2: agree\n"},
        rc("X-ONE-ravi-resp1.md"), False)
    C1 = "r1-1: counter minor L2xI4=8" + W + " evidence: renderer writes a sentinel frame on crash\nr1-2: agree\n"
    run("valid counter -> DISPUTED-REVIEWER", {**r1, "X-ONE-ravi-resp1.md": C1}, st, {"r1-1": "DISPUTED-REVIEWER", "r1-2": "PARKED"})
    run("reviewer agree on counter -> PARKED", {**r1, "X-ONE-ravi-resp1.md": C1, "X-ONE-noema-r2.md": rv(2, "r1-1: agree\n", "accept")}, st,
        {"r1-1": "PARKED", "r1-2": "PARKED"})
    H1 = "r1-1: hold major L3xI4=12" + W + " evidence: sentinel frame is written only by v3 renderer\n"
    C2 = "r1-1: counter minor L2xI4=8" + W + " evidence: renderer writes a sentinel frame on crash\n"
    one = {**r1, "X-ONE-ravi-resp1.md": C1, "X-ONE-noema-r2.md": rv(2, H1)}
    run("escalation before two exchanges refused", {**one, "X-ONE-ravi-resp2.md": "r1-1: escalate\n"}, rc("X-ONE-ravi-resp2.md"), False)
    two = {**one, "X-ONE-ravi-resp2.md": C2, "X-ONE-noema-r3.md": rv(3, H1)}
    run("two no-new-evidence exchanges each -> ESCALATED", two, st, {"r1-1": "ESCALATED", "r1-2": "PARKED"})
    newev = {**one, "X-ONE-ravi-resp2.md": C2, "X-ONE-noema-r3.md": rv(3, H1.replace("only by v3 renderer", "only by v3 renderer; v2 log attached"))}
    run("new evidence keeps the line moving (no escalation)", newev, st, {"r1-1": "DISPUTED-OWNER", "r1-2": "PARKED"})
    run("Hadi ruling resolves an escalated line", {**two, "H.md": "- X-ONE r1-1: hadi minor msg-123\n"}, st, {"r1-1": "PARKED", "r1-2": "PARKED"})
    fixed = {**r1, "X-ONE-ravi-resp1.md": "r1-1: agree\nr1-2: agree\n", "X-ONE-noema-r2.md": rv(2, "r1-1: verified planted empty render exit 1\n", "accept")}
    run("verified fix -> FIXED, type accepted", fixed, lambda d: accepted(state("X-ONE", d, os.path.join(d, "H.md"))[0]), True)
    run("verified without exit code refused", {**fixed, "X-ONE-noema-r2.md": rv(2, "r1-1: verified looks right\n", "accept")},
        lambda d: bool(er(d)), True)
    run("open disputed line blocks acceptance", {**r1, "X-ONE-ravi-resp1.md": C1},
        lambda d: accepted(state("X-ONE", d, os.path.join(d, "H.md"))[0]), False)
    run("hold by the owner refused", {**r1, "X-ONE-ravi-resp1.md": "r1-1: hold major L3xI4=12" + W + " evidence: a b c\nr1-2: agree\n"},
        rc("X-ONE-ravi-resp1.md"), False)
    run("unscored legacy line is not a finding", {"X-ONE-noema-r1.md": rv(1, "change: (1) old unscored line, exit 0\n")}, st, {})
    print(f"selftest {sum(cases)}/{len(cases)}")
    return 0 if all(cases) else 3


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        sys.exit(selftest())
    if a[:1] == ["--check-resp"] and len(a) == 2:
        e = resp_errors(a[1])
        print("OK response valid" if not e else "REFUSED\n" + "\n".join(e))
        sys.exit(0 if not e else 3)
    if not a:
        print(__doc__); sys.exit(2)
    tid = a[0]
    rd = a[a.index("--reviews") + 1] if "--reviews" in a else None
    dp = a[a.index("--disputes") + 1] if "--disputes" in a else None
    lines, errs = state(tid, rd, dp)
    for (rv_, fid), L in sorted(lines.items()):
        print(f"{tid}\t{rv_}\t{fid}\t{L['state']}\t{L['label']}\t{L['score']}\t{L['src']}")
    if not lines:
        print(f"{tid}\t(no scored findings)")
    for e in errs:
        print("ERROR\t" + e)
    print(f"{tid}\t{'ACCEPTED' if accepted(lines) else 'OPEN'}\t{sum(L['state'] in OPEN_STATES for L in lines.values())} open")
