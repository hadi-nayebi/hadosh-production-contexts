import sys, os
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus
rdy = [{"id": "B1", "type": "build", "unit": "U2"}, {"id": "REV-X", "type": "review", "unit": "U2"}]
for n in (2, 3, 4):
    lp, _ = focus.launch_plan(rdy, 0, 3, n_awaiting_review=n)
    print("awaiting", n, "->", [j["id"] for j in lp])
import dashboard as D
reg = {"focus": {"allowed_units": ["U2"]}, "requests": [], "jobs":
       [{"id": f"c{i}", "unit": "U2", "status": "code-done", "type": "build"} for i in range(3)]}
D.load_jobs = lambda: reg
D.slot_queued_job_ids = lambda path=None: set()
plan = {"blocks": [
    {"id": "BLD1", "title": "build block", "type": "build", "units": ["U2"], "status": "waiting", "depends_on": []},
    {"id": "REV-BLK", "title": "review block", "type": "review", "units": ["U2"], "status": "waiting", "depends_on": []}]}
out = D.diagnose(plan, [{"name": "w1", "status": "running", "type": "ops"}],
                 [{"cpu_window_pct": 90, "cpu_live_pct": 90}], 1798180000.0)
for d in out:
    print(d["sev"], d["change"])
