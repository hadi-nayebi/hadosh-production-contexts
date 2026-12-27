"""Live census for SYS-STALEHOLD-HADI-WAIT. Run from OPS."""
import json
import os
import sys
import time

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
os.chdir(OPS)

import dashboard  # noqa: E402
import drift_check as D  # noqa: E402
import focus  # noqa: E402
import jobsdb  # noqa: E402

reg = json.load(open("jobs.json"))
jobs = reg["jobs"]
byid = {j["id"]: j for j in jobs}
carriers = [j for j in jobs if j.get("waiting_on") is not None]
well = [j for j in carriers if focus.waiting_on_hadi(j, byid, time.time())]
malformed = [j for j in carriers
             if not focus.waiting_on_hadi(j, byid, time.time())]
held = [j for j in jobs if j.get("status") == "held"]
print(f"source_count {len(jobs)}")
print(f"judged_count {len(well)}")
print(f"named_unjudged_count {len(jobs) - len(well)}")
print(f"waiting_on carriers {len(carriers)}")
print(f"well-formed waits {len(well)}: "
      f"{[(j['id'], j['status']) for j in well]}")
print(f"malformed waits {len(malformed)}: "
      f"{[j['id'] for j in malformed]}")
print(f"held jobs {len(held)}")
print(f"hadi_wait_issues {len(jobsdb.hadi_wait_issues(reg))}")
print("STALEHOLD live subjects "
      f"{[f['subject'] for f in D.r_stale_hold({'reg': reg, 'render': {}, 'now': time.time()})]}")
print(f"dashboard waiting-on-hadi "
      f"{dashboard.register_totals(reg)[1]['waiting-on-hadi']}")
lock = byid["LOCK-U3"]
print(f"LOCK-U3 status {lock['status']}")
print(f"LOCK-U3 delivered {len(lock['waiting_on']['delivered'])}")
print(f"LOCK-U3 depends_on {len(lock['depends_on'])}")
