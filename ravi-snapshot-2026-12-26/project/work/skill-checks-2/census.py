"""Independent census for SKILL-CHECKS-IN-SKILLS-2: shortcut builds finished 12:00-21:14 EST Dec 25 2026.
Reads every register row once; finished_at in BOTH shapes (ISO string with offset, epoch float/int).
Run: python3 work/skill-checks-2/census.py"""
import json, sys, re
from datetime import datetime
from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York')
J='/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'
d=json.load(open(J))
lo=datetime(2026,12,25,12,0,tzinfo=NY); hi=datetime(2026,12,25,21,14,tzinfo=NY)
def t(v):
    if v is None or v=='' : return None
    if isinstance(v,bool): raise ValueError('bool time')
    if isinstance(v,(int,float)): return datetime.fromtimestamp(float(v),NY)
    if isinstance(v,str):
        s=v.strip()
        if re.fullmatch(r'\d+(\.\d+)?',s): return datetime.fromtimestamp(float(s),NY)
        return datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(NY)
    raise ValueError(repr(v))
def verdict(j):
    for k in ('method_verdict','verdict'):
        v=j.get(k)
        if isinstance(v,str) and v.strip().lower().startswith('shortcut'): return True
    vc=j.get('verdict_copy')
    if isinstance(vc,dict) and str(vc.get('value','')).lower().startswith('shortcut'): return True
    return False
shapes={}; bad=[]; rows=[]
for j in d['jobs']:
    v=j.get('finished_at'); shapes[type(v).__name__]=shapes.get(type(v).__name__,0)+1
    try: ft=t(v)
    except Exception as e: bad.append((j['id'],repr(v))); continue
    if j['id'].startswith('REV-'): continue  # reviews-of-builds; AUDIT-* audit jobs carry their own verdict and count
    if not verdict(j) or ft is None: continue
    if lo<=ft<=hi: rows.append((ft.isoformat(timespec='seconds'),j['id'],type(v).__name__))
rows.sort()
print('rows walked',len(d['jobs']),'finished_at shapes',shapes,'unparseable',bad)
print('shortcut builds 12:00-21:14:',len(rows))
for r in rows: print(*r)
