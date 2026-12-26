import sys, json, math
sys.path.insert(0,'/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import focus
live=json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
print("live preview_job:", (focus.preview_job(live) or {}).get('id'))
print("live triggers:", [(j['id'],j.get('trigger')) for j in live['jobs'] if j.get('trigger') is not None])
# candidates that preview_job would consider
for j in live['jobs']:
    if j.get('status') in ("held","scheduled","running","code-done","waiting_blender_admission"):
        text=f"{j.get('id')} {j.get('task') or ''} {j.get('title') or ''}".lower()
        if any(w in text for w in ("preview","dailies","daily")):
            print(" cand", j['id'], j['status'], j.get('type'), bool(j.get('trigger')))

def reg(preview_status="held", trig={"job":"RENDER-U2","condition":"pass_a_complete"}, extra=()):
    jobs=[{"id":"RENDER-U2","status":"running","type":"build","unit":"U2"},
          {"id":"OPS-DAILIES-0910","status":preview_status,"type":"ops","unit":"U2","task":"send preview","hold":"x","trigger":trig,"depends_on":["RENDER-U2"]}]
    return {"jobs":jobs+list(extra),"focus":{"unit":"U2"}}
def st(r, render):
    j=r['jobs'][1]; return focus.trigger_state(j,r,render,1000)
base={"job":"RENDER-U2","total":2748,"odd_done":1374,"even_done":0,"done":1374,"s_per_frame":6.0,"last_frame_t":1000}
cases=[
 ("met normal", reg(), base),
 ("render job missing (None) parity met", reg(), {k:v for k,v in base.items() if k!="job"}),
 ("odd_done=inf", reg(), dict(base,odd_done=math.inf)),
 ("odd_done=nan", reg(), dict(base,odd_done=math.nan)),
 ("total=inf", reg(), dict(base,total=math.inf)),
 ("total=nan", reg(), dict(base,total=math.nan)),
 ("rate=nan unmet", reg(), dict(base,odd_done=10,s_per_frame=math.nan)),
 ("rate=inf unmet", reg(), dict(base,odd_done=10,s_per_frame=math.inf)),
 ("odd>want stale extras", reg(), dict(base,odd_done=2000)),
]
for name,r,render in cases:
    try:
        s=st(r,render); print(name,"->",s['state'],"eta",s['eta'])
        if s['state']=='unmet':
            pv=focus.preview_state(r,render,1000); print("   preview_state:",pv['state'],pv['evidence'][:90])
    except Exception as e:
        print(name,"-> CRASH",type(e).__name__,e)
# preview_job shadowing: another held job with trigger mentioning preview in task, earlier in register
shadow={"id":"SYS-PREVIEW-CHECK","status":"held","type":"build","unit":"U2","task":"check preview code","trigger":{"job":"RENDER-U2","condition":"job_done"},"hold":"x"}
r=reg(extra=[shadow]); r['jobs']=[r['jobs'][0],shadow,r['jobs'][1]]
print("shadow preview_job:", focus.preview_job(r)['id'])
# code-done preview job, absent trigger
r=reg(preview_status="code-done",trig=None); print("code-done absent:", focus.preview_state(r,base,1000))
# held job trigger met but hold is a Hadi decision
r=reg(); r['jobs'][1]['hold']="WAITING ON HADI decision"
print("held met ready despite Hadi hold:", focus.is_ready_job(r['jobs'][1],r,base))
# duplicate/out-of-range frame numbers in renderstat parity counting (replicate its count)
nums=[1,1,3,9999]
print("parity count dup+outofrange:", sum(1 for n in nums if n%2==1), "of", len(nums))
