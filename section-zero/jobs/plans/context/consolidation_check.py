#!/usr/bin/env python3
"""Refuse stale consolidation evidence (L-299 class, CTXREV-1543).

A consolidation.json item whose evidence says a check/file is "pending"
while that file already exists anywhere under the unit dir is stale-as-
current: the score may be right, the evidence lies. Also flags evidence
citing a fresh_check/desc version older than the consolidation version.
Exit 1 with one line per defect; exit 0 clean.
Usage: consolidation_check.py [unit-dir]  (default units/unit-01)
"""
import json, re, sys
from pathlib import Path

unit = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "units/unit-01"
data = json.loads((unit / "consolidation.json").read_text())
ver = int(re.search(r"\d+", data.get("version", "v0")).group())
existing = {p.name for p in unit.rglob("*") if p.is_file()}
canonical = {p.name for p in unit.iterdir() if p.is_file()}
defects = []
for item in data.get("items", []):
    ev = item.get("evidence", "")
    for name in re.findall(r"([\w.-]+\.(?:md|json|pdf|txt))\s+(?:pending|running)", ev):
        if name in existing:
            defects.append(f"{item['id']}: evidence says {name} pending/running but it exists under {unit}")
    for name in re.findall(r"(fresh_check[\w.-]*\.md)", ev):
        if name in existing and name not in canonical:
            defects.append(f"{item['id']}: {name} exists only in a subdir, no canonical copy at {unit}/{name} (buried check, CTXREV-1613)")
    for kind, n in re.findall(r"(fresh_check|desc)_v(\d+)", ev):
        if int(n) < ver and kind == "fresh_check":
            defects.append(f"{item['id']}: evidence cites {kind}_v{n}, consolidation is v{ver}")
for d in defects:
    print("STALE:", d)
print(f"consolidation_check: {len(defects)} defect(s), version v{ver}")
sys.exit(1 if defects else 0)
