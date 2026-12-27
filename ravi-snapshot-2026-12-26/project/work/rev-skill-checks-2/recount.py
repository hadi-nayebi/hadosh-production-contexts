import json,re
from datetime import datetime
from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York')
d=json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
lo=datetime(2026,12,25,12,0,tzinfo=NY); hi=datetime(2026,12,25,21,14,tzinfo=NY)
def t(v):
    if v in (None,''): return None
    if isinstance(v,(int,float)) and not isinstance(v,bool): return datetime.fromtimestamp(v,NY)
    s=str(v).strip()
    try: return datetime.fromtimestamp(float(s),NY)
    except ValueError: pass
    return datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(NY)
from collections import Counter
types=Counter(); shapes=Counter(); verdkeys=Counter()
allsc=[];iso_only=[]
for j in d['jobs']:
    v=j.get('finished_at'); shapes[type(v).__name__]+=1
    for k in j:
        if 'verdict' in k: verdkeys[k]+=1
    mv=' '.join(str(j.get(k,'')) for k in j if 'verdict' in k).lower()
    if 'shortcut' not in mv: continue
    ft=t(v)
    if ft is None or not(lo<=ft<=hi): continue
    types[(j.get('type'),j['id'].startswith('REV-'))]+=1
    allsc.append((j['id'],j.get('type'),type(v).__name__,ft.strftime('%H:%M')))
print(shapes, verdkeys)
print(types)
b=[x for x in allsc if x[1]=='build']
print('type==build shortcut in window:',len(b),' iso-only:',sum(1 for x in b if x[2]=='str'))
nb=[x for x in allsc if x[1]!='build']
for x in nb: print('NONBUILD',x)
json.dump(allsc,open('recount.json','w'),indent=0)
