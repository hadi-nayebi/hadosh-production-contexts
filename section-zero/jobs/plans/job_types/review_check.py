#!/usr/bin/env python3
"""Review-depth gate v2 (video-agnostic). PREPARED, NOT ACTIVE: switch from review_check.py only
between review waves, announced in the inbox first (Noema gate attack 2026-12-15 12:13 EST).

  review_check_v2.py <review.md> <type.md>   exit 0 = deep enough, 3 = refused (reasons named)
  review_check_v2.py --selftest
  (f) every change line carries `risk L<1-5>xI<1-5>=<score>` >= RISK_BAR (9), `why:` and an exit code
      (Hadi 18:23); lower-value findings go to _plan_jobs/HARDENING.md with their score
  review_check.py <review.md> <type.md> --require-claim   also refuse without a claim.py lock (opt-in)
  review_check_v2.py --impact [reviews_dir]  run over every current review vs its type (via ASSIGNMENT group)

Everything review_check.py v1 demanded, plus refusals that make a generic fake impossible:
  (a) header (first 5 lines) names the exact type_id (word boundary) AND its current version (vN)
  (b) step lines: no exact or near duplicates (word-set Jaccard >= 0.8), and each shares at least
      one content word with the body step it reviews
  (c) every type id on a deps:/producer line exists in ASSIGNMENT.md
  (d) verdict accept must record a planted run with an exit code
  (e) deliverable lines: planted-fail texts are not duplicates of each other (one generic phrase
      pasted under every deliverable is a fake)
Deliverable count reads front matter with JSON, then YAML (v1 over-counted when JSON failed:
it counted the word "check", which demanded deliverable lines the type does not have).
"""
import json, os, re, sys, tempfile

try:
    import yaml
except Exception:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.abspath(__file__))
GROUP_PREFIX = {"transcript": "T", "audio": "A", "visual": "V", "structure": "S"}
STOP = set(("the and for with from this that then than into each step min stamp claim work file "
            "type when only looks fine enough overall thorough good right okay well done here there "
            "should would could must also just very more most some").split())
ID_RE = r"\b[A-Z]{2,}(?:-[A-Z0-9]+)+\b"


def words(txt):
    return {w for w in re.findall(r"[a-z][a-z0-9_-]{3,}", txt.lower()) if w not in STOP}


def jaccard(a, b):
    a, b = set(a.lower().split()), set(b.lower().split())
    return len(a & b) / len(a | b) if a | b else 1.0


def assignment(path=None):
    a = path or os.path.join(HERE, "ASSIGNMENT.md")
    rows = {}
    try:
        for m in re.finditer(r"^\|\s*\d+\s*\|\s*([A-Z0-9]+(?:-[A-Z0-9]+)+)\s*\|\s*([a-z]+)\s*\|", open(a, encoding="utf-8").read(), re.M):
            rows[m.group(1)] = m.group(2)
    except OSError:
        pass
    return rows


def count_deliverables(fm):
    d = re.search(r"^deliverables:\s*(\[.*\])\s*$", fm, re.M)
    if d:
        try:
            return len(json.loads(d.group(1)))
        except Exception:
            pass
    if yaml:
        try:
            data = yaml.safe_load(fm.lstrip("-\n"))
            if isinstance(data, dict) and isinstance(data.get("deliverables"), list):
                return len(data["deliverables"])
        except Exception:
            pass
    return d.group(1).count('"check"') if d else 0


def parse_type(path):
    t = open(path, encoding="utf-8").read()
    body = t[4:] if t.startswith("---\n") else t
    fm = body.split("\n---\n", 1)[0]
    m = re.search(r"^## 3\. Steps.*?\n(.*?)(?=^## )", t, re.S | re.M)
    step_txt = {}
    if m:
        for sm in re.finditer(r"^(\d+)\. (.*)$", m.group(1), re.M):
            step_txt[int(sm.group(1))] = sm.group(2)
    tid = re.search(r"^type_id:\s*(\S+)", fm, re.M)
    ver = re.search(r"^version:\s*(\d+)", fm, re.M)
    g = re.search(r"^standards_groups:\s*\[(.*?)\]", fm, re.M)
    groups = [x.strip(' "\'') for x in g.group(1).split(",") if x.strip()] if g else []
    return (sorted(step_txt), count_deliverables(fm), groups,
            tid.group(1) if tid else "", ver.group(1) if ver else "", step_txt)


