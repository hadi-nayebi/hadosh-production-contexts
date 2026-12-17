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


# WAKEUP rename (Hadi 2026-12-16 22:19-22:22, D61): legacy id -> current id. A
# legacy token naming a renamed type is not an orphan, and the renamed type keeps
# the cross-review history filed under its legacy id (same type, same catalog row).
RENAMED = {"OPS-LANE-TLDR": "OPS-LANE-WAKEUP"}


def catalog():
    types = {}
    for line in (HERE / "ASSIGNMENT.md").read_text().splitlines():
        m = re.match(r"\| \d+ \| ([A-Z0-9-]+) \| (\w+) \|", line)
        if m:
            types[m.group(1)] = HERE / m.group(2) / f"{m.group(1)}.md"
    return types


def catalog_phrase(written, assigned, reviewed):
    """Denominator rule (Ravi 2026-12-16): counted = ASSIGNMENT row AND
    canonical cross-review; other written files are unlisted drafts."""
    counted = set(written) & set(assigned) & set(reviewed)
    drafts = sorted(set(written) - counted)
    phrase = f"{len(counted)} counted"
    if drafts:
        phrase += f" + {len(drafts)} unlisted draft{'s' if len(drafts) != 1 else ''} ({', '.join(drafts)})"
    return phrase, counted, drafts


def written_types():
    out = set()
    for p in HERE.glob("*/*.md"):
        if p.parent.name.startswith("_"):
            continue
        m = re.search(r"^type_id:\s*(\S+)", p.read_text(errors="replace"), re.M)
        if m and re.fullmatch(r"[A-Z][A-Z0-9-]*", m.group(1)):
            out.add(m.group(1))
    return out


def reviewed_types():
    out = {m.group(1) for p in (HERE / "_reviews").glob("*.md")
           if (m := re.match(r"(.+)-(?:ravi|noema)-r\d+\.md$", p.name))}
    return out | {RENAMED[r] for r in out if r in RENAMED}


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
            if tok not in types and tok not in ALLOW and not tok.endswith(".MD") and RENAMED.get(tok) not in types:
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
    # denominator plants: unlisted draft + listed-unreviewed never counted
    ph, ct, dr = catalog_phrase({"A", "B", "TLDR-NOEMA"}, {"A", "B"}, {"A"})
    assert ph == "1 counted + 2 unlisted drafts (B, TLDR-NOEMA)" and ct == {"A"}, ph
    # WAKEUP rename plant: legacy id names a renamed type in the catalog -> not orphan; legacy of an absent type -> orphan
    fake.write_text('ready_when: "an OPS-LANE-TLDR report was delivered"\n')
    try:
        assert orphans({"FAKE": fake, "OPS-LANE-WAKEUP": HERE / "y.md"}) == [], "renamed legacy flagged"
        assert orphans({"FAKE": fake, **types}) == [("FAKE", "OPS-LANE-TLDR")], "legacy of absent type passed"
    finally:
        fake.unlink()
    print("producer_check selftest PASS (planted PDF100 + PDF200 caught, REAL-TYPE clean, prose 'X refusal' ignored, denominator draft plant, WAKEUP legacy-id plant)")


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
    phrase, _, _ = catalog_phrase(written_types(), set(types), reviewed_types())
    print(f"producer_check: {phrase}, {len(bad)} orphan ready tokens")
    sys.exit(1 if bad else 0)
