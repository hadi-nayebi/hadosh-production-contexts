"""Proof: with the declared spec change applied in memory, L2-style
linking makes B021 paper objects editable overrides exactly once,
and shows whether fake-user arrow materials reach the shot."""
import json, os, sys
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,'kit'))
import bpy, asset_place
assets=json.load(open('unit3-build/spec/assets.json'))
g=assets['groups']['u3_props:B021 | paper']
g['animated']=list(g['members'])
assets['animated_root']['groups'].append('u3_props:B021 | paper')
lib=os.path.join(ROOT,assets['library']); sc=bpy.context.scene
root=asset_place.link_collection(lib,assets['animated_root']['collection'])
ov=root.override_hierarchy_create(sc,bpy.context.view_layer,do_fully_editable=True)
for name,v in assets['groups'].items():
    if v['animated']: continue
    coll=asset_place.link_collection(lib,v['collection'])
    if coll.name not in sc.collection.children: sc.collection.children.link(coll)
bpy.context.view_layer.update()
from collections import Counter
names=Counter(o.name for o in bpy.data.objects)
paper=g['members']
print('paper counts',{n:names[n] for n in paper})
for n in paper:
    ob=bpy.data.objects[n]
    print(n,'library',bool(ob.library),'override',bool(ob.override_library),'sz_fade',ob.get('sz_fade'))
fill=json.load(open('work/arrow-layer-2/material-fill-v6.json'))
want=set()
for sec in ('map_arrows','history_axis'):
    for v in fill[sec].values():
        for k in ('shaft','head'):
            x=v[k]; want.update(x if isinstance(x,list) else [x])
for v in fill['leaders'].values(): want.update(v['material'])
have={m.name for m in bpy.data.materials}
print('fill materials in shot',len(want&have),'of',len(want),'missing',sorted(want-have))
editable=[o for o in bpy.data.objects if o.library is None]
from collections import Counter as C
ec=C(o.name for o in editable)
print('paper editable counts',{n:ec[n] for n in paper})
assert all(ec[n]==1 for n in paper)
assert all(bpy.data.objects[n].override_library is not None for n in paper)
print('SMOKE PAPER OVERRIDE OK')
