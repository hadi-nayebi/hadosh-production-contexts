#!/usr/bin/env python3
"""Owner assesses, reviewer checks the assessment (Hadi 2026-12-15 18:48; supersedes the 18:33 flow). Video-agnostic.

  dispute_state.py <TYPE> [--reviews DIR] [--disputes FILE]   print every problem's state + ACCEPTED/OPEN, exit 0
  dispute_state.py --check-resp <TYPE>-<owner>-resp<N>.md       exit 0 = valid owner response, 3 = refused
  dispute_state.py --selftest

Who is who: the writer of a type is its OWNER; the other lead is its REVIEWER.
Problem id = r<N>-<k>: the line `problem: (k) ...` in review round N of the reviewer.

 1. Reviewer, review `<TYPE>-<reviewer>-r<N>.md`, brings problems only, never their severity:
      problem: (k) <what is wrong> | planted: <command> exit <n>
    A review with no problems is an accept.
 2. Owner, `<TYPE>-<owner>-resp<N>.md`, assesses EVERY problem of round N first:
      r<N>-<k>: major L<a>xI<b>=<s> why: <reason>      (s >= RISK_BAR)
      r<N>-<k>: minor L<a>xI<b>=<s> why: <reason>      (s <  RISK_BAR)
 3. Owner says major -> it is fixed. No agreement step. Owner may log the fix:  r<N>-<k>: fixed <version/script + test>
    The reviewer's next round confirms:  r<N>-<k>: verified <planted command> exit <n>
 4. Owner says minor -> the reviewer's next round either
      r<N>-<k>: agree                                            -> parked in _later/<TYPE>.md
      r<N>-<k>: major L<a>xI<b>=<s> why: <reason> evidence: <...> -> overridden: now major, the owner must fix it
    After an override the owner may argue ONCE:  r<N>-<k>: counter evidence: <...>
    and the reviewer answers  r<N>-<k>: agree  (parked)  or  r<N>-<k>: hold  (stays major until fixed).
    Only if the owner refuses to fix after a hold:  r<N>-<k>: refuse evidence: <...>  -> disputed, goes to
    _plan_jobs/HADI_DISPUTES.md. Hadi's ruling is a line there:  <TYPE> r<N>-<k>: hadi major|minor <ref>
 A type is ACCEPTED only when every problem is major-verified or parked.
 Files listed in _reviews/.convergence_baseline predate this flow and are skipped.
"""
import os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RISK_BAR = 9
REV = re.compile(r"^([A-Z0-9]+(?:-[A-Z0-9]+)+)-(ravi|noema)-r(\d+)\.md$")
RESP = re.compile(r"^([A-Z0-9]+(?:-[A-Z0-9]+)+)-(ravi|noema)-resp(\d+)\.md$")
RISK = re.compile(r"\bL([1-5])\s*[x\u00d7*]\s*I([1-5])\s*=\s*(\d+)", re.I)
WHY = re.compile(r"\bwhy:\s*(\S+(?:\s+\S+){2,})", re.I)
EVID = re.compile(r"\bevidence:\s*(\S+(?:\s+\S+){2,})", re.I)
EXIT = re.compile(r"\bexits?\s*\[?\d", re.I)
PROBLEM = re.compile(r"^problem:\s*\((\d+)\)\s*(.*)$", re.M)
OWNER_MOVES = ("major", "minor", "fixed", "counter", "refuse")
REVIEWER_MOVES = ("verified", "agree", "major", "hold")
MOVE = re.compile(r"^(r\d+-\d+):\s*(major|minor|fixed|counter|refuse|verified|agree|hold)\b(.*)$", re.M)

STATES = ("owner-unassessed", "major-open", "major-fixed-unverified", "major-verified",
          "minor-awaiting-reviewer", "parked", "overridden-major", "disputed->Hadi")
CLOSED = ("major-verified", "parked")
OPEN_STATES = tuple(s for s in STATES if s not in CLOSED)


def problems(text, n):
    """[(id, line)] for problem lines of round n."""
    return [(f"r{n}-{m.group(1)}", m.group(0)) for m in PROBLEM.finditer(text)]


