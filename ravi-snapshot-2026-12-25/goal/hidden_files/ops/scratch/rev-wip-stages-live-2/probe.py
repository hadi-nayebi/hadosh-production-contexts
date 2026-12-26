import sys, os
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0,OPS)
import focus, drift_check, dashboard as D
print("flag",focus.STAGE_LIMITS_APPROVED,"cap",focus.REVIEW_CAP)
rdy=[{"id":"B1","type":"build","unit":"U2"},{"id":"REV-X","type":"review","unit":"U2"},{"id":"B2","type":["build"],"unit":"U2"},{"id":"REV-Y","type":["review","ops"],"unit":None}]
for n in (2,3,4,None):
    lp,_=focus.launch_plan(rdy,0,2,n_awaiting_review=n)
    print("launch_plan awaiting",n,"->",[j["id"] for j in lp])
# flag off
focus.STAGE_LIMITS_APPROVED=False
lp,_=focus.launch_plan(rdy,0,2,n_awaiting_review=9); print("flag off awaiting 9 ->",[j["id"] for j in lp])
focus.STAGE_LIMITS_APPROVED=True
# drift MIN3 + MIX at exactly 3 awaiting review
def job(id,**kw):
    d={"id":id,"unit":"U2","status":"scheduled","type":"build","kind":"video","depends_on":[],"skills":[],"est_min":5}
    d.update(kw); return d
reg={"focus":{"allowed_units":["U2"]},"requests":[],"jobs":
 [job(f"c{i}",status="code-done") for i in range(3)]+
 [job("B-READY"),job("B-READY2"),job("B-READY3")]}
print("wip_stages awaiting",focus.wip_stages(reg)["awaiting_review"])
for f in drift_check.r_wip({"reg":reg}):
    print("r_wip",f["rule"],f["order"])
for f in drift_check.r_mix({"reg":reg,"throughput":{},"process_review":{}}):
    print("r_mix",f["rule"],f.get("severity"),f["order"])
# diagnose idle-CPU + also-ready paths at 3
plan={"blocks":[
 {"id":"BLD1","title":"b","type":"build","units":["U2"],"status":"waiting","depends_on":[]},
 {"id":"BLD2","title":"b2","type":"build","units":["U2"],"status":"waiting","depends_on":[]}]}
saved=(D.load_jobs,D.slot_queued_job_ids)
D.load_jobs=lambda: reg; D.slot_queued_job_ids=lambda path=None:set()
try:
    out=D.diagnose(plan,[],[{"cpu_window_pct":10,"cpu_live_pct":10}],1798180000.0)
    print("diagnose idle no-review-ready orders:",[d["change"] for d in out])
    out2=D.diagnose(plan,[{"name":"w","status":"running","type":"ops"}],[{"cpu_window_pct":90,"cpu_live_pct":90}],1798180000.0)
    print("diagnose 1 worker orders:",[d["change"] for d in out2])
finally:
    D.load_jobs,D.slot_queued_job_ids=saved
# jobs_diag at 3
reg2={"focus":{"allowed_units":["U2"]},"requests":[],"jobs":
 [job(f"c{i}",status="code-done") for i in range(3)]+[job("B-READY"),job("REV-READY",type="review",kind="system")]}
print("jobs_diag orders:",[d["change"] for d in D.jobs_diag(reg2,[{"status":"running","name":"w1"}])])
