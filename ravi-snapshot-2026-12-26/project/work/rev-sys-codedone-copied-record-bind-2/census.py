"""Live census for REV-SYS-CODEDONE-COPIED-RECORD-BIND-2.

Claimed set: gate reads type in jobsdb.TYPES, status in
jobsdb.STATUSES, code_done records dict (legacy str named), derived/
hostile containers lists of dict entries. Count outside that set.
"""
import collections, json, os, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

d = json.load(open(os.path.join(OPS, "jobs.json")))
jobs = d["jobs"]
outside = 0
for j in jobs:
    if j.get("type") not in jobsdb.TYPES:
        outside += 1
    if j.get("status") not in jobsdb.STATUSES:
        outside += 1
    rec = j.get("code_done")
    if rec is not None and not isinstance(rec, (dict, str)):
        outside += 1
    if isinstance(rec, dict):
        for k in ("derived", "hostile"):
            v = rec.get(k)
            if v is not None and not isinstance(v, list):
                outside += 1
            if isinstance(v, list):
                outside += sum(1 for e in v if not isinstance(e, dict))
print("jobs", len(jobs))
print("types", dict(collections.Counter(j.get("type") for j in jobs)))
print("statuses",
      dict(collections.Counter(j.get("status") for j in jobs)))
print("code_done", dict(collections.Counter(
    type(j.get("code_done")).__name__ for j in jobs
    if "code_done" in j)))
print("count_outside", outside)
