#!/usr/bin/env python3
"""compartments_check — every unit 01..14 has its join files.

Noema n-3043 found: both gate flags (A1 unit-01 transcript, AC1 unit-04
compartment) are the same object — a unit whose join file is missing while
neighbours have it. This checker asserts completeness so the next one is
caught by code, not by review.

Per unit NN in 1..14:
  compartment  plans/context/compartments/unit-NN.json exists, parses,
               unit.id == "unit-NN", beats non-empty
  transcript   plans/context/units/unit-NN/TRANSCRIPT_LOCKED.md, or a
               TRANSCRIPT*.md whose head says LOCKED (unit-02's
               TRANSCRIPT_v1.md is headed LOCKED; canonical-name absence
               is reported as info, not a finding)

Checks (one JSON finding per line on stdout):
  C1 compartment-missing   no compartment file (AC1 shape)
  C2 compartment-bad       unparseable / wrong unit.id / no beats
  C3 transcript-missing    no locked transcript (A1 shape)

Usage:
  python3 plans/core/checks/compartments_check.py [--plans DIR] [--units 1-14]
  python3 plans/core/checks/compartments_check.py --selftest   # planted failures

Exit: 0 no findings · 1 findings · 2 usage error.
Summary JSON on stderr.
"""
import argparse
import glob
import json
import os
import sys
import tempfile

PLANS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def locked_transcript(plans, n):
    """Return (path, canonical) for the unit's locked transcript, or (None, False)."""
    d = os.path.join(plans, "context", "units", "unit-%02d" % n)
    canonical = os.path.join(d, "TRANSCRIPT_LOCKED.md")
    if os.path.exists(canonical):
        return canonical, True
    for path in sorted(glob.glob(os.path.join(d, "TRANSCRIPT*.md"))):
        try:
            with open(path, errors="replace") as fh:
                head = "".join(fh.readline() for _ in range(5))
        except OSError:
            continue
        if "LOCKED" in head:
            return path, False
    return None, False


def check(plans, lo, hi):
    findings, info = [], []
    for n in range(lo, hi + 1):
        uid = "unit-%02d" % n
        path = os.path.join(plans, "context", "compartments", uid + ".json")
        if not os.path.exists(path):
            findings.append({"unit": uid, "check": "C1 compartment-missing",
                             "value": "missing " + os.path.relpath(path, plans),
                             "expected": "compartment file present"})
        else:
            try:
                with open(path) as fh:
                    unit = json.load(fh)["unit"]
                if unit.get("id") != uid or not unit.get("beats"):
                    raise ValueError("unit.id=%r beats=%s"
                                     % (unit.get("id"), len(unit.get("beats") or [])))
            except (ValueError, KeyError, json.JSONDecodeError) as exc:
                findings.append({"unit": uid, "check": "C2 compartment-bad",
                                 "value": str(exc),
                                 "expected": "parses, unit.id == %s, beats non-empty" % uid})
        tpath, canonical = locked_transcript(plans, n)
        if tpath is None:
            findings.append({"unit": uid, "check": "C3 transcript-missing",
                             "value": "no TRANSCRIPT_LOCKED.md and no LOCKED-headed "
                                      "TRANSCRIPT*.md in context/units/%s/" % uid,
                             "expected": "locked transcript present"})
        elif not canonical:
            info.append({"unit": uid, "info": "locked transcript under non-canonical name",
                         "value": os.path.relpath(tpath, plans)})
    return findings, info


def _plant(root, n, compartment=True, transcript="canonical", bad=False):
    if compartment:
        d = os.path.join(root, "context", "compartments")
        os.makedirs(d, exist_ok=True)
        doc = ({"unit": {"id": "unit-99", "beats": []}} if bad else
               {"schema": "compartments/3",
                "unit": {"id": "unit-%02d" % n, "visual": {}, "beats": [{"id": "B001"}]}})
        with open(os.path.join(d, "unit-%02d.json" % n), "w") as fh:
            json.dump(doc, fh)
    if transcript:
        d = os.path.join(root, "context", "units", "unit-%02d" % n)
        os.makedirs(d, exist_ok=True)
        name, head = (("TRANSCRIPT_LOCKED.md", "# locked\n") if transcript == "canonical"
                      else ("TRANSCRIPT_v1.md", "# transcript v1 — LOCKED by Hadi\n"))
        with open(os.path.join(d, name), "w") as fh:
            fh.write(head)


def selftest():
    cases = []

    def run(name, setup, expect):
        with tempfile.TemporaryDirectory() as root:
            setup(root)
            findings, _ = check(root, 1, 1)
            got = sorted(f["check"].split()[0] for f in findings)
            cases.append((name, got == sorted(expect), got, sorted(expect)))

    run("complete unit passes", lambda r: _plant(r, 1), [])
    run("planted C1 compartment missing (AC1 shape)",
        lambda r: _plant(r, 1, compartment=False), ["C1"])
    run("planted C2 compartment bad",
        lambda r: _plant(r, 1, bad=True), ["C2"])
    run("planted C3 transcript missing (A1 shape)",
        lambda r: _plant(r, 1, transcript=None), ["C3"])
    run("LOCKED-headed TRANSCRIPT_v1 passes (unit-02 shape)",
        lambda r: _plant(r, 1, transcript="v1"), [])
    run("planted C1+C3 both missing",
        lambda r: _plant(r, 1, compartment=False, transcript=None), ["C1", "C3"])

    failed = 0
    for name, ok, got, want in cases:
        print("%s %s (got %s, want %s)" % ("PASS" if ok else "FAIL", name, got, want))
        failed += 0 if ok else 1
    print("selftest: %d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plans", default=PLANS)
    ap.add_argument("--units", default="1-14", help="range LO-HI inclusive")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    try:
        lo, hi = (int(x) for x in args.units.split("-"))
    except ValueError:
        print("compartments_check: bad --units %r" % args.units, file=sys.stderr)
        return 2
    findings, info = check(args.plans, lo, hi)
    for f in findings:
        print(json.dumps(f))
    print(json.dumps({"summary": {"units_checked": hi - lo + 1,
                                   "findings": len(findings), "info": info}}),
          file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
