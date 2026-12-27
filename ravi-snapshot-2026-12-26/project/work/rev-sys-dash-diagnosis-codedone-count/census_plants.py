"""Reviewer census + unseen plants for REV-SYS-DASH-DIAGNOSIS-CODEDONE-COUNT.
Run from OPS: python3 ../../../../projects/section-zero-blender/work/rev-sys-dash-diagnosis-codedone-count/census_plants.py"""
import json, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import dashboard

# Census: live status spellings vs claimed exact-match sets
reg = json.load(open(os.path.join(OPS, "jobs.json")))
workers = json.load(open(os.path.join(OPS, "workers.json")))
wlist = workers if isinstance(workers, list) else workers.get("workers", [])
from collections import Counter
js = Counter(j.get("status") for j in reg["jobs"] if isinstance(j, dict))
ws = Counter(w.get("status") for w in wlist if isinstance(w, dict))
claimed_job = {"scheduled","held","running","code-done","done","superseded","waiting_blender_admission"}
claimed_worker = {"running","done"}
print("job statuses", dict(js))
print("worker statuses", dict(ws))
print("count_outside job-status", sum(v for k,v in js.items() if k not in claimed_job))
print("count_outside worker-status", sum(v for k,v in ws.items() if k not in claimed_worker))
# running jobs whose worker entry is absent / finished, live
import focus
print("live dead_worker_jobs", len(focus.dead_worker_jobs(reg, wlist)))

NOW = 1798300000
def wid(n): return f"{n:08x}-0000-4000-8000-000000000000"
def job(jid, status, n=None, worker=None):
    j = {"id": jid, "status": status, "est_min": 15,
         "started_at": "2026-12-26T10:20:00-05:00"}
    if worker is not None: j["worker"] = worker
    elif n is not None: j["worker"] = wid(n)
    return j
def worker(n, status): return {"id": f"{n:08x}", "status": status}
def count(diag): return [d["problem"] for d in diag if d["problem"].startswith("Register says")]
def dead(diag): return [d["problem"] for d in diag if "reads running but its worker" in d["problem"]]

# P1 worker status 'finished'/'completed' spellings (builder used 'done')
reg1 = {"requests": [], "jobs": [job(f"J{i}", "running", i) for i in range(1, 6)]}
w1 = [worker(1, "finished"), worker(2, "completed"), worker(3, "done"),
      worker(4, "failed"), worker(5, "running")]
d = dashboard.jobs_diag(reg1, w1, now=NOW)
print("P1 finished/completed/failed workers: count", count(d), "dead", len(dead(d)))

# P2 worker status 'Running' capital: dead predicate treats non-'running' as finished
d = dashboard.jobs_diag(reg1, [worker(i, "Running") for i in range(1, 6)], now=NOW)
print("P2 capital Running workers: count", count(d), "dead", len(dead(d)))

# P3 duplicate worker entries, running + done same id: running wins
d = dashboard.jobs_diag({"requests": [], "jobs": [job("J1", "running", 1)]},
                        [worker(1, "done"), worker(1, "running")], now=NOW)
print("P3 dup worker running+done: count", count(d), "dead", len(dead(d)))

# P4 boundary: nrun == nw+1 silent, nw+2 flags
for nrun, nw in ((2, 1), (3, 1)):
    r = {"requests": [], "jobs": [job(f"J{i}", "running", 100 + i) for i in range(nrun)]}
    d = dashboard.jobs_diag(r, [worker(9, "running")] * nw, now=NOW)
    print(f"P4 boundary nrun={nrun} nw={nw}: count", count(d))

# P5 hostile containers: jobs dict, workers dict, unhashable worker field
for label, r, w in (
    ("jobs-dict", {"requests": [], "jobs": {"J1": job("J1", "running", 1)}}, []),
    ("workers-dict", {"requests": [], "jobs": [job("J1", "running", 1)]}, {"id": "x"}),
    ("worker-list-field", {"requests": [], "jobs": [job(f"J{i}", "running", worker=["x"]) for i in range(3)]}, []),
    ("worker-int-field", {"requests": [], "jobs": [job(f"J{i}", "running", worker=7) for i in range(3)]}, []),
    ("reg-none-jobs", {"requests": [], "jobs": None}, None),
):
    try:
        d = dashboard.jobs_diag(r, w, now=NOW)
        print(f"P5 {label}: no crash, count", count(d))
    except Exception as e:
        print(f"P5 {label}: CRASH {type(e).__name__}: {e}")

# P6 same job dict object twice (duplicate register entry), worker finished
j = job("J1", "running", 1)
d = dashboard.jobs_diag({"requests": [], "jobs": [j, j, job("J2", "running", 2)]},
                        [worker(1, "done"), worker(2, "running")], now=NOW)
print("P6 duplicated job entry dead worker: count", count(d), "dead", len(dead(d)))

# P7 ravi-slot running, slot not live: still counts (named limit family)
r = {"requests": [], "jobs": [job("R1", "running", worker="ravi-slot"),
                              job("J1", "running", 1), job("J2", "running", 2)]}
d = dashboard.jobs_diag(r, [], now=NOW)
print("P7 ravi-slot + 2 running, 0 workers: count", count(d))
