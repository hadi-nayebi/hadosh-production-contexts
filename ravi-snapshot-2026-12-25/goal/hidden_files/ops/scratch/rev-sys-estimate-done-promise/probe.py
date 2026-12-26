import sys, os, json, math
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0,OPS)
import drift_check as D
told="2026-12-25T04:55"; tt=D.parse_t(told)
def est(**kw):
    p={"id":"E1","kind":"estimate","tracks":"render","status":"open","job":"RENDER-U2","what":"U2 render","told_finish":told}
    p.update(kw); return p
def run(items, off=35, rjob="RENDER-U2", streak=1, extra=None, state=None):
    render={"finish":tt+off*60,"job":rjob}
    if extra: render.update(extra)
    c={"promises":{"items":items},"render":render,"state":state if state is not None else {"estimate_off":{f"E1@{told}":streak}},"now":tt}
    try:
        f=D.r_estimate(c); return f, c.get("_next",{}).get("estimate_off")
    except Exception as e:
        return f"RAISED {type(e).__name__}: {e}", None
cases=[
 ("reference open bound drift streak1", run([est()])),
 ("done other-job (E-0155 shape)", run([est(status="done",job=None)])),
 ("closed bound", run([est(status="closed")])),
 ("open other job", run([est(job="RENDER-U1")])),
 ("open no job", run([est(job=None)])),
 ("open job list", run([est(job=["RENDER-U2"])])),
 ("target no job", run([est()],rjob=None)),
 ("told prose", run([est(told_finish="~16:15 EST (estimate), told 13:43")])),
 ("told huge int 10**400", run([est(told_finish=10**400)])),
 ("told huge neg int", run([est(told_finish=-(10**400))])),
 ("told list", run([est(told_finish=["2026-12-25T04:55"])])),
 ("told dict", run([est(told_finish={"t":told})])),
 ("told epoch float ok drift", run([est(told_finish=tt)],streak=1,state={"estimate_off":{f"E1@{tt}":1}})),
 ("finish_effective inf, finish valid drift", run([est()],extra={"finish_effective":math.inf})),
 ("finish_effective garbage str, finish valid", run([est()],extra={"finish_effective":"soon"})),
 ("status missing", run([{k:v for k,v in est().items() if k!="status"}])),
 ("kind missing", run([{k:v for k,v in est().items() if k!="kind"}])),
 ("tracks missing", run([{k:v for k,v in est().items() if k!="tracks"}])),
 ("id+what missing, no job", run([est(id=None,what=None,job=None)])),
 ("streak huge int", run([est()],streak=10**400)),
]
for name,(f,nxt) in cases:
    print(name,"->", (len(f) if isinstance(f,list) else f), [x["evidence"][:90] for x in f] if isinstance(f,list) else "", "next=",nxt)
# live
prom=json.load(open(os.path.join(OPS,"promises.json")))
print("live kinds/statuses/tracks:",sorted({(str(p.get('kind')),str(p.get('status')),str(p.get('tracks'))) for p in prom['items'] if isinstance(p,dict)}))
for p in prom['items']:
    if isinstance(p,dict) and p.get('kind')=='estimate':
        print("live estimate",p.get('id'),p.get('status'),p.get('job'),p.get('told_finish'))
