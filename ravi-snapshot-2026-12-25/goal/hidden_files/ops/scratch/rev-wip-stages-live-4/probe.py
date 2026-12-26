import json, os, shutil, sys, time
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0,OPS)
import dashboard as D, focus
focus.STAGE_LIMITS_APPROVED=True
def reg(n): return {"focus":{"allowed_units":["U2"]},"requests":[],"jobs":[{"id":f"c{i}","unit":"U2","status":"code-done","type":"build"} for i in range(n)]}
def orders(r,plan,workers):
    D.load_jobs=lambda:r; D.slot_queued_job_ids=lambda path=None:set()
    return [d["change"] for d in D.diagnose(plan,workers,[{"cpu_window_pct":90,"cpu_live_pct":90}],1798180000.0)]
q={"blocks":[{"id":"Q1","title":"q","type":"build","units":["U2"],"status":"waiting","depends_on":[],"question":"why?"}]}
b={"blocks":[{"id":"BLK1","title":"blk","type":"build","units":["U2"],"status":"waiting","depends_on":["ZZZ"]}]}
for n in (2,3,4):
    print(n,"Q",[c for c in orders(reg(n),q,[{"name":"w","status":"running","type":"ops"}]) if "research" in c])
    print(n,"B",[c for c in orders(reg(n),b,[]) if "owner" in c or "blocker" in c])
# critpath rule 6 in scratch copy: ready build block, 3 code-done, side work off path
S=os.path.join(OPS,"scratch/rev-wip-stages-live-4/cp"); shutil.rmtree(S,ignore_errors=True); os.makedirs(S)
for f in ("critpath.py","focus.py"): shutil.copy(os.path.join(OPS,f),S)
now=int(time.time())
cp={"delivery":"x","requested_at":now-7200,"plan_blocks":[],"blocks":[
 {"id":"P1","title":"build path block","slot":"none","est":10,"needs":[],"type":"build","unit":"U2"}]}
json.dump(cp,open(os.path.join(S,"critical-path.json"),"w"))
json.dump(reg(3),open(os.path.join(S,"jobs.json"),"w"))
json.dump({"blocks":[]},open(os.path.join(S,"plan.json"),"w"))
json.dump({"workers":[{"name":"side","status":"running","started_at":now-3600,"blocks":["SIDE1"]}]},open(os.path.join(S,"workers.json"),"w"))
sys.path.insert(0,S)
import importlib, critpath
critpath.OPS=S
m=critpath.metrics(since=now-7200,now=now)
print("CRIT orders",m["orders"]); print("CRIT lines",[l for l in m["lines"] if "Review column" in l or l.startswith("6 ")])
