"""Live census for the own-evidence floor: identical-record groups,
open build jobs carrying a record, and how many records carry at
least one entry present in no other job's record (floor met) vs
entries but none own (floor would refuse at entering)."""
import json, os, sys
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb

jobs = jobsdb.read(os.path.join(jobsdb.OPS, "jobs.json"))["jobs"]
recs = {}
for j in jobs:
    if isinstance(j.get("code_done"), dict):
        recs.setdefault(json.dumps(j["code_done"], sort_keys=True),
                        []).append(j["id"])
dups = [v for v in recs.values() if len(v) > 1]
print("jobs", len(jobs), "dict records",
      sum(len(v) for v in recs.values()),
      "identical-record groups", len(dups), dups)
open_build = [j["id"] for j in jobs
              if isinstance(j.get("code_done"), dict)
              and jobsdb._is_build(j)
              and j.get("status") not in ("done", "code-done",
                                          "superseded")]
print("open build with record", len(open_build), open_build)
floor_met = floor_unmet = reasons_only = 0
for j in jobs:
    rec = j.get("code_done")
    if not isinstance(rec, dict):
        continue
    entries = jobsdb._entries(rec, "derived") + \
        jobsdb._entries(rec, "hostile")
    if not entries:
        reasons_only += 1
    elif jobsdb._own_evidence(j.get("id"), rec, jobs):
        floor_met += 1
    else:
        floor_unmet += 1
print("floor met", floor_met, "entries but none own", floor_unmet,
      "reasons-only", reasons_only)
