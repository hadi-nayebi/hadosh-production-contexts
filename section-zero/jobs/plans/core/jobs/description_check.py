#!/usr/bin/env python3
"""description_check.py — scorer-vs-description gate (C479, 2026-12-19).

Root cause: Hadi 2026-12-19 18:27 rejected the Unit 10 PDF ("completely
different than what I've described", under 10) after our scorers gave it
91/81 judging against our own structure. Nobody had checked the PDF against
Hadi's description, because no per-unit description file existed.

Contract: every unit with a HADI_DESCRIPTION.md (plans/context/units/
unit-NN/HADI_DESCRIPTION.md, elements `- [DNN-NN] ...`) may only be scored by
a verdict file that checks EVERY element, one line each, under a heading
containing "HADI_DESCRIPTION checks":

    ## HADI_DESCRIPTION checks
    - D10-01: PASS — <what is seen, page/panel>
    - D10-02: FAIL — <what is wrong>
    - D10-03: NOT SHOWN — <what is missing>

Rules (deterministic, exit 1 = refused):
  * description file must exist and define >=1 element id, ids unique;
  * verdict must contain the checks heading and exactly one line per
    element id (missing, duplicate, or unknown id refuses);
  * each line is PASS, FAIL, or NOT SHOWN with >=10 chars of evidence;
  * if any element is FAIL or NOT SHOWN, a stated score (`score: N` or
    `Score: N/100`) must be < 80 — a PDF that misses Hadi's description
    cannot be stamped-ready;
  * a verdict with no checks section at all refuses (the planted case).

Usage:
  description_check.py --unit 10 --verdict score-v3.md [--description PATH]
  description_check.py selftest
Exit 0 pass, 1 refused, 2 usage/unreadable.

Hook (named, not yet wired — needs the PDF coordinator, because scorer
verdict commands are pinned at mint): run this in pdf_fresh_check.py
`report` and in stamp_check.py `packet`/`ready-pdf` before accepting any
score for a unit that has a HADI_DESCRIPTION.md, passing that unit number.
Until wired, the coordinator runs it by hand on every scorer verdict.
"""
import re, sys, tempfile
from pathlib import Path

ELEM = re.compile(r"^- \[(D\d{2}-\d{2})\]", re.M)
CHECK = re.compile(r"^- (D\d{2}-\d{2}): (PASS|FAIL|NOT SHOWN) [—-] (.+)$", re.M)
SCORE = re.compile(r"^(?:score|Score):\s*(\d{1,3})(?:/100)?\s*$", re.M)

def elements(desc_text):
    ids = ELEM.findall(desc_text)
    if not ids: raise ValueError("description defines no [DNN-NN] elements")
    if len(set(ids)) != len(ids): raise ValueError("duplicate element ids in description")
    return ids

def check(desc_text, verdict_text):
    """Return list of findings; empty = pass."""
    try: ids = elements(desc_text)
    except ValueError as e: return [str(e)]
    if "HADI_DESCRIPTION checks" not in verdict_text:
        return ["verdict has no 'HADI_DESCRIPTION checks' section — scorer did not check against Hadi's description"]
    found = CHECK.findall(verdict_text)
    seen = [i for i, _, _ in found]
    out = []
    for i in ids:
        if seen.count(i) == 0: out.append(f"element {i} not checked")
        if seen.count(i) > 1: out.append(f"element {i} checked {seen.count(i)} times")
    for i in seen:
        if i not in ids: out.append(f"unknown element {i} checked (not in description)")
    bad = []
    for i, verdict, evidence in found:
        if len(evidence.strip()) < 10: out.append(f"element {i}: evidence under 10 chars")
        if verdict != "PASS": bad.append(i)
    m = SCORE.search(verdict_text)
    if bad and m and int(m.group(1)) >= 80:
        out.append(f"score {m.group(1)} >= 80 but elements not PASS: {', '.join(bad)}")
    return out

def selftest():
    desc = "# U\n- [D99-01] alpha thing\n- [D99-02] beta thing\n"
    good = "score: 85\n## HADI_DESCRIPTION checks\n- D99-01: PASS — seen on page 2 clearly\n- D99-02: PASS — seen on page 5 clearly\n"
    cases = [
        ("verdict without description checks refused", "score: 91\nLooks great, structure coherent.\n", True),
        ("verdict with all elements PASS passes", good, False),
        ("missing element refused", good.replace("- D99-02: PASS — seen on page 5 clearly\n", ""), True),
        ("unknown element refused", good + "- D99-99: PASS — invented element here\n", True),
        ("FAIL with score>=80 refused", good.replace("D99-02: PASS", "D99-02: FAIL"), True),
        ("NOT SHOWN with score>=80 refused", good.replace("D99-02: PASS", "D99-02: NOT SHOWN"), True),
        ("FAIL with honest low score passes gate", good.replace("score: 85", "score: 40").replace("D99-02: PASS", "D99-02: FAIL"), False),
        ("thin evidence refused", good.replace("seen on page 2 clearly", "ok"), True),
    ]
    n = 0
    for name, verdict, refused in cases:
        got = bool(check(desc, verdict))
        assert got == refused, f"{name}: refused={got}, findings={check(desc, verdict)}"
        n += 1; print(f"  ok {name}")
    # real descriptions on disk must parse
    here = Path(__file__).resolve()
    for unit in ("09", "10"):
        p = here.parents[2] / "context" / "units" / f"unit-{unit}" / "HADI_DESCRIPTION.md"
        if p.exists():
            ids = elements(p.read_text()); n += 1
            print(f"  ok unit-{unit} HADI_DESCRIPTION.md parses: {len(ids)} elements")
    print(f"description_check selftest PASS {n}/{n}")

def main(argv):
    if argv == ["selftest"]:
        selftest(); return 0
    unit = verdict = desc = None
    it = iter(argv)
    for a in it:
        if a == "--unit": unit = next(it, None)
        elif a == "--verdict": verdict = next(it, None)
        elif a == "--description": desc = next(it, None)
        else: print(__doc__); return 2
    if not verdict or not (unit or desc):
        print(__doc__); return 2
    if not desc:
        here = Path(__file__).resolve()
        desc = here.parents[2] / "context" / "units" / f"unit-{int(unit):02d}" / "HADI_DESCRIPTION.md"
    try:
        desc_text = Path(desc).read_text(); verdict_text = Path(verdict).read_text()
    except OSError as e:
        print(f"REFUSED unreadable: {e}"); return 2
    findings = check(desc_text, verdict_text)
    if findings:
        for f in findings: print(f"REFUSED {f}")
        return 1
    print(f"PASS {verdict} checks every HADI_DESCRIPTION element in {desc}")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
