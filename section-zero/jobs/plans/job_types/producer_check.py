#!/usr/bin/env python3
"""Every type-id token named in a ready_when must be a real catalog type.

A ready_when that names a token no type produces (PDF100, found in
UNIT-FILL-PDF review r1, MANIFESTO-1000) can never become ready.
Canonical type paths come from ASSIGNMENT.md groups only (L-903/L-904).
Exit 2 on broken input (no types found), 1 on orphan tokens, 0 clean.
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).parent
TOKEN = re.compile(r"\b[A-Z][A-Z0-9]+(?:-[A-Z0-9]+)+\b|\b[A-Z]{3,}\d+\b")
# tokens that are not type ids: file names, standards, lifecycle words
ALLOW = {"TRANSCRIPT_LOCKED", "UNIT_JSON", "DONE", "HELD", "FROZEN"}
# A token directly followed by "refusal"/"refused"/"refuses" names a check
# outcome in prose ("NOT-A-TYPE refusal is reviewer-sampled", OPS-PLAN-DAY v5),
# not a type the instance waits for (FIX-1519d, 2026-12-15).
PROSE = re.compile(r"\b[A-Z][A-Z0-9-]+ refus(?:al|ed|es)\b")


def catalog():
    types = {}
    for line in (HERE / "ASSIGNMENT.md").read_text().splitlines():
        m = re.match(r"\| \d+ \| ([A-Z0-9-]+) \| (\w+) \|", line)
        if m:
            types[m.group(1)] = HERE / m.group(2) / f"{m.group(1)}.md"
    return types


def orphans(types):
    bad = []
    for tid, path in sorted(types.items()):
        if not path.exists():
            continue
        m = re.search(r'^ready_when:\s*"(.*)"', path.read_text(), re.M)
        if not m:
            bad.append((tid, "<no ready_when>"))
            continue
        for tok in sorted(set(TOKEN.findall(PROSE.sub(" ", m.group(1))))):
            if tok not in types and tok not in ALLOW and not tok.endswith(".MD"):
                bad.append((tid, tok))
    return bad


def selftest():
    types = {"REAL-TYPE": HERE / "x.md"}
    fake = HERE / "_producer_selftest.md"
    fake.write_text('ready_when: "PDF100 DONE and REAL-TYPE DONE"\n')
    try:
        got = orphans({"FAKE": fake, **types})
    finally:
        fake.unlink()
    assert got == [("FAKE", "PDF100")], got
    fake.write_text('ready_when: "REAL-TYPE DONE; NOT-A-TYPE refusal is sampled; PDF200 DONE"\n')
    try:
        got = orphans({"FAKE": fake, **types})
    finally:
        fake.unlink()
    assert got == [("FAKE", "PDF200")], got
    print("producer_check selftest PASS (planted PDF100 + PDF200 caught, REAL-TYPE clean, prose 'X refusal' ignored)")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    types = catalog()
    if len(types) < 90:
        print(f"producer_check: broken input, only {len(types)} types in ASSIGNMENT")
        sys.exit(2)
    bad = orphans(types)
    for tid, tok in bad:
        print(f"ORPHAN {tid} ready_when names {tok}: no such type")
    print(f"producer_check: {len(types)} types, {len(bad)} orphan ready tokens")
    sys.exit(1 if bad else 0)