def check(review, typ, catalog=None):
    """Return list of (rule, message)."""
    steps, n_deliv, groups, tid, ver, step_txt = parse_type(typ)
    r = open(review, encoding="utf-8").read()
    errs = []
    head = "\n".join(r.splitlines()[:5])
    # (a) header
    if tid and not re.search(rf"(?<![A-Z0-9-]){re.escape(tid)}(?![A-Z0-9-])", head):
        errs.append(("a-header", f"header: does not name type_id {tid}"))
    if ver:
        tline = re.search(rf"^type:\s*{re.escape(tid)}\s+v(\d+)", head, re.M) if tid else None
        named = [x or y for x, y in re.findall(r"\bv(\d+)\b|version[: ]+(\d+)\b", head, re.I)]
        if tline and tline.group(1) != ver:
            errs.append(("a-header", f"header: reviews v{tline.group(1)}, type is now v{ver}"))
        elif not tline and (ver not in named or max(int(n) for n in named) != int(ver)):
            errs.append(("a-header", f"header: does not name current version v{ver}"))
    # steps (v1 depth + (b))
    lines = {}
    for n in steps:
        m = re.search(rf"^step {n}:\s*(.+)$", r, re.M)
        if not m or len(m.group(1).split()) < 6:
            errs.append(("v1-step", f"step {n}: missing or too thin (<6 words)"))
            continue
        txt = m.group(1)
        for k, other in lines.items():
            if jaccard(txt, other) >= 0.8:
                errs.append(("b-step-dup", f"step {n}: duplicate/near-duplicate of step {k} line"))
                break
        lines[n] = txt
        if step_txt.get(n) and not (words(txt) & words(step_txt[n])):
            errs.append(("b-step-content", f"step {n}: shares no content word with the step it reviews"))
    # deliverables (v1 + (e))
    planted = {}
    for i in range(1, n_deliv + 1):
        m = re.search(rf"^deliverable {i}:.*planted-fail:\s*(\S.*)$", r, re.M)
        if not m:
            errs.append(("v1-deliverable", f"deliverable {i}: missing or no planted-fail"))
            continue
        p = " ".join(m.group(1).lower().split())
        for k, other in planted.items():
            if jaccard(p, other) >= 0.8:
                errs.append(("e-planted-dup", f"deliverable {i}: planted-fail duplicates deliverable {k}"))
                break
        planted[i] = p
    # standards (v1)
    m = re.search(r"^standards:\s*(.+)$", r, re.M)
    cited = re.findall(r"\b([TAVS])\d+\b", m.group(1)) if m else []
    for g in groups:
        p = GROUP_PREFIX.get(g)
        if p and p not in cited:
            errs.append(("v1-standards", f"standards: no {g} id cited"))
    # (c) deps / producer lines
    dep_lines = re.findall(r"^(?:deps|producers?):\s*(.+)$", r, re.M | re.I)
    dep_ids = [d for line in dep_lines for d in re.findall(ID_RE, line)]
    if not dep_ids:
        errs.append(("v1-deps", "deps: no producing type id named"))
    else:
        cat = catalog if catalog is not None else set(assignment())
        if cat:
            for d in dict.fromkeys(dep_ids):
                if d not in cat:
                    errs.append(("c-deps-catalog", f"deps: {d} is not a catalog type"))
    # verdict (v1 + (d))
    v = re.search(r"^verdict:\s*(accept|change|reject)\s*$", r, re.M)
    if not v:
        errs.append(("v1-verdict", "verdict: missing"))
    elif v.group(1) != "accept" and not re.search(r"^change:\s*\S+", r, re.M):
        errs.append(("v1-verdict", "verdict change/reject without a change: line"))
    elif v.group(1) == "accept" and not re.search(r"planted[^\n]*exit\s*\d|exit\s*\d[^\n]*planted", r, re.I):
        errs.append(("d-accept-exit", "verdict accept without a planted exit code recorded"))
    errs += convergence_errors(review, r, tid, catalog)
    return errs


