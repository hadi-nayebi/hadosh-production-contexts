import json, re, collections, os
from datetime import datetime
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
d=json.load(open(os.path.join(OPS,'jobs.json'))); jobs=d['jobs']
def parse(v):
    if isinstance(v,bool): return None
    if isinstance(v,(int,float)): return float(v)
    if isinstance(v,str):
        s=v.strip()
        if re.fullmatch(r'\d{9,11}(\.\d+)?',s): return float(s)
        try: return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
        except ValueError: return None
def actual(j):
    s=parse(next((j.get(k) for k in ('started_at','started') if j.get(k)),None))
    f=parse(next((j.get(k) for k in ('finished_at','finished','closed_at') if j.get(k)),None))
    return ((f-s)/60,f) if s and f and f>s else (None,None)
def fam(i):
    x=re.sub(r'-C\d{1,2}(?=-|$)','-C#',str(i))
    m=re.match(r'^(.+)-([1-9]\d?)$',x)
    return m.group(1)+'-#' if m else x
groups=collections.defaultdict(list)
for j in jobs: groups[fam(j['id'])].append(j)
print('jobs',len(jobs),'families with 2+ members',sum(1 for v in groups.values() if len(v)>1))
stale=[]
for k,v in groups.items():
    done=[]
    for j in v:
        a,f=actual(j); est=j.get('est_min')
        if j['status']=='done' and a and isinstance(est,(int,float)) and not isinstance(est,bool) and est>0:
            done.append((f,a,j))
    if not done: continue
    f,a,last=max(done,key=lambda t:(t[0],t[1],t[2]['id']))
    if a<=1.5*last['est_min']: continue
    for j in v:
        if j['status'] in ('scheduled','held','running') and isinstance(j.get('est_min'),(int,float)) and j['est_min']<a:
            stale.append((j['id'],j['status'],j['est_min'],last['id'],round(a,1),last['est_min']))
print('open stale siblings (est < last actual, last >1.5x its est):',len(stale))
for s in stale: print(s)
for j in jobs:
    if re.match(r'U3-REBIND-C0\d-BEAD',j['id']):
        a,f=actual(j); print(j['id'],'est',j['est_min'],'actual',round(a,1),'ratio',round(a/j['est_min'],2))
