import sys,copy,json,time; sys.path.insert(0,'.')
import jobsdb, render_policy as rp, drift_check as dc
reg=jobsdb.read(); prom=json.load(open('promises.json'))
res=[]
def chk(name,got,want): ok=got==want; res.append(ok); print(('OK  ' if ok else 'HOLE'),name,'got',got,'want',want)
codes=lambda r,p=None:[f[0] for f in rp.findings(r,None,False,p)]
# live
chk('live FINALPOLICY with FINAL-U2 queued, U2 locked',codes(reg,prom),[])
f2=[j for j in reg['jobs'] if j['id']=='FINAL-U2'][0]
chk('FINAL-U2 is_final_queued',rp.is_final_queued(f2,reg),True)
chk('FINAL-U2 held_by_policy (off idle-slot)',rp.held_by_policy(f2,reg),True)
chk('estimate_frozen RENDER-U2',rp.estimate_frozen('RENDER-U2',reg),True)
# FINAL-U2 queued with U2 unlocked -> MARKER
r=copy.deepcopy(reg); r['deliverables']['locked_units']=[x for x in r['deliverables']['locked_units'] if x['unit']!=2]
chk('queued final for unlocked U2',codes(r,prom),['MARKER'])
# FINAL-U2 running while queue not released -> QUEUE
r=copy.deepcopy(reg); j=[x for x in r['jobs'] if x['id']=='FINAL-U2'][0]; j['status']='running'; j.pop('final_queue'); j.pop('hold')
chk('final U2 running, queue not released',codes(r,prom),['QUEUE'])
# released + slot idle -> RELEASE
r=copy.deepcopy(reg); r['deliverables']['final_queue_released']=True
chk('queue released, slot idle',codes(r,prom),['RELEASE'])
# estimate open bound to FINAL-U2
for st,want in [('open',['ESTOPEN']),('OPEN ',['ESTOPEN']),('superseded',[]),('done',[]),('closed',[]),('cancelled',[]),(None,[]),(1,[])]:
    p=copy.deepcopy(prom); items=p['items']; items.append({'id':'P-X','kind':'estimate','status':st,'tracks':'render','job':'FINAL-U2','told_finish':'2026-12-25T19:00:00-05:00'})
    chk(f'estimate status {st!r} on FINAL-U2',codes(reg,p),want)
    chk(f'  ESTOPEN agrees with ESTIMATE open test ({st!r})',dc._estimate_open(items[-1]),want==['ESTOPEN'])
# chunk draft for unlocked U3 running: no finding
r=copy.deepcopy(reg); r['jobs'].append({'id':'DRAFT-U3-C1','unit':'U3','status':'running','render_kind':'draft','type':'build'})
chk('draft chunk U3 running',codes(r,prom),[])
# chunk draft without marker waiting while slot idle: does CONSTRAINT see it?
r=copy.deepcopy(reg); r['jobs'].append({'id':'DRAFT-U3-C2','unit':'U3','status':'scheduled','render_kind':'draft','type':'build'})
print('INFO drift _is_render_job(DRAFT-U3-C2, render_kind only):',dc._is_render_job(r['jobs'][-1]),' render_policy.is_render:',rp.is_render(r['jobs'][-1]))
# render_kind null / empty on non-render job
for v in [None,'',' final ']:
    r=copy.deepcopy(reg); r['jobs'].append({'id':'U3-SOMETHING','unit':'U3','status':'running','render_kind':v,'type':'build'})
    chk(f'render_kind {v!r} on running U3 job',codes(r,prom),['KIND'] if v in (None,'') else ['UNLOCKED'])
print(f'{sum(res)}/{len(res)} as expected')
