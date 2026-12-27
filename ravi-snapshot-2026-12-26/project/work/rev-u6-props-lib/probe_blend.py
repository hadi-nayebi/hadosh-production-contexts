import bpy, json, os, math
ROOT='/home/hatch/workspace/projects/section-zero-blender'
A=json.load(open(ROOT+'/unit6-build/spec/assets.json'))
lay=json.load(open(ROOT+'/unit6-build/spec/layout.json'))['objects']
keep={n for v in A['groups'].values() for n in v['members']}
bad=[]
objs={o.name:o for o in bpy.data.objects}
if set(objs)!=keep: bad.append(f'objects differ {sorted(set(objs)^keep)[:8]}')
if any(o.library for o in objs.values()): bad.append('linked objects')
acts=[a.name for a in bpy.data.actions]; 
if acts: bad.append(f'actions {acts[:8]}')
libs=[l.filepath for l in bpy.data.libraries]
if libs: bad.append(f'libraries {libs}')
mats=[m.name for m in bpy.data.materials]
exp_mats=sorted({m for r in lay.values() for m in r['materials'] if m})
if sorted(mats)!=exp_mats: bad.append(f'materials {mats} != layout {exp_mats}')
colls={c.name:c for c in bpy.data.collections}
exp_colls={A['animated_root']['collection']} | {v['collection'] for v in A['groups'].values()}
if set(colls)!=exp_colls: bad.append(f'collections differ {sorted(set(colls)^exp_colls)}')
root=colls.get(A['animated_root']['collection'])
if root:
    child={c.name for c in root.children}
    exp_child={A['groups'][g]['collection'] for g in A['animated_root']['groups']}
    if child!=exp_child: bad.append(f'root children differ {sorted(child^exp_child)}')
    if {o.name for o in root.all_objects}!=keep: bad.append('root all_objects != keep')
    if len(root.all_objects)!=len(keep): bad.append(f'root dup objects {len(root.all_objects)}')
for g,v in A['groups'].items():
    c=colls.get(v['collection'])
    if c and {o.name for o in c.objects}!=set(v['members']): bad.append(f"group {g} members differ")
    if c and len(c.objects)!=len(v['members']): bad.append(f"group {g} dup")
def close(a,b,tol=2e-6): return len(a)==len(b) and all(abs(x-y)<=tol for x,y in zip(a,b))
rest_bad=0; anim=[]; cons=[]; mods=[]
for n,r in lay.items():
    o=objs.get(n)
    if not o: continue
    checks=[('type',o.type==r['type']),('parent',o.parent is None),
      ('loc',close(list(o.location),r['loc'])),('scale',close(list(o.scale),r['scale'])),
      ('color',close(list(o.color),r['color'],2e-6)),
      ('hide_render',o.hide_render==bool(r['hide_render'])),
      ('hide_viewport',o.hide_viewport==bool(r['hide_viewport'])),
      ('rot_mode',o.rotation_mode==r['rot_mode'])]
    if r['rot_mode']=='QUATERNION' and 'rot_quaternion' in r:
        q=list(o.rotation_quaternion); checks.append(('quat',close(q,r['rot_quaternion']) or close(q,[-x for x in r['rot_quaternion']])))
    elif 'rot_euler' in r: checks.append(('euler',close(list(o.rotation_euler),r['rot_euler'],2e-5)))
    slot=[s.material.name if s.material else None for s in o.material_slots]
    # layout materials may list per-slot; compare filtered
    if [m for m in r['materials'] if m] and slot!=r['materials']: checks.append(('materials',False))
    for k,ok in checks:
        if not ok: rest_bad+=1; bad.append(f'rest {n} {k}')
    if o.animation_data and (o.animation_data.action or o.animation_data.nla_tracks): anim.append(n)
    if o.data is not None and getattr(o.data,'animation_data',None) and o.data.animation_data.action: anim.append(n+':data')
    if o.constraints: cons.append((n,[c.type for c in o.constraints]))
    if o.modifiers: mods.append((n,[m.type for m in o.modifiers]))
for m in bpy.data.materials:
    if m.animation_data and m.animation_data.action: anim.append('mat:'+m.name)
    if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action: anim.append('nodetree:'+m.name)
fonts=[(f.name,f.filepath,bool(f.packed_file)) for f in bpy.data.fonts]
for name,fp,packed in fonts:
    if fp!='<builtin>' and not packed: bad.append(f'font not packed/builtin {name} {fp}')
print('PROBE objects',len(objs),'collections',len(colls),'materials',mats,'actions',len(acts),'libraries',len(libs))
print('PROBE fonts',fonts)
print('PROBE rest_bad',rest_bad,'animdata',anim[:8],len(anim),'constraints',cons[:8],len(cons),'modifiers',mods[:8],len(mods))
print('PROBE root_children',len(root.children) if root else None,'root_objects',len(root.all_objects) if root else None)
if bad:
    print('PROBE FAIL'); [print(' -',b) for b in bad[:40]]; raise SystemExit(1)
print('PROBE PASS')
