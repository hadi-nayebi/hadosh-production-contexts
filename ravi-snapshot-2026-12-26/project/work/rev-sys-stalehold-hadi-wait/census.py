"""Reviewer census: waiting_on carriers + synonym field spellings in live register. Run from OPS."""
import json, re
reg=json.load(open('jobs.json')); jobs=reg['jobs']
syn=re.compile(r'wait|await',re.I)
outside=[]
for j in jobs:
    for k in j:
        if k=='waiting_on': continue
        if syn.search(k) and k!='waiting_on_job':
            outside.append((j['id'],k))
carriers=[j for j in jobs if j.get('waiting_on') is not None]
shapes=[(j['id'],type(j['waiting_on']).__name__,sorted(j['waiting_on']) if isinstance(j['waiting_on'],dict) else j['waiting_on']) for j in carriers]
print('jobs',len(jobs))
print('waiting_on carriers',len(carriers),shapes)
print('synonym wait/await field spellings outside waiting_on/waiting_on_job:',outside)
print('count_outside',len(outside))
