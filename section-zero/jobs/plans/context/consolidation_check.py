#!/usr/bin/env python3
"""Refuse stale consolidation evidence (L-299 class, CTXREV-1543).

A consolidation.json item whose evidence says a check/file is "pending"
while that file already exists anywhere under the unit dir is stale-as-
current: the score may be right, the evidence lies. Also flags a fresh_check item whose evidence never cites the newest
fresh_check file that exists (CTXREV-1643: consolidation v8 legitimately
cites v7-series checks; comparing check version to PDF version flagged
6 duplicate defects and hid the 1 real one).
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
def _check_key(name):
    m = re.match(r"fresh_check_v(\d+)([a-z]*)\.md", name)
    return (int(m.group(1)), m.group(2)) if m else (-1, "")
_checks = [n for n in existing if _check_key(n)[0] >= 0]
newest_check = max(_checks, key=_check_key) if _checks else None
defects = []
for item in data.get("items", []):
    ev = item.get("evidence", "")
    for name in re.findall(r"([\w.-]+\.(?:md|json|pdf|txt))\s+(?:pending|running)", ev):
        if name in existing:
            defects.append(f"{item['id']}: evidence says {name} pending/running but it exists under {unit}")
    for name in re.findall(r"(fresh_check[\w.-]*\.md)", ev):
        if name in existing and name not in canonical:
            defects.append(f"{item['id']}: {name} exists only in a subdir, no canonical copy at {unit}/{name} (buried check, CTXREV-1613)")
    cited = set(re.findall(r"(fresh_check[\w.-]*\.md)", ev))
    # Superseded-evidence applies only to the fresh_check item: other items
    # (comic, collage) cite older checks as historical provenance for work
    # done at that version; flagging them buried the real defect (v9 comic
    # citing fresh_check_v7k while fresh_check item cites v9, CTXREV-1713).
    if item.get("id") == "fresh_check" and cited and newest_check and newest_check not in cited:
        defects.append(f"{item['id']}: evidence cites {sorted(cited)} but newest check is {newest_check} (superseded evidence)")
defects = list(dict.fromkeys(defects))
for d in defects:
    print("STALE:", d)
print(f"consolidation_check: {len(defects)} defect(s), version v{ver}")
sys.exit(1 if defects else 0)
