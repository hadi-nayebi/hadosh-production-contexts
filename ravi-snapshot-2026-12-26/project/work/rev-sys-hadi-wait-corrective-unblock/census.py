#!/usr/bin/env python3
"""Reviewer census for REV-SYS-HADI-WAIT-CORRECTIVE-UNBLOCK.

Claimed enumeration: corrects_finding {rule, waiting_on_job} declaration,
waiting_on marker on the waiting job, depends_on/depends dependency
spellings read by the gate. Census the live register for spellings
outside that set. Run from PROJ:
  python3 work/rev-sys-hadi-wait-corrective-unblock/census.py
"""
import collections, json, os

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
d = json.load(open(os.path.join(OPS, "jobs.json")))
jobs = d["jobs"]
claimed = {"corrects_finding", "waiting_on", "depends_on", "depends"}
outside = collections.Counter()
for j in jobs:
    for k in j:
        low = k.lower()
        if ("correct" in low or "waiting" in low or "depend" in low) \
                and k not in claimed:
            outside[k] += 1
print("jobs total:", len(jobs))
print("corrects_finding carriers:",
      [(j["id"], j["corrects_finding"], j.get("depends_on"))
       for j in jobs if "corrects_finding" in j])
print("waiting_on values:", dict(collections.Counter(
    repr(j.get("waiting_on")) for j in jobs if "waiting_on" in j)))
print("depends_on shapes:", dict(collections.Counter(
    type(j.get("depends_on")).__name__ for j in jobs)))
print("legacy depends carriers:",
      sum(1 for j in jobs if "depends" in j))
print("similar keys outside claimed set:", dict(outside))
print("count_outside:", sum(outside.values()))
