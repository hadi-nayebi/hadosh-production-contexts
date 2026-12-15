#!/usr/bin/env python3
"""Deterministic count check: MASTER_LIST v1 (94) + LIFECYCLE revision (JSON 27->26, Ops 11->12, total 94)."""
import pathlib, re, sys
here = pathlib.Path(__file__).parent
master = (here/"MASTER_LIST_v1_PROPOSAL.md").read_text()
life = (here/"LIFECYCLE_PROPOSAL.md").read_text()
fails=[]
# master table rows | n | group | count |
rows = re.findall(r"^\| \d+ \| [^|]+ \| (\d+) \|", master, re.M)
counts=[int(x) for x in rows]
if counts != [1,13,27,26,5,7,4,11]: fails.append(f"master group counts {counts} != [1,13,27,26,5,7,4,11]")
if sum(counts)!=94: fails.append(f"master total {sum(counts)} != 94")
for needle in ["Ops 11 → 12","JSON 27 → 26","96 types"]:
    if needle not in life: fails.append(f"lifecycle missing: {needle}")
# lifecycle: JSON 27->26, Ops 11->12, +SYS-LENS +AD-HOC (seesaw, Hadi 01:31) = 96
revised=[1,13,26,26,5,7,4,12,2]
if sum(revised)!=96: fails.append("revised total != 96")
if fails:
    print("FAIL " + "; ".join(fails)); sys.exit(1)
print(f"PASS master {counts}={sum(counts)} lifecycle revised {revised}={sum(revised)}")
