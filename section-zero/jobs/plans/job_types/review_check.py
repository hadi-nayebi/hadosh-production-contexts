#!/usr/bin/env python3
"""Review-depth gate (video-agnostic). A type review counts only if it read the whole type.

  review_check.py <review.md> <type.md>   exit 0 = deep enough, 3 = refused
  review_check.py --selftest

A review file must contain, for the type it reviews:
  - `step N:` one line per numbered step in the type's "## 3. Steps" section (what the step does
    wrong or why it is right; "ok" alone is refused: at least 6 words after the colon)
  - `deliverable N:` one line per deliverable, each with `planted-fail:` naming an input the check
    must refuse (proves the reviewer thought about what the check misses)
  - `standards:` citing at least one standard id (e.g. A5, V8, S1, T1) for every group in the
    type's standards_groups
  - `deps:` naming the producing type id of each ready_when input (at least one TYPE-ID)
  - `verdict: accept|change|reject` and, for change/reject, at least one `change:` line
Why (Hadi 2026-12-15 07:27): reviews answered from front matter in seconds are cheap, not useful.
"""
import json, re, sys, tempfile, os

GROUP_PREFIX = {"transcript": "T", "audio": "A", "visual": "V", "structure": "S"}

STOP = set("the and for with from this that then than into each step min stamp claim work file type when only".split())
def words(txt):
    return {w for w in re.findall(r"[a-z][a-z0-9_-]{3,}", txt.lower()) if w not in STOP}
def catalog_ids():
    a = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ASSIGNMENT.md")
    try:
        return set(re.findall(r"^\|\s*\d+\s*\|\s*([A-Z0-9]+(?:-[A-Z0-9]+)+)\s*\|", open(a, encoding="utf-8").read(), re.M))
    except OSError:
        return set()
def parse_type(path):
    t = open(path, encoding="utf-8").read()
    fm = t.split("\n---\n", 1)[0]
    m = re.search(r"^## 3\. Steps.*?\n(.*?)(?=^## )", t, re.S | re.M)
    step_txt = {}
    if m:
        for sm in re.finditer(r"^(\d+)\. (.*)$", m.group(1), re.M):
            step_txt[int(sm.group(1))] = sm.group(2)
    steps = [str(n) for n in sorted(step_txt)]
    tid = re.search(r"^type_id:\s*(\S+)", fm, re.M)
    ver = re.search(r"^version:\s*(\d+)", fm, re.M)
    d = re.search(r"^deliverables:\s*(\[.*\])\s*$", fm, re.M)
    try:
        n_deliv = len(json.loads(d.group(1))) if d else 0
    except Exception:
        n_deliv = d.group(1).count("check") if d else 0
    g = re.search(r"^standards_groups:\s*\[(.*?)\]", fm, re.M)
    groups = [x.strip(' "\'') for x in g.group(1).split(",") if x.strip()] if g else []
    return [int(s) for s in steps], n_deliv, groups, (tid.group(1) if tid else ""), (ver.group(1) if ver else ""), step_txt

def check(review, typ):
    steps, n_deliv, groups, tid, ver, step_txt = parse_type(typ)
    r = open(review, encoding="utf-8").read()
    errs = []
    head = "\n".join(r.splitlines()[:5])
    if tid and tid not in head:
        errs.append(f"header: does not name type_id {tid}")
    if ver and not re.search(rf"\bv{ver}\b|version[: ]+{ver}\b", head):
        errs.append(f"header: does not name version v{ver}")
    seen = {}
    for n in steps:
        m = re.search(rf"^step {n}:\s*(.+)$", r, re.M)
        if not m or len(m.group(1).split()) < 6:
            errs.append(f"step {n}: missing or too thin (<6 words)")
            continue
        norm = " ".join(m.group(1).lower().split())
        if norm in seen:
            errs.append(f"step {n}: duplicate of step {seen[norm]} line")
        seen[norm] = n
        if step_txt.get(n) and not (words(m.group(1)) & words(step_txt[n])):
            errs.append(f"step {n}: shares no content word with the step it reviews")
    for i in range(1, n_deliv + 1):
        m = re.search(rf"^deliverable {i}:.*planted-fail:\s*\S+", r, re.M)
        if not m: errs.append(f"deliverable {i}: missing or no planted-fail")
    m = re.search(r"^standards:\s*(.+)$", r, re.M)
    cited = re.findall(r"\b([TAVS])\d+\b", m.group(1)) if m else []
    for g in groups:
        p = GROUP_PREFIX.get(g)
        if p and p not in cited: errs.append(f"standards: no {g} id cited")
    m = re.search(r"^deps:\s*(.+)$", r, re.M)
    dep_ids = re.findall(r"\b[A-Z]{2,}(?:-[A-Z0-9]+)+\b", m.group(1)) if m else []
    if not dep_ids:
        errs.append("deps: no producing type id named")
    else:
        cat = catalog_ids()
        if cat:
            for d in dep_ids:
                if d not in cat:
                    errs.append(f"deps: {d} is not a catalog type")
    v = re.search(r"^verdict:\s*(accept|change|reject)\s*$", r, re.M)
    if not v: errs.append("verdict: missing")
    elif v.group(1) != "accept" and not re.search(r"^change:\s*\S+", r, re.M):
        errs.append("verdict change/reject without a change: line")
    elif v.group(1) == "accept" and not re.search(r"planted[^\n]*exit\s*\d|exit\s*\d[^\n]*planted", r, re.I):
        errs.append("verdict accept without a planted exit code recorded")
    return errs

