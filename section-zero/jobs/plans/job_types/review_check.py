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

def parse_type(path):
    t = open(path, encoding="utf-8").read()
    fm = t.split("\n---\n", 1)[0]
    m = re.search(r"^## 3\. Steps.*?\n(.*?)(?=^## )", t, re.S | re.M)
    steps = re.findall(r"^(\d+)\. ", m.group(1), re.M) if m else []
    d = re.search(r"^deliverables:\s*(\[.*\])\s*$", fm, re.M)
    try:
        n_deliv = len(json.loads(d.group(1))) if d else 0
    except Exception:
        n_deliv = d.group(1).count("check") if d else 0
    g = re.search(r"^standards_groups:\s*\[(.*?)\]", fm, re.M)
    groups = [x.strip(' "\'') for x in g.group(1).split(",") if x.strip()] if g else []
    return [int(s) for s in steps], n_deliv, groups

def check(review, typ):
    steps, n_deliv, groups = parse_type(typ)
    r = open(review, encoding="utf-8").read()
    errs = []
    for n in steps:
        m = re.search(rf"^step {n}:\s*(.+)$", r, re.M)
        if not m or len(m.group(1).split()) < 6:
            errs.append(f"step {n}: missing or too thin (<6 words)")
    for i in range(1, n_deliv + 1):
        m = re.search(rf"^deliverable {i}:.*planted-fail:\s*\S+", r, re.M)
        if not m: errs.append(f"deliverable {i}: missing or no planted-fail")
    m = re.search(r"^standards:\s*(.+)$", r, re.M)
    cited = re.findall(r"\b([TAVS])\d+\b", m.group(1)) if m else []
    for g in groups:
        p = GROUP_PREFIX.get(g)
        if p and p not in cited: errs.append(f"standards: no {g} id cited")
    m = re.search(r"^deps:\s*(.+)$", r, re.M)
    if not m or not re.search(r"\b[A-Z]{2,}(?:-[A-Z0-9]+)+\b", m.group(1)):
        errs.append("deps: no producing type id named")
    v = re.search(r"^verdict:\s*(accept|change|reject)\s*$", r, re.M)
    if not v: errs.append("verdict: missing")
    elif v.group(1) != "accept" and not re.search(r"^change:\s*\S+", r, re.M):
        errs.append("verdict change/reject without a change: line")
    return errs

TYPE = """type_id: X-ONE
standards_groups: ["audio", "structure"]
deliverables: [{"kind": "file", "check": "test -f a"}, {"kind": "hq_note", "check": "test -f b"}]
---
# X-ONE
## 3. Steps (stamp)
1. Claim (1 min): fresh head.
2. Do the thing (3 min).
## 4. Done-check
"""
GOOD = """step 1: claim commit precedes work so first-commit-wins holds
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
             ("change without change line refused", GOOD.replace("change: deliverable 1 use test -s\n", ""), False)]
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
