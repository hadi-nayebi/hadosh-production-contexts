"""SYS-DAILIES-HADI-WAIT live census: every job in live jobs.json judged
for the DAILIES waiting-on-Hadi evidence (waiting_on carrier, live
preview job, open constraint seed), rest named unjudged; plus the live
DAILIES finding and preview_state. Run from OPS dir."""
import json
import sys
import time

sys.path.insert(0, ".")
import drift_check as D
import focus

reg = json.load(open("jobs.json"))
jobs = reg["jobs"]
byid = {j["id"]: j for j in jobs if isinstance(j.get("id"), str)}
now = time.time()

carriers = [j for j in jobs if j.get("waiting_on") is not None]
well = [j["id"] for j in carriers if focus.waiting_on_hadi(j, byid, now)]
live_preview = [j["id"] for j in jobs
                if j.get("preview_delivery") is True
                and j.get("status") in ("held", "scheduled", "running",
                                        "code-done",
                                        "waiting_blender_admission")]
seeds = [j["id"] for j in jobs if focus._is_constraint_seed(j)]
judged = {j["id"] for j in carriers} | set(live_preview) | set(seeds)
print(f"source jobs {len(jobs)}")
print(f"judged {len(judged)}")
print(f"named unjudged {len(jobs) - len(judged)}")
print(f"waiting_on carriers {len(carriers)} well-formed {well}")
print(f"live preview jobs {len(live_preview)} {live_preview}")
print(f"open constraint seeds {len(seeds)} {seeds}")
wait = focus.hadi_wait_state(reg, now)
print(f"hadi_wait_state {wait}")
pv = focus.preview_state(reg, None, now)
print(f"preview_state state {pv['state']} job {pv['job']}")
print(f"preview_state evidence {pv['evidence']}")
print(f"preview_state order {pv['order']}")
dailies = json.load(open("dailies.json"))
f = D.r_dailies({"reg": reg, "dailies": dailies, "now": now,
                 "render": None})
print(f"live DAILIES findings {len(f)}")
for x in f:
    print(f"DAILIES severity {x['severity']} evidence {x['evidence']}")
    print(f"DAILIES order {x['order']}")