TYPE = """type_id: X-ONE
version: 1
standards_groups: ["audio", "structure"]
deliverables: [{"kind": "file", "check": "test -f a"}, {"kind": "hq_note", "check": "test -f b"}]
---
# X-ONE
## 3. Steps (stamp)
1. Claim (1 min): fresh head.
2. Do the atomic thing matching the plan row (3 min).
## 4. Done-check
"""
GOOD = """# X-ONE deep review r1\ntype: X-ONE v1\nstep 1: claim at fresh head precedes work so first-commit-wins holds
step 2: the thing is one atomic change matching the plan row cited
deliverable 1: test -f only proves existence; planted-fail: empty file passes, should use test -s
deliverable 2: note path resolved at mint; planted-fail: note missing in submit commit
standards: A5 S1
deps: ASSET-PLAN produces the row
verdict: change
change: deliverable 1 use test -s
"""

def selftest():
    d = tempfile.mkdtemp(); tp = os.path.join(d, "t.md"); open(tp, "w").write(TYPE)
    cases = [("good full review accepted", GOOD, True),
             ("front-matter-only review refused", "verdict: accept\nstandards: A5 S1\ndeps: ASSET-PLAN\n", False),
             ("thin step refused", GOOD.replace("step 2: the thing is one atomic change matching the plan row cited", "step 2: ok"), False),
             ("no planted-fail refused", GOOD.replace("planted-fail: note missing in submit commit", "fine"), False),
             ("missing structure standard refused", GOOD.replace("A5 S1", "A5"), False),
             ("no deps type refused", GOOD.replace("ASSET-PLAN produces the row", "the plan"), False),
             ("change without change line refused", GOOD.replace("change: deliverable 1 use test -s\n", ""), False),
             ("wrong type header refused", GOOD.replace("X-ONE", "Y-TWO"), False),
             ("duplicate step lines refused", GOOD.replace("step 2: the thing is one atomic change matching the plan row cited", "step 2: claim at fresh head precedes work so first-commit-wins holds"), False),
             ("content-free step refused", GOOD.replace("step 2: the thing is one atomic change matching the plan row cited", "step 2: this step looks fine and thorough enough overall"), False),
             ("fake deps type refused", GOOD.replace("ASSET-PLAN produces the row", "FAKE-TYPE produces the row"), False),
             ("accept without planted exit refused", GOOD.replace("verdict: change\nchange: deliverable 1 use test -s\n", "verdict: accept\n"), False),
             ("accept with planted exit accepted", GOOD.replace("verdict: change\nchange: deliverable 1 use test -s\n", "verdict: accept\nplanted empty file exit 1 as required\n"), True)]
    ok = 0
    for label, txt, want in cases:
        rp = os.path.join(d, "r.md"); open(rp, "w").write(txt)
        got = not check(rp, tp)
        ok += got == want; print(("PASS " if got == want else "FAIL ") + label)
    print(f"selftest {ok}/{len(cases)}"); return 0 if ok == len(cases) else 3

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]: sys.exit(selftest())
    if len(a) != 2: print(__doc__); sys.exit(2)
    e = check(a[0], a[1])
    print("OK review deep enough" if not e else "REFUSED\n" + "\n".join(e)); sys.exit(0 if not e else 3)
