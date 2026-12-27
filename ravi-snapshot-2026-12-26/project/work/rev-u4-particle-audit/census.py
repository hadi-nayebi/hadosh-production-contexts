import json, re, sys
sys.path.insert(0, 'work/u4-particle-audit')
from audit import judge, classify, OBJECT_KINDS
from collections import Counter
for label, path in [('u4','unit4-build/dump/dump-v3.json'),('u3','unit3-build/dump/dump-v9.json')]:
    d=json.load(open(path)); objs=d['objects']
    kinds=Counter(o.get('type') for o in objs)
    mods=Counter(m[0] for o in objs for m in (o.get('modifiers') or []))
    print(label,'objects',len(objs),'kinds',dict(sorted(kinds.items(),key=lambda x:str(x[0]))),
          'count_outside',sum(n for k,n in kinds.items() if k not in OBJECT_KINDS))
    print(label,'modifiers',dict(mods),'particle_system_modifiers',mods['PARTICLE_SYSTEM'])
    print(label,'objects_with_particle_systems_key',sum('particle_systems' in o for o in objs))
# broader synonym census over all four u4 dump files
pat=re.compile(r'particle|emitter|psys|hair|point_?cache|physics',re.I)
hits=Counter()
def walk(x):
    if isinstance(x,dict):
        for k,v in x.items():
            if isinstance(k,str) and pat.search(k): hits[k]+=1
            walk(v)
    elif isinstance(x,list):
        for v in x: walk(v)
for f in ['dump-v3.json','geom-v3.json','sdna-v3.json','extras-v3.json']:
    walk(json.load(open('unit4-build/dump/'+f)))
print('broad_synonym_keys',dict(hits),'count_outside',sum(hits.values()))
src=open('unit1-inventory/inv_method/dump_build.py').read()
print('extractor particle_systems reads',src.count('particle_systems'),'particle reads',src.count('particle'))
base=dict(owner='Plant',owner_kind='MESH',system='Dust',settings='Dust settings',
 settings_type='EMITTER',count=1000,seed=0,frame_start=1.0,frame_end=200.0,
 lifetime=50.0,physics_type='NEWTON',render_type='HALO')
plants=[('huge count',dict(count=10**12)),('padded settings',dict(settings=' Dust settings')),
 ('start equals end',dict(frame_start=200.0)),('lifetime exactly floor',dict(lifetime=1.0)),
 ('system list shape',dict(system=['Dust'])),('padded physics',dict(physics_type=' NEWTON')),
 ('tuple type',dict(settings_type=('EMITTER',))),('duplicate siblings omitted',dict()),
 ('blank owner',dict(owner='')),('case-variant system sibling',dict())]
for label,over in plants:
    rec=dict(base,**over)
    sib=None if 'omitted' in label else (['Dust','dust'] if 'case-variant' in label else ['Dust'])
    print('plant',label,'class',classify(rec),'verdict',judge(rec,sib))