# ---------------------------------------------------------------- (f) risk gate (supersedes the 17:25 PRIOR/EDGE-only gate)
# Hadi 2026-12-15 18:23: hunting for problems is legitimate review work; what decides is each finding's value —
# how likely it is to hit a real job and how bad it is. No hard stop on rounds; a bar on which problems get fixed.
# Every change line of a change/reject verdict (any round) carries
#   risk L<1-5>xI<1-5>=<score>  why: <short reason>     and the planted command's exit code.
#   L = likelihood a real instance hits it in normal production (honest workers, real files).
#       Adversarial unicode/decoration/negation forms are L1 unless a named real producer emits them.
#   I = impact if it does: 5 wrong data reaches live/approved, 4 wrong verdict or merge,
#       3 job stalls or must redo, 2 noisy failure caught by another check, 1 cosmetic.
# A change line must score >= RISK_BAR; anything lower goes to _plan_jobs/HARDENING.md with its score
# (so an L1 finding can never block, 1x5=5). PRIOR r<M>-<j>: / EDGE <TYPE>: marks stay optional context and are
# validated when present. Reviews listed in _reviews/.convergence_baseline (files that existed when a gate
# landed) are grandfathered.
RISK_BAR = 9
REV_NAME = re.compile(r"^([A-Z0-9]+(?:-[A-Z0-9]+)+)-(ravi|noema)-r(\d+)\.md$")
MARK = re.compile(r"^change:\s*(?:\(\d+\)\s*)?(?:PRIOR\s+r(\d+)-(\d+)\s*:|EDGE\s+([A-Z0-9]+(?:-[A-Z0-9]+)+)\s*:)(.*)$")
RISK = re.compile(r"\brisk\s+L([1-5])\s*[x\u00d7*]\s*I([1-5])\s*=\s*(\d+)", re.I)
WHY = re.compile(r"\bwhy:\s*(\S+(?:\s+\S+){2,})", re.I)
EXIT = re.compile(r"\bexits?\s*\[?\d", re.I)


def change_lines(text):
    return re.findall(r"^change:.*$", text, re.M)


def later_lines(text):
    return re.findall(r"^later:.*$", text, re.M)


def baseline(rdir):
    try:
        return set(x.strip() for x in open(os.path.join(rdir, ".convergence_baseline"), encoding="utf-8") if x.strip())
    except OSError:
        return set()


