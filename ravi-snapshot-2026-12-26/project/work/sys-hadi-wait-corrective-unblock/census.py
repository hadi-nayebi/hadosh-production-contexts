#!/usr/bin/env python3
"""Live census for SYS-HADI-WAIT-CORRECTIVE-UNBLOCK.

Every open job whose depends_on names a held waiting-on-Hadi lock,
with its finding linkage (corrects_finding declaration, if any).
Run from PROJ: python3 work/sys-hadi-wait-corrective-unblock/census.py
"""
import collections, json, os

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
d = json.load(open(os.path.join(OPS, "jobs.json")))
jobs = d["jobs"]
print("jobs total:", len(jobs))
print("waiting_on values:", dict(collections.Counter(
    repr(j.get("waiting_on")) for j in jobs if "waiting_on" in j)))
print("depends_on shapes:", dict(collections.Counter(
    type(j.get("depends_on")).__name__ for j in jobs)))
locks = [j["id"] for j in jobs
         if j.get("waiting_on") == "hadi" and j.get("status") == "held"]
print("held waiting-on-Hadi locks:", len(locks), locks)
for lk in locks:
    rows = [j for j in jobs
            if isinstance(j.get("depends_on"), list)
            and lk in j["depends_on"]
            and j.get("status") not in ("done", "superseded")]
    corr = [j["id"] for j in rows if "corrects_finding" in j]
    print(f"{lk} open dependents: {len(rows)}")
    for j in rows:
        print(f"  {j['id']} status={j.get('status')} "
              f"kind={j.get('kind')} "
              f"corrects_finding={j.get('corrects_finding')!r}")
    print(f"{lk} corrective dependents: {len(corr)} {corr}")
    print(f"{lk} non-corrective dependents: {len(rows) - len(corr)}")
