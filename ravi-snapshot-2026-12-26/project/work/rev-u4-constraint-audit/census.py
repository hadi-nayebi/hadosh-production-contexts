import json, csv, re
from collections import Counter
d=json.load(open('unit4-build/dump/dump-v3.json')); objs=d['objects']
print('objects',len(objs),'distinct names',len({o['name'] for o in objs}))
print('constraints key present',sum('constraints' in o for o in objs),'nonempty',sum(bool(o.get('constraints')) for o in objs),
      'value types',Counter(type(o.get('constraints')).__name__ for o in objs))
print('types',dict(sorted(Counter(o['type'] for o in objs).items())))
rows=list(csv.DictReader(open('work/u4-constraint-audit/constraints.csv')))
print('csv rows',len(rows),'verdicts',Counter(r['verdict'] for r in rows),'classes',Counter(r['class'] for r in rows),
      'ncon sum',sum(int(r['n_constraints']) for r in rows))
print('csv names == dump names order', [r['object'] for r in rows]==[o['name'] for o in objs])
SYN=re.compile(r"track|follow|stretch|constraint",re.I)
ALT=re.compile(r"clamp|pivot|shrink|damped|locked|solver|magnet|ik\b|child of|floor|path",re.I)
alt=[o['name'] for o in objs if ALT.search(o['name']) and not SYN.search(o['name'])]
print('synonym alt outside SYN count_outside',len(alt),alt[:20])
print('SYN names',[o['name'] for o in objs if SYN.search(o['name'])])
# fcurve path sources
src=Counter(); paths=Counter(); allpaths=Counter()
def walk(x,srcname):
    if isinstance(x,dict):
        if 'path' in x and isinstance(x['path'],str): allpaths[(srcname,x['path'].split('[')[0])]+=1
        for k,v in x.items(): walk(v,srcname)
    elif isinstance(x,list):
        for v in x: walk(v,srcname)
for o in objs:
    for k in ('anim',):
        a=o.get(k)
        if a:
            for fc in a.get('fcurves',[]): paths[fc['path']]+=1; src['object']+=1
    da=(o.get('data') or {}).get('anim')
    if da:
        for fc in da.get('fcurves',[]): paths[fc['path']]+=1; src['data']+=1
    walk(o,'obj')
print('fcurve src',src,'total',sum(paths.values()),'constraint paths',{p:n for p,n in paths.items() if 'constraint' in p.lower()})
print('path heads',dict(sorted(Counter(p.split('[')[0].split('.')[0] for p in paths.elements()).items())))
print('obj keys sample',sorted(objs[0].keys()))
print('drivers/nla keys',sum('drivers' in o for o in objs),sum('nla' in o for o in objs))
d3=json.load(open('unit3-build/dump/dump-v9.json')); o3=d3['objects']
cons=[(o['name'],o['type'],c) for o in o3 for c in (o.get('constraints') or [])]
print('u3 objects',len(o3),'constraints',len(cons)); [print(' u3con',c) for c in cons]
