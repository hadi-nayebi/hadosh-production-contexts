import os, sys, json
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0,OPS)
import drift_check as D
def ctx(jobs): return {"reg":{"jobs":jobs}}
def J(i,**kw):
 j={"id":i,"type":"build","status":"running","depends_on":[]}; j.update(kw); return j
gate=J("GATE-U2-PRERENDER",type="ops",status="done")
cases=[
 ("reference clean",[J("RENDER-U2",depends_on=["GATE-U2-PRERENDER"]),gate,J("REV-X",type="review")],0),
 ("U3-render review dep",[J("U3-render",depends_on=["REV-X"]),J("REV-X",type="review")],1),
 ("RU3-render review dep",[J("RU3-render",depends_on=["REV-X"]),J("REV-X",type="review")],1),
 ("sole dep claim-gate",[J("RENDER-U3",depends_on=["SYS-VIDEO-CLAIM-GATE-2"]),J("SYS-VIDEO-CLAIM-GATE-2",status="done")],1),
 ("sole dep investigate",[J("RENDER-U3",depends_on=["U2-INVESTIGATE"]),J("U2-INVESTIGATE",status="done")],1),
 ("sole dep GATE-X build+review",[J("RENDER-U3",depends_on=["GATE-X"]),J("GATE-X",type="build+review",status="done")],1),
 ("live pre-fix both",[J("RENDER-U2",depends_on=["REV-U2-COMPARE-3","GATE-U2-PRERENDER"]),
   J("GATE-U2-PRERENDER",type="ops",status="done",depends_on=["REV-U2-COMPARE-3"]),
   J("REV-U2-COMPARE-3",type="review")],2),
]
ok=True
for name,jobs,want in cases:
 got=D.r_render_deps(ctx(jobs)); print(name,len(got),"want",want,[g["evidence"] for g in got])
 ok &= len(got)==want
reg=json.load(open(os.path.join(OPS,"jobs.json")))
live=D.r_render_deps({"reg":reg}); print("live register findings",len(live),[g["evidence"] for g in live])
ok &= len(live)==0
print("PROBE","PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