def risk_of(line):
    """(L, I, score) or None."""
    m = RISK.search(line)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def convergence_errors(review, text, tid, catalog=None):
    name = os.path.basename(review)
    m = REV_NAME.match(name)
    if not m:
        return []
    rtid, who, n = m.group(1), m.group(2), int(m.group(3))
    rdir = os.path.dirname(os.path.abspath(review))
    if name in baseline(rdir):
        return []
    v = re.search(r"^verdict:\s*(accept|change|reject)\s*$", text, re.M)
    if not v:
        return []
    errs = []
    # DO LATER lines (Hadi 18:31): `later: (k) <finding>, risk LxI=s why: ...` — scored, strictly below the bar,
    # archived per type in _later/<TYPE>.md. Allowed under any verdict.
    for i, line in enumerate(later_lines(text), 1):
        r = risk_of(line)
        if not r:
            errs.append(("f-risk", f"later line {i}: no `risk L<1-5>xI<1-5>=<score>`"))
        elif r[0] * r[1] != r[2]:
            errs.append(("f-risk", f"later line {i}: risk L{r[0]}xI{r[1]}={r[2]} — arithmetic is {r[0] * r[1]}"))
        elif r[2] >= RISK_BAR:
            errs.append(("f-risk", f"later line {i}: risk {r[2]} >= bar {RISK_BAR} is DO NOW — make it a change line "
                                   f"and the verdict change"))
        if not WHY.search(line):
            errs.append(("f-risk", f"later line {i}: no `why:` (>=3 words)"))
    # agreed-severity flow (Hadi 18:33): this file's agree/hold/verified moves must be valid, and an accept is
    # refused while any earlier scored line of this reviewer on this type is still open (see dispute_state.py)
    try:
        sys.path.insert(0, HERE)
        import dispute_state as ds
        lines, derrs = ds.state(rtid, rdir, upto=(who, n))
        errs += [("g-dispute", e) for e in derrs if e.startswith(name + ":")]
        if v.group(1) == "accept":
            for (rv_, fid), L in sorted(lines.items()):
                if rv_ == who and L["state"] in ds.OPEN_STATES:
                    full, _ = ds.state(rtid, rdir)
                    if full.get((rv_, fid), L)["state"] in ds.OPEN_STATES:
                        errs.append(("g-dispute", f"accept while {fid} is {full.get((rv_, fid), L)['state']} — every line must "
                                                  f"be PARKED or FIXED (dispute_state.py {rtid})"))
    except ImportError:
        errs.append(("g-dispute", "dispute_state.py missing next to review_check.py"))
    if v.group(1) == "accept":
        for i, line in enumerate(change_lines(text), 1):
            r = risk_of(line)
            if r and r[2] >= RISK_BAR:
                errs.append(("f-risk", f"accept carries change line {i} at risk {r[2]} >= bar {RISK_BAR} — DO NOW "
                                       f"findings need verdict change"))
            else:
                errs.append(("f-risk", f"accept carries change line {i} — below-bar findings are `later:` lines "
                                       f"(archived in _later/<TYPE>.md)"))
        return errs
    priors = {}
    for f in os.listdir(rdir):
        pm = REV_NAME.match(f)
        if pm and pm.group(1) == rtid and pm.group(2) == who and int(pm.group(3)) < n:
            priors[int(pm.group(3))] = os.path.join(rdir, f)
    cat = catalog if catalog is not None else set(assignment())
    if not change_lines(text):
        errs.append(("f-risk", f"verdict {v.group(1)} has no change line at or above bar {RISK_BAR} — all below-bar "
                               f"findings means verdict accept with `later:` lines"))
    for i, line in enumerate(change_lines(text), 1):
        r = risk_of(line)
        if not r:
            errs.append(("f-risk", f"change line {i}: no `risk L<1-5>xI<1-5>=<score>` — score likelihood x impact"))
        else:
            L, I, sc = r
            if L * I != sc:
                errs.append(("f-risk", f"change line {i}: risk L{L}xI{I}={sc} — arithmetic is {L * I}"))
            elif sc < RISK_BAR:
                errs.append(("f-risk", f"change line {i}: risk {sc} < bar {RISK_BAR} — park it in "
                                       f"_later/<TYPE>.md as a `later:` line (DO LATER); if no line reaches the bar the verdict is accept"))
        if not WHY.search(line):
            errs.append(("f-risk", f"change line {i}: no `why:` (>=3 words) explaining the likelihood and impact"))
        if not EXIT.search(line):
            errs.append(("f-risk", f"change line {i}: no planted command exit code"))
        mm = MARK.match(line)
        if not mm:
            continue
        if mm.group(3):
            et = mm.group(3)
            if et == (tid or rtid):
                errs.append(("f-risk", f"change line {i}: EDGE must name another type, not {et}"))
            elif cat and et not in cat:
                errs.append(("f-risk", f"change line {i}: EDGE {et} is not a catalog type"))
            continue
        pm_, pj = int(mm.group(1)), int(mm.group(2))
        if pm_ not in priors:
            errs.append(("f-risk", f"change line {i}: PRIOR r{pm_} — no earlier {rtid}-{who}-r{pm_}.md"))
            continue
        plines = change_lines(open(priors[pm_], encoding="utf-8").read())
        if not 1 <= pj <= len(plines):
            errs.append(("f-risk", f"change line {i}: PRIOR r{pm_}-{pj} — r{pm_} has {len(plines)} change lines"))
    return errs


# ---------------------------------------------------------------- selftest
TYPE = """---
type_id: X-ONE
version: 2
standards_groups: ["audio", "structure"]
deliverables: [{"kind": "file", "check": "test -s a"}, {"kind": "hq_note", "check": "test -s b"}]
---
# X-ONE
## 3. Steps (stamp)
1. Claim (1 min): fresh head.
2. Do the atomic thing matching the plan row (3 min).
## 4. Done-check
"""
TYPE_YAML = TYPE.replace('deliverables: [{"kind": "file", "check": "test -s a"}, {"kind": "hq_note", "check": "test -s b"}]',
                         "deliverables: [{kind: file, check: 'test -s a'}, {kind: hq_note, check: 'test -s b'}]")