def problem_line_errors(line):
    """A reviewer brings the problem, never its severity."""
    errs = []
    if RISK.search(line) or re.search(r"\b(risk|severity)\b", line, re.I):
        errs.append("carries a score — the owner assesses, the reviewer only brings the problem")
    if re.search(r"\b(major|minor)\b", line, re.I):
        errs.append("labels itself major/minor — the owner assesses first")
    if not re.search(r"\|\s*planted:\s*\S", line):
        errs.append("no `| planted: <command> exit <n>`")
    elif not EXIT.search(line.split("planted:", 1)[1]):
        errs.append("planted command has no exit code")
    return errs


def score(rest):
    r = RISK.search(rest)
    return (int(r.group(1)), int(r.group(2)), int(r.group(3))) if r else None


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
    """Return ({(reviewer, id): dict(state, ...)}, errors).
    upto=(reviewer, N): include that reviewer's rounds <= N and the owner's resp < N (judging review round N)."""
    rdir = rdir or os.path.join(HERE, "_reviews")
    disputes = disputes or os.path.join(HERE, "_plan_jobs", "HADI_DISPUTES.md")
    base = base_set(rdir)
    revs, resps = {}, {}
    for f in os.listdir(rdir):
        if f in base:
            continue
        m = REV.match(f)
        if m and m.group(1) == tid:
            revs.setdefault(m.group(2), {})[int(m.group(3))] = os.path.join(rdir, f)
        m = RESP.match(f)
        if m and m.group(1) == tid:
            resps.setdefault(m.group(2), {})[int(m.group(3))] = os.path.join(rdir, f)
    hadi = hadi_rulings(disputes, tid)
    lines, errs = {}, []
    for reviewer, rounds in revs.items():
        owner = "noema" if reviewer == "ravi" else "ravi"
        tl = [(n, 0, "reviewer", f) for n, f in rounds.items() if not (upto and reviewer == upto[0] and n > upto[1])]
        tl += [(n, 1, "owner", f) for n, f in resps.get(owner, {}).items() if not (upto and reviewer == upto[0] and n >= upto[1])]
        for n, _, side, f in sorted(tl):
            name = os.path.basename(f)
            text = open(f, encoding="utf-8").read()
            for mid, kind, rest in MOVE.findall(text):
                L = lines.get((reviewer, mid))
                if not L:
                    errs.append(f"{name}: {mid} names no problem of {reviewer}'s reviews")
                    continue
                e = apply(L, side, kind, rest)
                errs += [f"{name}: {mid}: {x}" for x in e]
                if not e:
                    L["history"].append((side, kind, name))
            if side == "reviewer":
                for pid, line in problems(text, n):
                    for x in problem_line_errors(line):
                        errs.append(f"{name}: {pid}: {x}")
                    lines[(reviewer, pid)] = dict(state="owner-unassessed", line=line, score=None, history=[],
                                                  reviewer=reviewer, src=name, countered=False, held=False)
            else:
                for (rv, pid), L in lines.items():
                    if rv == reviewer and pid.startswith(f"r{n}-") and L["state"] == "owner-unassessed":
                        errs.append(f"{name}: {pid} unanswered — the owner assesses every problem of r{n} (major|minor LxI why)")
    for (rv, pid), L in lines.items():
        if pid in hadi and L["state"] == "disputed->Hadi":
            L["state"] = "parked" if hadi[pid] == "minor" else "overridden-major"
            L["held"], L["hadi"] = True, hadi[pid]
    return lines, errs


