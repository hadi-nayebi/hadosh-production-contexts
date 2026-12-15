#!/usr/bin/env python3
"""PLAN-ATOMIC-GATE-2342 (row 66884): a plan row is atomic only if it names
<=10 min of its OWN execution (children's time never counts, Hadi 18:56),
one target, and a done-check (Hadi 18:30 / 23:35 / 23:51).

Usage:
  plan_atomic_check.py ROW.md [ROW2.md ...]   # job files (front matter) or .json row lists
  plan_atomic_check.py --self-test            # planted bad rows refused, good row passes

Exit 0 = every row atomic; exit 1 = at least one REFUSE (reasons printed).
A row with no stated own-execution estimate is refused: <=10 min cannot be
verified from silence, and an unestimated row is how 27 h plans happen.
"""
import json
import re
import sys

MAX_OWN_MIN = 10.0
EST_KEYS = ("est_min", "estimate_min", "own_min", "own_execution_min",
            "minutes", "est", "estimate", "duration_min", "duration")
TARGET_KEYS = ("target_file", "target", "targets")
CHECK_KEYS = ("check", "done_check", "done-check", "done", "verify")


def _num(v):
    if isinstance(v, (int, float)):
        return float(v)
    m = re.search(r"(\d+(?:\.\d+)?)", str(v or ""))
    return float(m.group(1)) if m else None


def _first(row, keys):
    for k in keys:
        v = row.get(k)
        if v is not None and str(v).strip() not in ("", "-", "none", "None"):
            return v
    return None


def check_row(row, label):
    """Return list of refusal reasons; empty = atomic."""
    reasons = []
    est = _num(_first(row, EST_KEYS))
    if est is None:
        reasons.append("no own-execution estimate (est_min) stated")
    elif est > MAX_OWN_MIN:
        reasons.append(f"own execution {est:g} min > {MAX_OWN_MIN:g} min cap")
    if _first(row, TARGET_KEYS) is None:
        reasons.append("missing target (target_file)")
    if _first(row, CHECK_KEYS) is None:
        reasons.append("missing done-check (check)")
    return reasons


def parse_md(text):
    """One job file = one plan row: front matter + body estimate fallback."""
    row, body = {}, text
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if m:
        body = m.group(2)
        for line in m.group(1).splitlines():
            km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
            if km:
                row[km.group(1)] = km.group(2).strip().strip('"').strip("'")
    if _first(row, EST_KEYS) is None:
        # Body fallback, e.g. "One atomic job, <=10 min own execution."
        # Only an explicit own-execution phrase counts, never a bare ">10 min"
        # mention (a check describing this gate must not refuse itself).
        bm = re.search(r"(?:<=|≤|<)?\s*(\d+(?:\.\d+)?)\s*min(?:utes)?\s+own\s+execution", body)
        if bm:
            row["est_min"] = bm.group(1)
    return row


def load(path):
    text = open(path, errors="ignore").read()
    if path.endswith(".json"):
        data = json.loads(text)
        rows = data if isinstance(data, list) else [data]
        return [(f"{path}[{i}]", r) for i, r in enumerate(rows)]
    return [(path, parse_md(text))]


def run(paths):
    bad = 0
    for path in paths:
        for label, row in load(path):
            reasons = check_row(row, label)
            if reasons:
                bad += 1
                print(f"REFUSE {label}: " + "; ".join(reasons))
            else:
                print(f"PASS {label}: est {_num(_first(row, EST_KEYS)):g} min own, "
                      f"target={_first(row, TARGET_KEYS)}, check named")
    return 1 if bad else 0


PLANTED = [
    ("good: 8 min, target+check",
     {"est_min": 8, "target_file": "plans/context/x.py", "check": "planted bad refused"}, False),
    ("good: exactly 10 min (cap is <=)",
     {"est_min": 10, "target_file": "a.md", "check": "diff shown"}, False),
    ("bad: 25 min own execution",
     {"est_min": 25, "target_file": "a.md", "check": "diff shown"}, True),
    ("bad: 10.5 min own execution",
     {"est_min": "10.5 min", "target_file": "a.md", "check": "diff shown"}, True),
    ("bad: missing target",
     {"est_min": 5, "check": "diff shown"}, True),
    ("bad: missing check",
     {"est_min": 5, "target_file": "a.md"}, True),
    ("bad: no estimate stated",
     {"target_file": "a.md", "check": "diff shown"}, True),
    ("bad: empty target/check strings",
     {"est_min": 5, "target_file": "", "check": "-"}, True),
]


def self_test():
    failures = 0
    for label, row, want_refuse in PLANTED:
        reasons = check_row(row, label)
        refused = bool(reasons)
        ok = refused == want_refuse
        failures += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'} planted {label}: "
              f"{'REFUSE ' + '; '.join(reasons) if refused else 'PASS'}")
    # The gate's own row shape: body-stated estimate must parse and pass.
    own = parse_md('---\ntarget_file: "plans/context/plan_atomic_check.py"\n'
                   'check: "checker refuses a plan row >10 min own execution"\n---\n'
                   "One atomic job, <=10 min own execution.\n")
    reasons = check_row(own, "own-row-shape")
    ok = not reasons
    failures += 0 if ok else 1
    print(f"{'ok  ' if ok else 'FAIL'} planted own-row-shape (body estimate): "
          f"{'REFUSE ' + '; '.join(reasons) if reasons else 'PASS'}")
    print(f"self-test: {len(PLANTED) + 1 - failures}/{len(PLANTED) + 1} planted cases correct")
    return 1 if failures else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--self-test"]:
        sys.exit(self_test())
    if not args:
        print(__doc__)
        sys.exit(2)
    sys.exit(run(args))
