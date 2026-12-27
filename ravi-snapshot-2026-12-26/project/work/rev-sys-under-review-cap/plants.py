import json, os, sys
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0,OPS)
import focus as F, constraint_panel as C, drift_check as D
fails=[]
def check(name,cond,detail=""):
    print(("PASS " if cond else "FAIL ")+name, detail if not cond else "")
    if not cond: fails.append(name)
def reg(na,nu):
    jobs=[{"id":f"U3-A{k}","unit":"U3","status":"code-done","type":"build"} for k in range(na)]
    jobs+=[{"id":f"U3-U{k}","unit":"U3","status":"code-done","type":"build"} for k in range(nu)]
    if nu: jobs.append({"id":"REV-U","unit":"U3","status":"running","type":"review","reviews":[f"U3-U{k}" for k in range(nu)]})
    return {"focus":{"unit":"U3"},"jobs":jobs}
# boundary exactly at reference: no note; one above: note, no DO NOW
for nu,exp in ((3,False),(4,True)):
    f=[x for x in D.r_wip({"reg":reg(0,nu)}) if x.get("subject")=="under_review"]
    check(f"boundary under={nu} note={exp}", bool(f)==exp and all("DO NOW" not in x["order"] and x["severity"]=="note" for x in f), str(f))
# both columns over: awaiting order stands, under stays note (no invented gate)
f=D.r_wip({"reg":reg(4,4)})
aw=[x for x in f if x.get("subject")=="awaiting_review"]; un=[x for x in f if x.get("subject")=="under_review"]
check("awaiting4+under4", len(aw)==1 and "DO NOW" in aw[0]["order"] and len(un)==1 and "DO NOW" not in un[0]["order"] and "review column total 8" in un[0]["evidence"], str(f))
# gate unchanged at under=5, awaiting=0
check("gate awaiting-only", F.review_gate_binds(0) is False and F.review_gate_binds(3) is True)
# hostile beyond builder: reg list/str, entry None/list, jobs tuple
for label,bad in (("reg list",[]),("reg str","x"),("entry None",{"jobs":[None]}),("entry list",{"jobs":[[]]}),("jobs tuple",{"jobs":()})):
    try:
        F.wip_stage_report(bad); check(f"hostile {label}",False,"no refusal")
    except ValueError as e:
        check(f"hostile {label}", "wip register" in str(e), repr(e))
    check(f"hostile {label} count None", F.under_review_count(bad) is None)
# panel on malformed: None stages, never zero counts
check("panel malformed None", C.stages({"jobs":{}}) is None and C.stages({"jobs":[42]}) is None)
check("panel empty reg None (fail-closed, pre-existing)", C.stages({}) is None, str(C.stages({})))
# diag/strip agreement at boundary 3 vs 4
for nu,exp in ((3,False),(4,True)):
    m=C.metrics(reg(0,nu),hist=(),now=1_800_000_000,live=True,render={"done":0,"total":1})
    notes=[d for d in C.diag(m,working=True) if "Under review" in d["problem"]]
    check(f"diag boundary under={nu}", bool(notes)==exp, str(notes))
# live: total_started == len(wip_jobs), review_column == awaiting+under, cap None
live=json.load(open(os.path.join(OPS,"jobs.json")))
rep=F.wip_stage_report(live)
check("live total==wip_jobs", rep["total_started"]==len(F.wip_jobs(live)), f'{rep["total_started"]} vs {len(F.wip_jobs(live))}')
check("live cap None + decision", rep["caps"]["under_review"] is None and rep["under_review_decision"].startswith("WAITING ON HADI:"))
print("live",rep["counts"],"review_column",rep["review_column"],"total_started",rep["total_started"])
print("FAIL "+str(fails) if fails else "ALL PASS plants")
sys.exit(1 if fails else 0)