def apply(L, side, kind, rest):
    """Apply one move to a problem; return shape/sequence errors (empty = applied)."""
    st = L["state"]
    if side == "owner" and kind not in OWNER_MOVES:
        return [f"`{kind}` is a reviewer move"]
    if side == "reviewer" and kind not in REVIEWER_MOVES:
        return [f"`{kind}` is an owner move"]
    sc = score(rest)
    if side == "owner" and kind in ("major", "minor"):
        if st != "owner-unassessed":
            return [f"owner assessment while problem is {st} (assess once)"]
        if not sc:
            return [f"{kind} without L<a>xI<b>=<s>"]
        if sc[0] * sc[1] != sc[2]:
            return [f"arithmetic L{sc[0]}xI{sc[1]} is {sc[0] * sc[1]}, not {sc[2]}"]
        if kind == "major" and sc[2] < RISK_BAR:
            return [f"major scored {sc[2]} < bar {RISK_BAR}"]
        if kind == "minor" and sc[2] >= RISK_BAR:
            return [f"minor scored {sc[2]} >= bar {RISK_BAR} — that is major, fix it"]
        if not WHY.search(rest):
            return [f"{kind} without why: (>=3 words)"]
        L["score"], L["state"] = sc[2], ("major-open" if kind == "major" else "minor-awaiting-reviewer")
        return []
    if side == "owner" and kind == "fixed":
        if st not in ("major-open", "overridden-major"):
            return [f"fixed while problem is {st}"]
        if len(rest.split()) < 2:
            return ["fixed without the version bump or script + test it names"]
        L["state"] = "major-fixed-unverified"
        return []
    if side == "owner" and kind == "counter":
        if st != "overridden-major" or L["held"]:
            return [f"counter only answers a fresh reviewer override (problem is {st}{', held' if L['held'] else ''})"]
        if L["countered"]:
            return ["the owner may counter an override once"]
        if not EVID.search(rest):
            return ["counter without evidence: (>=3 words)"]
        L["countered"] = True
        return []
    if side == "owner" and kind == "refuse":
        if st != "overridden-major" or not L["held"] or L.get("hadi"):
            return [f"refuse only after a reviewer hold (problem is {st})"]
        if not EVID.search(rest):
            return ["refuse without evidence: (>=3 words)"]
        L["state"] = "disputed->Hadi"
        return []
    # reviewer moves
    if kind == "verified":
        if st not in ("major-open", "major-fixed-unverified", "overridden-major"):
            return [f"verified while problem is {st}"]
        if not EXIT.search(rest):
            return ["verified without planted command exit code"]
        L["state"] = "major-verified"
        return []
    if kind == "agree":
        if st == "minor-awaiting-reviewer" or (st == "overridden-major" and L["countered"] and not L["held"]):
            L["state"] = "parked"
            return []
        return [f"agree while problem is {st} (a major from the owner needs no agreement — it is fixed)"]
    if kind == "major":
        if st != "minor-awaiting-reviewer":
            return [f"override while problem is {st}"]
        if not sc or sc[0] * sc[1] != sc[2] or sc[2] < RISK_BAR:
            return [f"override needs L<a>xI<b>=<s> with s >= {RISK_BAR} and correct arithmetic"]
        if not WHY.search(rest) or not EVID.search(rest):
            return ["override needs why: and evidence: (>=3 words each)"]
        L["score"], L["state"] = sc[2], "overridden-major"
        return []
    if kind == "hold":
        if st != "overridden-major" or not L["countered"] or L["held"]:
            return [f"hold only answers an owner counter (problem is {st})"]
        L["held"] = True
        return []
    return [f"unknown move {kind}"]


def accepted(lines):
    return all(L["state"] in CLOSED for L in lines.values())


def resp_errors(path, rdir=None):
    name = os.path.basename(path)
    m = RESP.match(name)
    if not m:
        return [f"{name}: not named <TYPE>-<owner>-resp<N>.md"]
    lines, errs = state(m.group(1), rdir or os.path.dirname(os.path.abspath(path)))
    mine = [e for e in errs if e.startswith(name + ":")]
    if not MOVE.search(open(path, encoding="utf-8").read()):
        mine.append(f"{name}: no `r<N>-<k>: major|minor|fixed|counter|refuse ...` line")
    return mine


