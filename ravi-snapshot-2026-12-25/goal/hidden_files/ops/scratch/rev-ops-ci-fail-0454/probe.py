import copy, os, sys
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0,OPS)
import drift_check, jobsdb
live=jobsdb.read()
def variant(status, cp):
    d=copy.deepcopy(live)
    for j in d['jobs']:
        if j['id']=='SYS-REWORK-GATE':
            j['status']=status
            if not cp: j.pop('claim_proof',None)
    try:
        jobsdb.validate(d); return 'OK'
    except ValueError as e: return 'RAISE: '+str(e)[:200]
print('SYS superseded, no CP (pre-fix known-bad shape):', variant('superseded',False))
print('SYS running,    no CP (pinned known-bad):     ', variant('running',False))
print('SYS running,    with CP (control):             ', variant('running',True))
print('SYS code-done,  no CP:                         ', variant('code-done',False))
CP={"scope":"single","boundary":"MIX fixture. Out of scope: gate semantics.","reference":"ready system job launches","known_bad":"no claim_proof, no launch","live_shape":"fixture register as written"}
def mreg(cp):
    jobs=[{"id":f"v{i}","unit":"U2","status":"running","type":"build","kind":"video","worker":"w"} for i in (1,2,3)]
    s={"id":"s9","unit":"U2","status":"scheduled","type":"ops","kind":"system"}
    if cp is not None: s['claim_proof']=cp
    jobs.append(s)
    return {"reg":{"focus":{"allowed_units":["U2"]},"jobs":jobs},"throughput":{}}
for name,cp in [('complete CP',dict(CP)),('no CP',None),('class CP no enumeration',dict(CP,scope='class')),('CP missing boundary', {k:v for k,v in CP.items() if k!='boundary'})]:
    f=drift_check.r_mix(mreg(cp))
    print(name,'->',[(x['severity'],x['order'][:110]) for x in f])
