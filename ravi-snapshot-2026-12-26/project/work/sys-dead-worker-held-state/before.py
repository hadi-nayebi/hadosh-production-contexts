import sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb, drift_check, dashboard

def reg(job):
    return {"requests": [], "jobs": [job]}

# held shapes validate() currently accepts
for label, job in [
    ("held no reason", {"id": "X-A", "status": "held"}),
    ("held whitespace", {"id": "X-A", "status": "held", "hold": "   "}),
    ("held 1 char", {"id": "X-A", "status": "held", "hold": "x"}),
    ("held list", {"id": "X-A", "status": "held", "hold": ["blocked on Y"]}),
    ("held number", {"id": "X-A", "status": "held", "hold": 42}),
    ("held bool", {"id": "X-A", "status": "held", "held_reason": True}),
    ("held two disagreeing", {"id": "X-A", "status": "held", "hold": "blocked on job Y", "held_reason": "waiting on Hadi"}),
    ("held good", {"id": "X-A", "status": "held", "hold": "blocked on U3-BEAD-ON-ARROW review"}),
]:
    try:
        jobsdb.validate(reg(job)); print(label, "ACCEPTED")
    except Exception as e:
        print(label, "refused:", e)

# running job, worker finished in workers.json: drift + dashboard naming?
job = {"id": "U3-GEN-C6", "status": "running", "worker": "e07a5785-cf75-4957-a44c-5d57448199c9",
       "est_min": 35, "skills": [], "type": "build", "kind": "video"}
workers = [{"id": "e07a5785", "status": "done", "name": "u3-gen-c6", "finished_at": 1798280000}]
ctx = {"reg": reg(job), "workers": workers, "now": 1798281000}
for name in ("r_hygiene", "r_vocab"):
    print(name, [f["evidence"] for f in getattr(drift_check, name)(ctx)])
diag = dashboard.jobs_diag(reg(job), workers, now=1798281000)
print("dashboard jobs_diag:", [d["problem"] for d in diag])
