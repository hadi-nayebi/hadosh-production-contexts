"""Live census for SYS-DASH-DIAGNOSIS-CODEDONE-COUNT.

Run from OPS: python3 ../../../../projects/section-zero-blender/work/sys-dash-diagnosis-codedone-count/census.py
"""
import collections
import json
import os
import sys
import time

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import dashboard  # noqa: E402
import focus  # noqa: E402
import jobsdb  # noqa: E402

reg = jobsdb.read()
jobs = reg["jobs"]
print("source jobs", len(jobs))
print("statuses", dict(collections.Counter(j.get("status") for j in jobs)))
workers = json.load(open(os.path.join(OPS, "workers.json")))["workers"]
print("workers", len(workers),
      dict(collections.Counter(w.get("status") for w in workers
                               if isinstance(w, dict))))
dead = focus.dead_worker_jobs(reg, workers)
print("dead_worker_jobs", len(dead), [j["id"] for j, _w in dead])
diag = dashboard.jobs_diag(reg, workers, now=time.time())
count = [d for d in diag if d["problem"].startswith("Register says")]
print("count_lines", len(count), [d["problem"] for d in count])
print("dead_lines",
      sum("reads running but its worker" in d["problem"] for d in diag))