GOOD = """# X-ONE deep review r2 — v2
type: X-ONE v2
step 1: claim at fresh head precedes work so first-commit-wins holds
step 2: the thing is one atomic change matching the plan row cited
deliverable 1: test -s only proves non-empty; planted-fail: whitespace-only file passes, exit 0 seen
deliverable 2: note path resolved at mint; planted-fail: note missing from the submit commit
standards: A5 S1
deps: ASSET-PLAN produces the row
verdict: change
change: deliverable 1 must parse the file, whitespace file exit 0, risk L3xI3=9 why: honest empty render happens on crash
"""
CAT = {"ASSET-PLAN", "REV-ROW", "SYS-LENS", "X-ONE"}


def noema_fake(tid, ver, nsteps, ndeliv):
    """Noema's generic fake (gate attack 12:13): identical step lines, generic planted-fail,
    deps FAKE-TYPE, verdict accept. Header names the type so only the content rules can stop it."""
    s = "".join(f"step {i}: this step looks fine and thorough enough overall\n" for i in range(1, nsteps + 1))
    d = "".join(f"deliverable {i}: checked it; planted-fail: something bad\n" for i in range(1, ndeliv + 1))
    return f"# {tid} deep review r9 — v{ver}\n{s}{d}standards: T1 A1 V1 S1\ndeps: FAKE-TYPE\nverdict: accept\n"