# ---------------------------------------------------------------- selftest
W = " why: an honest worker hits this"
EV = " evidence: renderer v3 writes a sentinel frame"
def rv(n, body, verdict="problems"):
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
    P1 = "problem: (1) empty render passes the check | planted: truncate -s0 out.png; check exit 0\n"
    P2 = "problem: (2) fullwidth key passes | planted: printf 'ｋey' > k; check exit 0\n"
    r1 = {"X-ONE-noema-r1.md": rv(1, P1 + P2)}
    st = lambda d: {k[1]: v["state"] for k, v in state("X-ONE", d, os.path.join(d, "H.md"))[0].items()}
    er = lambda d: state("X-ONE", d, os.path.join(d, "H.md"))[1]
    acc = lambda d: accepted(state("X-ONE", d, os.path.join(d, "H.md"))[0])
    rc = lambda f: (lambda d: not resp_errors(os.path.join(d, f), d))
    A = "r1-1: major L3xI4=12" + W + "\nr1-2: minor L1xI4=4" + W + "\n"
    run("problems start owner-unassessed", r1, st, {"r1-1": "owner-unassessed", "r1-2": "owner-unassessed"})
    run("reviewer score on a problem line refused", {"X-ONE-noema-r1.md": rv(1, P1.replace(" | planted", ", risk L3xI4=12 | planted"))},
        lambda d: any("carries a score" in e for e in er(d)), True)
    run("reviewer major/minor label on a problem line refused", {"X-ONE-noema-r1.md": rv(1, P1.replace("empty", "major: empty"))},
        lambda d: any("labels itself" in e for e in er(d)), True)
    run("problem without planted exit refused", {"X-ONE-noema-r1.md": rv(1, "problem: (1) empty render passes | planted: run it\n")},
        lambda d: bool(er(d)), True)
    run("unanswered problem in a resp refused", {**r1, "X-ONE-ravi-resp1.md": "r1-1: major L3xI4=12" + W + "\n"}, rc("X-ONE-ravi-resp1.md"), False)
    run("owner minor >= bar refused", {**r1, "X-ONE-ravi-resp1.md": "r1-1: minor L3xI3=9" + W + "\nr1-2: minor L1xI4=4" + W + "\n"},
        rc("X-ONE-ravi-resp1.md"), False)
    run("owner major < bar refused", {**r1, "X-ONE-ravi-resp1.md": "r1-1: major L2xI4=8" + W + "\nr1-2: minor L1xI4=4" + W + "\n"},
        rc("X-ONE-ravi-resp1.md"), False)
    run("owner assessment without why refused", {**r1, "X-ONE-ravi-resp1.md": "r1-1: major L3xI4=12\nr1-2: minor L1xI4=4" + W + "\n"},
        rc("X-ONE-ravi-resp1.md"), False)
    run("valid resp accepted", {**r1, "X-ONE-ravi-resp1.md": A}, rc("X-ONE-ravi-resp1.md"), True)
    run("owner major -> major-open, owner minor -> minor-awaiting-reviewer", {**r1, "X-ONE-ravi-resp1.md": A}, st,
        {"r1-1": "major-open", "r1-2": "minor-awaiting-reviewer"})
    run("owner major not fixed blocks accept", {**r1, "X-ONE-ravi-resp1.md": A, "X-ONE-noema-r2.md": rv(2, "r1-2: agree\n")}, acc, False)
    run("reviewer agree on an owner major refused (no agreement step)", {**r1, "X-ONE-ravi-resp1.md": A, "X-ONE-noema-r2.md": rv(2, "r1-1: agree\n")},
        lambda d: bool(er(d)), True)
    run("accept refused with minor-awaiting-reviewer",
        {**r1, "X-ONE-ravi-resp1.md": A, "X-ONE-noema-r2.md": rv(2, "r1-1: verified planted empty render exit 1\n")}, acc, False)
    done = {**r1, "X-ONE-ravi-resp1.md": A + "r1-1: fixed v3 check parses frames, planted test added\n",
            "X-ONE-noema-r2.md": rv(2, "r1-1: verified planted empty render exit 1\nr1-2: agree\n", "accept")}
    run("fix verified + minor agreed -> ACCEPTED", done, acc, True)
    run("fixed logged -> major-fixed-unverified", {**r1, "X-ONE-ravi-resp1.md": A + "r1-1: fixed v3 check parses frames\n"}, st,
        {"r1-1": "major-fixed-unverified", "r1-2": "minor-awaiting-reviewer"})
    run("verified without exit code refused", {**done, "X-ONE-noema-r2.md": rv(2, "r1-1: verified looks right\nr1-2: agree\n")},
        lambda d: bool(er(d)), True)
    OV = "r1-2: major L3xI4=12 why: real producers write fullwidth keys" + EV + "\n"
    ov = {**r1, "X-ONE-ravi-resp1.md": A, "X-ONE-noema-r2.md": rv(2, "r1-1: verified planted exit 1\n" + OV)}
    run("reviewer override forces a fix (overridden-major, type OPEN)", ov, lambda d: (st(d)["r1-2"], acc(d)), ("overridden-major", False))
    run("override without evidence refused", {**ov, "X-ONE-noema-r2.md": rv(2, "r1-2: major L3xI4=12" + W + "\n")}, lambda d: bool(er(d)), True)
    run("override below bar refused", {**ov, "X-ONE-noema-r2.md": rv(2, "r1-2: major L2xI4=8" + W + EV + "\n")}, lambda d: bool(er(d)), True)
    fixov = {**ov, "X-ONE-ravi-resp2.md": "r1-2: fixed v4 key canonicalised\n", "X-ONE-noema-r3.md": rv(3, "r1-2: verified planted fullwidth exit 1\n", "accept")}
    run("overridden major fixed and verified -> ACCEPTED", fixov, acc, True)
    ctr = {**ov, "X-ONE-ravi-resp2.md": "r1-2: counter" + EV + "\n"}
    run("owner counter + reviewer agree -> parked", {**ctr, "X-ONE-noema-r3.md": rv(3, "r1-2: agree\n", "accept")}, st, {"r1-1": "major-verified", "r1-2": "parked"})
    run("counter without evidence refused", {**ov, "X-ONE-ravi-resp2.md": "r1-2: counter it is fine\n"}, rc("X-ONE-ravi-resp2.md"), False)
    held = {**ctr, "X-ONE-noema-r3.md": rv(3, "r1-2: hold\n")}
    run("hold keeps it overridden-major", held, st, {"r1-1": "major-verified", "r1-2": "overridden-major"})
    run("second counter refused", {**held, "X-ONE-ravi-resp3.md": "r1-2: counter" + EV + " again\n"}, rc("X-ONE-ravi-resp3.md"), False)
    run("refuse before a hold refused", {**ov, "X-ONE-ravi-resp2.md": "r1-2: refuse" + EV + "\n"}, rc("X-ONE-ravi-resp2.md"), False)
    ref = {**held, "X-ONE-ravi-resp3.md": "r1-2: refuse" + EV + "\n"}
    run("refuse after hold -> disputed->Hadi", ref, st, {"r1-1": "major-verified", "r1-2": "disputed->Hadi"})
    run("Hadi minor ruling parks it", {**ref, "H.md": "- X-ONE r1-2: hadi minor msg-1\n"}, acc, True)
    run("Hadi major ruling keeps it owed", {**ref, "H.md": "- X-ONE r1-2: hadi major msg-1\n"}, st, {"r1-1": "major-verified", "r1-2": "overridden-major"})
    run("baseline files skipped", {**r1, ".convergence_baseline": "X-ONE-noema-r1.md\n"}, st, {})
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
    for (rv_, pid), L in sorted(lines.items()):
        extra = " (countered, awaiting reviewer)" if L["state"] == "overridden-major" and L["countered"] and not L["held"] else ""
        print(f"{tid}\t{rv_}\t{pid}\t{L['state']}{extra}\t{L['score'] if L['score'] is not None else '-'}\t{L['src']}")
    if not lines:
        print(f"{tid}\t(no problems under the 18:48 flow)")
    for e in errs:
        print("ERROR\t" + e)
    print(f"{tid}\t{'ACCEPTED' if accepted(lines) else 'OPEN'}\t{sum(L['state'] in OPEN_STATES for L in lines.values())} open")
