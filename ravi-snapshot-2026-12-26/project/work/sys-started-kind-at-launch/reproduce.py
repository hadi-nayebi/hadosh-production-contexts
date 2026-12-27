#!/usr/bin/env python3
"""Reproduce SYS-STARTED-KIND-AT-LAUNCH known-bad on pre-fix jobsdb:
a job enters running/code-done/done with no started_at and no kind and
the write is accepted. Run from OPS."""
import copy, json, os, sys, tempfile
sys.path.insert(0, os.getcwd())
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="throughput window 01:39-03:39 Dec 26 register census",
          known_bad="running job with no started_at and no kind writes clean",
          live_shape="live register running/code-done/done jobs")

def attempt(prev_status, to_status, **kw):
    j = dict(id="PROBE-1", type="build", status=prev_status, worker="probe",
             est_min=5, claim_proof=copy.deepcopy(CP),
             code_done=dict(derived=[], derived_none="probe",
                            hostile=[], hostile_na="probe"))
    j.update(kw)
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": [j]}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: d["jobs"][0].update(status=to_status), path=path)
        return "ACCEPTED"
    except ValueError as e:
        return f"REFUSED: {e}"
    finally:
        os.unlink(path)

for prev, to in [("scheduled", "running"), ("running", "code-done"),
                 ("code-done", "done"), ("scheduled", "done")]:
    print(f"{prev} -> {to}, no started_at, no kind: {attempt(prev, to)}")
print("scheduled -> running, garbage kind:",
      attempt("scheduled", "running", kind="banana"))
print("scheduled -> running, garbage started_at:",
      attempt("scheduled", "running", kind="video", started_at="next tuesday-ish"))
# live census: gated statuses missing started_at/kind
d = jobsdb.read()
for st in ("running", "code-done", "done"):
    js = [j for j in d["jobs"] if j.get("status") == st]
    print(f"live {st}: {len(js)} jobs, "
          f"{sum(1 for j in js if not j.get('started_at'))} no started_at, "
          f"{sum(1 for j in js if j.get('kind') not in ('video','system'))} no kind")