def selftest():
    d = tempfile.mkdtemp()
    tp = os.path.join(d, "t.md"); open(tp, "w").write(TYPE)
    ty = os.path.join(d, "ty.md"); open(ty, "w").write(TYPE_YAML)
    CHG = "change: deliverable 1 must parse the file, whitespace file exit 0, risk L3xI3=9 why: honest empty render happens on crash\n"
    acc = GOOD.replace("verdict: change\n" + CHG, "verdict: accept\n")
    cases = [
        # the 7 original v1 cases
        ("good full review accepted", GOOD, tp, True),
        ("front-matter-only review refused", "verdict: accept\nstandards: A5 S1\ndeps: ASSET-PLAN\n", tp, False),
        ("thin step refused", GOOD.replace("step 2: the thing is one atomic change matching the plan row cited", "step 2: ok"), tp, False),
        ("no planted-fail refused", GOOD.replace("planted-fail: note missing from the submit commit", "fine"), tp, False),
        ("missing structure standard refused", GOOD.replace("A5 S1", "A5"), tp, False),
        ("no deps type refused", GOOD.replace("ASSET-PLAN produces the row", "the plan"), tp, False),
        ("change without change line refused", GOOD.replace(CHG, ""), tp, False),
        # (a)
        ("a: wrong type_id in header refused", GOOD.replace("X-ONE", "Y-TWO"), tp, False),
        ("a: prefix-only type_id refused", GOOD.replace("X-ONE", "X-ONE-EXTRA"), tp, False),
        ("a: stale version in header refused", GOOD.replace("— v2", "— v1").replace("X-ONE v2", "X-ONE v1"), tp, False),
        ("a: type line names old version, later line mentions v2, refused", GOOD.replace("— v2", "").replace("type: X-ONE v2", "type: X-ONE v1\nnote: change line asks for v2"), tp, False),
        # (b)
        ("b: exact duplicate step refused", GOOD.replace("step 2: the thing is one atomic change matching the plan row cited", "step 2: claim at fresh head precedes work so first-commit-wins holds"), tp, False),
        ("b: near-duplicate step refused", GOOD.replace("step 2: the thing is one atomic change matching the plan row cited", "step 2: claim at fresh head precedes work so first-commit-wins holds today"), tp, False),
        ("b: content-free step refused", GOOD.replace("step 2: the thing is one atomic change matching the plan row cited", "step 2: this step looks fine and thorough enough overall"), tp, False),
        # (c)
        ("c: fake deps type refused", GOOD.replace("ASSET-PLAN produces the row", "FAKE-TYPE produces the row"), tp, False),
        ("c: fake producer line refused", GOOD + "producer: NOT-A-TYPE\n", tp, False),
        # (d)
        ("d: accept without planted exit refused", acc.replace(", exit 0 seen", ""), tp, False),
        ("d: accept with planted exit accepted", acc, tp, True),
        # (e)
        ("e: duplicate planted-fail refused", GOOD.replace("planted-fail: note missing from the submit commit", "planted-fail: whitespace-only file passes, exit 0 seen"), tp, False),
        # parser
        ("yaml deliverables counted as 2 (good accepted)", GOOD, ty, True),
        ("yaml deliverables: missing deliverable 2 refused", GOOD.replace("deliverable 2: note path resolved at mint; planted-fail: note missing from the submit commit\n", ""), ty, False),
    ]
    ok = 0
    for label, txt, typ, want in cases:
        rp = os.path.join(d, "r.md"); open(rp, "w").write(txt)
        got = not check(rp, typ, CAT)
        ok += got == want
        print(("PASS " if got == want else "FAIL ") + label)

    # (f) convergence gate: round N>=2 by the same reviewer
    cd = tempfile.mkdtemp()
    LEG = "change: (1) deliverable 1 must parse the file, exit 0\n"   # legacy unscored line: not a finding
    r1 = GOOD.replace("# X-ONE deep review r2", "# X-ONE deep review r1").replace(CHG, LEG)
    open(os.path.join(cd, "X-ONE-noema-r1.md"), "w").write(r1)
    def r2(change):
        return GOOD.replace(CHG, change)
    W = " why: real minted instance leaves it empty"
    fcases = [
        ("f: unscored change line refused", r2("change: (1) zero-width key spelling passes, exit 0\n"), "X-ONE-noema-r2.md", False),
        ("f: round 1 unscored change line refused", GOOD.replace(CHG, "change: (1) parse the file, exit 0\n"), "X-ONE-ravi-r1.md", False),
        ("f: score arithmetic mismatch refused", r2("change: (1) empty file passes, exit 0, risk L3xI4=9" + W + "\n"), "X-ONE-noema-r2.md", False),
        ("f: all-below-bar change refused", r2("change: (1) fullwidth key passes, exit 0, risk L1xI4=4" + W + "\nchange: (2) curly apostrophe negation passes, exit 0, risk L2xI4=8" + W + "\n"), "X-ONE-noema-r2.md", False),
        ("f: mixed >=9 and below-bar lines refused (low line must go to HARDENING)", r2("change: (1) empty file passes, exit 0, risk L3xI3=9" + W + "\nchange: (2) fullwidth key passes, exit 0, risk L1xI4=4" + W + "\n"), "X-ONE-noema-r2.md", False),
        ("f: one >=9 new-hunt line accepted in round 2", r2("change: (1) empty render file passes, exit 0, risk L3xI4=12" + W + "\n"), "X-ONE-noema-r2.md", True),
        ("f: L1 can never block (1x5=5)", r2("change: (1) homoglyph id passes, exit 0, risk L1xI5=5" + W + "\n"), "X-ONE-noema-r2.md", False),
        ("f: scored line without why refused", r2("change: (1) empty render file passes, exit 0, risk L3xI4=12\n"), "X-ONE-noema-r2.md", False),
        ("f: scored line without exit code refused", r2("change: (1) empty render file passes, risk L3xI4=12" + W + "\n"), "X-ONE-noema-r2.md", False),
        ("f: x-sign variant accepted", r2("change: (1) empty render file passes, exit 0, risk L3\u00d7I4=12" + W + "\n"), "X-ONE-noema-r2.md", True),
        ("f: PRIOR mark scored accepted", r2("change: (1) PRIOR r1-1: still unfixed, whitespace file exits 0, risk L3xI3=9" + W + "\n"), "X-ONE-noema-r2.md", True),
        ("f: EDGE mark scored accepted", r2("change: (1) EDGE ASSET-PLAN: plan row fails this check, exit 1, risk L5xI3=15" + W + "\n"), "X-ONE-noema-r2.md", True),
        ("f: PRIOR to a missing line refused", r2("change: (1) PRIOR r1-5: still unfixed, exit 0, risk L3xI3=9" + W + "\n"), "X-ONE-noema-r2.md", False),
        ("f: EDGE naming itself refused", r2("change: (1) EDGE X-ONE: self, exit 0, risk L3xI3=9" + W + "\n"), "X-ONE-noema-r2.md", False),
        ("f: round 2 accept verdict unaffected", acc, "X-ONE-noema-r2.md", True),
        ("f: round 1 scored change accepted", GOOD, "X-ONE-ravi-r1.md", True),
        ("f: accept with below-bar later lines accepted", acc + "later: (1) fullwidth key passes, exit 0, risk L1xI4=4" + W + "\n", "X-ONE-noema-r2.md", True),
        ("f: accept carrying an above-bar change line refused", acc + "change: (1) empty render passes, exit 0, risk L3xI4=12" + W + "\n", "X-ONE-noema-r2.md", False),
        ("f: accept carrying a below-bar change line refused (must be later:)", acc + "change: (1) fullwidth key passes, exit 0, risk L1xI4=4" + W + "\n", "X-ONE-noema-r2.md", False),
        ("f: later line at/above bar refused (DO NOW)", acc + "later: (1) empty render passes, exit 0, risk L3xI3=9" + W + "\n", "X-ONE-noema-r2.md", False),
        ("f: unscored later line refused", acc + "later: (1) fullwidth key passes\n", "X-ONE-noema-r2.md", False),
        ("f: change verdict with only later lines refused", r2("later: (1) fullwidth key passes, exit 0, risk L1xI4=4" + W + "\n"), "X-ONE-noema-r2.md", False),
        ("f: change with one >=9 line plus later lines accepted", r2("change: (1) empty render passes, exit 0, risk L3xI4=12" + W + "\nlater: (2) fullwidth key passes, exit 0, risk L1xI4=4" + W + "\n"), "X-ONE-noema-r2.md", True),
        ("g: accept refused while r1 finding is unanswered by the owner", acc, "X-ONE-noema-r2.md", "r1scored"),
        ("g: accept allowed once the owner agreed minor (parked)", acc, "X-ONE-noema-r2.md", "r1parked"),
        ("g: accept refused with an open disputed line", acc, "X-ONE-noema-r2.md", "r1disputed"),
        ("f: grandfathered unscored review unaffected", r2("change: (1) zero-width key spelling passes, exit 0\n"), "X-ONE-noema-r3.md", "base"),
    ]
    for label, txt, fname, want in fcases:
        rp = os.path.join(cd, fname); open(rp, "w").write(txt)
        if want == "base":
            open(os.path.join(cd, ".convergence_baseline"), "w").write(fname + "\n"); want = True
        if want in ("r1scored", "r1parked", "r1disputed"):
            open(os.path.join(cd, "X-ONE-noema-r1.md"), "w").write(r1.replace(LEG, "later: (1) fullwidth key passes, risk L1xI4=4" + W + "\n").replace("verdict: change", "verdict: accept"))
            resp = {"r1parked": "r1-1: agree\n", "r1disputed": "r1-1: counter major L3xI4=12" + W + " evidence: real producer writes fullwidth keys\n"}.get(want)
            if resp:
                open(os.path.join(cd, "X-ONE-ravi-resp1.md"), "w").write(resp)
            want = want == "r1parked"
        got = not check(rp, tp, CAT)
        ok += got == want
        print(("PASS " if got == want else "FAIL ") + label)
        if fname != "X-ONE-noema-r1.md":
            os.remove(rp)
        open(os.path.join(cd, "X-ONE-noema-r1.md"), "w").write(r1)
        if os.path.exists(os.path.join(cd, "X-ONE-ravi-resp1.md")):
            os.remove(os.path.join(cd, "X-ONE-ravi-resp1.md"))
    cases = cases + fcases
    # Noema's generic fake against the real REV-ROW and SYS-LENS type files (must refuse both)
    real = assignment()
    for tid in ("REV-ROW", "SYS-LENS"):
        g = real.get(tid)
        tf = os.path.join(HERE, g, f"{tid}.md") if g else ""
        if not tf or not os.path.exists(tf):
            print(f"FAIL noema fake vs {tid}: type file not found"); continue
        steps, nd, _, t, ver, _ = parse_type(tf)
        rp = os.path.join(d, f"fake-{tid}.md"); open(rp, "w").write(noema_fake(t, ver, len(steps), nd))
        e = check(rp, tf)
        rules = sorted({x[0] for x in e})
        good = bool(e) and {"b-step-dup", "c-deps-catalog", "d-accept-exit"} <= set(rules)
        ok += good
        print(("PASS " if good else "FAIL ") + f"noema generic fake vs real {tid} v{ver} refused by {rules}")
    total = len(cases) + 2
    print(f"selftest {ok}/{total}")
    return 0 if ok == total else 3


