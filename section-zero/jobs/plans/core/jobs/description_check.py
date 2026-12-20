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

Wired (C479 closure, 2026-12-19): pdf_fresh_check.py `report`/`status`
and stamp_check.py `packet`/`ready-pdf` call check() automatically —
the unit is derived from the PDF/report/packet/stamps paths
(unit-NN / U<NN> component) and the description is found beside those
paths or at plans/context/units/unit-NN/HADI_DESCRIPTION.md, so minted
commands need no new flag; --description/--unit override when paths
carry no unit. A verdict for such a unit without per-element checks
is refused by those gates, not run by hand.
"""
import os, re, sys, tempfile
from pathlib import Path

ELEM = re.compile(r"^- \[(D\d{2}-\d{2})\]", re.M)
CHECK = re.compile(r"^- (D\d{2}-\d{2}): (PASS|FAIL|NOT SHOWN) [—-] (.+)$", re.M)
SCORE = re.compile(r"^(?:score|Score):\s*(\d{1,3})(?:/100)?\s*$", re.M)

def elements(desc_text):
    ids = ELEM.findall(desc_text)
    if not ids: raise ValueError("description defines no [DNN-NN] elements")
    if len(set(ids)) != len(ids): raise ValueError("duplicate element ids in description")
    return ids

UNIT_RX = re.compile(r"(?:unit[-_]?|(?<![A-Za-z])U)0*(\d{1,2})(?!\d)", re.I)

def unit_from_paths(paths):
    """Unit number named by the first path that names one (filename
    component wins over its directories), else None. Real scorer paths
    carry it: context/units/unit-10/..., PDF-FRESH-CHECK-U10-...,
    unit-10.pdf. A path naming no unit yields None (gate then needs an
    explicit --description/--unit from the caller)."""
    for p in paths:
        if not p: continue
        for comp in reversed(Path(str(p)).parts):
            m = UNIT_RX.search(comp)
            if m and 1 <= int(m.group(1)) <= 99:
                return int(m.group(1))
    return None

def find_description(paths, explicit=None, unit=None):
    """HADI_DESCRIPTION.md governing these paths, or None when the unit
    has none (gate does not apply). Explicit path wins; then a
    HADI_DESCRIPTION.md beside any named path or its ancestors; then
    plans/context/units/unit-NN/ relative to this file for the unit
    derived from the paths."""
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    for p in paths:
        if not p: continue
        d = Path(str(p)).resolve()
        d = d if d.is_dir() else d.parent
        for anc in (d, *d.parents):
            cand = anc / "HADI_DESCRIPTION.md"
            if cand.is_file(): return str(cand)
            if anc.name in ("plans", "workspace") or anc.parent == anc: break
    # Minted commands may name files relative to the unit dir; cwd is
    # the fallback unit source when no named path carries one.
    u = unit if unit is not None else unit_from_paths([*paths, os.getcwd()])
    if u is not None:
        cand = (Path(__file__).resolve().parents[2] / "context" / "units"
                / f"unit-{int(u):02d}" / "HADI_DESCRIPTION.md")
        if cand.is_file(): return str(cand)
    return None

def check(desc_text, verdict_text, score=None):
    """Return list of findings; empty = pass. `score` (the gate's own
    bound score) overrides any score line inside the verdict text."""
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
    eff = score if score is not None else (int(m.group(1)) if m else None)
    if bad and eff is not None and eff >= 80:
        out.append(f"score {eff} >= 80 but elements not PASS: {', '.join(bad)}")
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
    # wiring helpers: unit derivation, description discovery, bound score
    assert unit_from_paths(["plans/context/units/unit-10/x.pdf"]) == 10; n += 1
    assert unit_from_paths(["job_instances/PDF-FRESH-CHECK-U9-ravi-R1/fresh.md"]) == 9; n += 1
    assert unit_from_paths(["scratch/banana.pdf"]) is None; n += 1
    assert unit_from_paths([None, "u/unit-07-storyboard-v2.pdf"]) == 7; n += 1
    print("  ok unit_from_paths derives unit from scorer paths, None when unnamed")
    # bound score from the calling gate overrides a missing/low score line
    fail_low = good.replace("score: 85", "score: 40").replace("D99-02: PASS", "D99-02: FAIL")
    assert check(desc, fail_low, score=91), "bound score 91 + FAIL must refuse"; n += 1
    assert not check(desc, fail_low, score=40); n += 1
    print("  ok bound score param: FAIL at gate score >=80 refused")
    # real descriptions on disk must parse
    here = Path(__file__).resolve()
    for unit in ("09", "10"):
        p = here.parents[2] / "context" / "units" / f"unit-{unit}" / "HADI_DESCRIPTION.md"
        if p.exists():
            ids = elements(p.read_text()); n += 1
            print(f"  ok unit-{unit} HADI_DESCRIPTION.md parses: {len(ids)} elements")
    found = find_description(["job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf"])
    assert found and found.endswith("unit-10/HADI_DESCRIPTION.md"), found; n += 1
    print(f"  ok find_description auto-discovers unit-10 description from PDF path")
    assert find_description(["scratch/banana.pdf"]) is None; n += 1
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
