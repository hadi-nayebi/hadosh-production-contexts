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
        for tok in sorted(set(TOKEN.findall(m.group(1)))):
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
    print("producer_check selftest PASS (planted PDF100 caught, REAL-TYPE clean)")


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