# ---------------------------------------------------------------- claim gate (opt-in)
def claim_errors(review, typ):
    """--require-claim: the reviewer must hold (or have released) job_types/_claims/locks/
    <TYPE>.review.v<N>.lock, locally or in FETCH_HEAD (claim.py). Off by default."""
    m = re.match(r"^(.+)-(ravi|noema)-r\d+\.md$", os.path.basename(review))
    if not m:
        return [("claim", "review filename does not name a reviewer (<TYPE>-<ravi|noema>-r<N>.md)")]
    tid, who = m.group(1), m.group(2)
    ver = re.search(r"^version:\s*(\d+)", open(typ, encoding="utf-8").read(), re.M)
    ver = int(ver.group(1)) if ver else None
    sys.path.insert(0, HERE)
    import claim  # noqa
    if not claim.holds(tid, "review", who, ver=ver, use_git=True, fetch=False):
        return [("claim", f"no claim lock {tid}.review.v{ver} by {who} (local or FETCH_HEAD); "
                          f"take it first: claim.py take {tid} review {who} <stream>")]
    return []


# ---------------------------------------------------------------- impact
def impact(rdir=None):
    rdir = rdir or os.path.join(HERE, "_reviews")
    asg = assignment(); cat = set(asg)
    v1 = None
    try:
        sys.path.insert(0, HERE)
        import review_check as v1  # noqa
    except Exception:
        v1 = None
    # newest review per (type, reviewer)
    newest = {}
    for f in os.listdir(rdir):
        m = re.match(r"^([A-Z0-9]+(?:-[A-Z0-9]+)+)-(ravi|noema)-r(\d+)\.md$", f)
        if not m:
            continue
        k = (m.group(1), m.group(2))
        if k not in newest or int(m.group(3)) > newest[k][0]:
            newest[k] = (int(m.group(3)), f)
    res = []
    for (tid, who), (n, f) in sorted(newest.items()):
        g = asg.get(tid)
        tf = os.path.join(HERE, g, f"{tid}.md") if g else None
        if not tf or not os.path.exists(tf):
            res.append((tid, who, f, "no-type", [])); continue
        rp = os.path.join(rdir, f)
        e1 = v1.check(rp, tf) if v1 else None
        e2 = check(rp, tf, cat)
        res.append((tid, who, f, "v1pass" if e1 == [] else ("v1fail" if e1 else "v1?"), e2))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        sys.exit(selftest())
    if a[:1] == ["--impact"]:
        res = impact(a[1] if len(a) > 1 else None)
        for tid, who, f, s1, e2 in res:
            print(f"{tid}\t{who}\t{f}\t{s1}\t{'PASS' if not e2 else 'FAIL'}\t" + " | ".join(f"{r}:{m}" for r, m in e2))
        sys.exit(0)
    req = "--require-claim" in a
    a = [x for x in a if x != "--require-claim"]
    if len(a) != 2:
        print(__doc__); sys.exit(2)
    if re.search(r"-resp\d+\.md$", a[0]):
        sys.path.insert(0, HERE)
        import dispute_state as ds
        e = [("g-resp", x) for x in ds.resp_errors(a[0])]
    else:
        e = check(a[0], a[1])
    if req:
        e += claim_errors(a[0], a[1])
    print("OK review deep enough" if not e else "REFUSED\n" + "\n".join(f"[{r}] {m}" for r, m in e))
    sys.exit(0 if not e else 3)
