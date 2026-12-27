#!/usr/bin/env python3
"""Known-bad first (SYS-LONG-JOB-SPLIT-REASON): on pre-fix jobsdb, a
scheduled est-60 job with no long_reason/split_into registers clean and
`jobsdb check` naming does not exist; string est_min also writes clean.
Temp register only; live jobs.json untouched.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-long-job-split-reason/probe_before.py
"""
import copy, json, os, sys, tempfile
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="live KIT-PREFLIGHT-ARROW-GRAPH est 60 scheduled",
          known_bad="scheduled est 60 no long_reason accepted unnamed",
          live_shape="live jobs.json est_min shapes")


def attempt(new_job):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": []}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: d["jobs"].append(new_job), path=path)
        return "ACCEPTED"
    except ValueError as e:
        return f"refused: {e}"
    finally:
        os.unlink(path)


base = dict(id="PROBE-LONG", type="build", status="scheduled",
            claim_proof=copy.deepcopy(CP))
print("est60 scheduled no justification:",
      attempt(dict(base, est_min=60)))
print("est60 scheduled empty long_reason:",
      attempt(dict(base, est_min=60, long_reason="  ")))
print("est60 scheduled empty split_into:",
      attempt(dict(base, est_min=60, split_into=[])))
print("string est_min scheduled:",
      attempt(dict(base, est_min="60")))
print("check naming function exists:",
      hasattr(jobsdb, "long_job_issues"))
live = jobsdb.read()
named = [j["id"] for j in live["jobs"]
         if j.get("status") in ("scheduled", "running")
         and isinstance(j.get("est_min"), (int, float))
         and j["est_min"] > 25 and not j.get("long_reason")
         and not j.get("split_into")]
print("live scheduled/running est>25 unjustified (unnamed by check):",
      named)
