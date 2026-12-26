import bpy,json,hashlib
sc=bpy.context.scene
prev=None; uniq=[]; same={}
for f in range(81,1122):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    h=hashlib.md5()
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        eo=o.evaluated_get(dg)
        if eo.hide_render: h.update(b'H'+o.name.encode()); continue
        h.update(o.name.encode()); h.update(repr([round(v,6) for r in eo.matrix_world for v in r]).encode())
        if o.type in('LIGHT',): h.update(repr(round(o.data.energy,5)).encode())
    # materials with animation
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action:
            for fc in m.node_tree.animation_data.action.fcurves: h.update(repr(round(fc.evaluate(f),6)).encode())
    for k in ('world',):
        w=sc.world
        if w and w.node_tree and w.node_tree.animation_data and w.node_tree.animation_data.action:
            for fc in w.node_tree.animation_data.action.fcurves: h.update(repr(round(fc.evaluate(f),6)).encode())
    d=h.hexdigest()
    if d!=prev: uniq.append(f)
    else: same[f]=uniq[-1]
    prev=d
print('STATES',len(uniq),'reuse',len(same))
json.dump({'render':uniq,'reuse':same},open('states.json','w'))
