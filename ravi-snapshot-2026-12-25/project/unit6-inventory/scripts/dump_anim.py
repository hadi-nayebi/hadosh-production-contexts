"""Dump every animated property in the Unit 3 scene with per-frame change intervals.
Run: blender -b Atelier.blend --python-exit-code 1 -P dump_anim.py -- OUT.json
"""
import bpy, sys, json
out = sys.argv[sys.argv.index('--')+1]
sc = bpy.context.scene
F0, F1 = 1, bpy.context.scene.frame_end

owners = []  # (kind, name, id_block)
for o in bpy.data.objects: owners.append(('object', o.name, o))
for m in bpy.data.materials:
    owners.append(('material', m.name, m))
    if m.node_tree: owners.append(('material_nodes', m.name, m.node_tree))
for c in bpy.data.curves: owners.append(('curve_data', c.name, c))
for k in bpy.data.shape_keys: owners.append(('shape_keys', k.user.name if k.user else k.name, k))
for w in bpy.data.worlds:
    owners.append(('world', w.name, w))
    if w.node_tree: owners.append(('world_nodes', w.name, w.node_tree))
for c in bpy.data.cameras: owners.append(('camera_data', c.name, c))
for l in bpy.data.lights: owners.append(('light_data', l.name, l))
for s in bpy.data.scenes: owners.append(('scene', s.name, s))
for t in bpy.data.node_groups: owners.append(('node_group', t.name, t))

# users of curve data / materials -> objects
users = {}
for o in bpy.data.objects:
    if o.data is not None:
        users.setdefault(('data', o.data.name), []).append(o.name)
    for slot in o.material_slots:
        if slot.material: users.setdefault(('mat', slot.material.name), []).append(o.name)

def parents(o):
    chain = []
    p = o.parent
    while p: chain.append(p.name); p = p.parent
    return chain

res = {'fcurves': [], 'drivers': [], 'nla': [], 'extras': {}}
for kind, name, idb in owners:
    ad = getattr(idb, 'animation_data', None)
    if not ad: continue
    if ad.drivers:
        for d in ad.drivers: res['drivers'].append([kind, name, d.data_path, d.array_index])
    if ad.nla_tracks:
        for t in ad.nla_tracks:
            res['nla'].append([kind, name, t.name, [s.name for s in t.strips]])
    act = ad.action
    if not act: continue
    for fc in act.fcurves:
        vals = [fc.evaluate(f) for f in range(F0, F1+1)]
        # change intervals: frames f where value(f) != value(f-1)
        changes = [F0+i for i in range(1, len(vals)) if abs(vals[i]-vals[i-1]) > 1e-6]
        intervals = []
        for f in changes:
            if intervals and f - intervals[-1][1] <= 1: intervals[-1][1] = f
            else: intervals.append([f-1, f])  # motion from f-1 to f
        kp = [p.co[0] for p in fc.keyframe_points]
        obj_names = []
        if kind == 'object': obj_names = [name]
        elif kind == 'curve_data': obj_names = users.get(('data', name), [])
        elif kind in ('material', 'material_nodes'): obj_names = users.get(('mat', name), [])
        elif kind == 'shape_keys': obj_names = [name]
        par = []
        if obj_names and obj_names[0] in bpy.data.objects:
            par = parents(bpy.data.objects[obj_names[0]])
        res['fcurves'].append(dict(kind=kind, owner=name, action=act.name, path=fc.data_path,
            index=fc.array_index, keys=[min(kp), max(kp)] if kp else None, nkeys=len(kp),
            intervals=intervals, v_first=vals[0], v_last=vals[-1], vmin=min(vals), vmax=max(vals),
            objects=obj_names[:8], n_objects=len(obj_names), parents=par))

res['extras']['frame_range'] = [sc.frame_start, sc.frame_end]
res['extras']['camera'] = sc.camera.name if sc.camera else None
res['extras']['use_nodes_compositor'] = sc.use_nodes
res['extras']['sequencer_strips'] = [ (s.name, s.type, s.frame_final_start, s.frame_final_end) for s in (sc.sequence_editor.sequences_all if sc.sequence_editor else [])]
res['extras']['handlers'] = {k: len(getattr(bpy.app.handlers, k)) for k in ('frame_change_pre','frame_change_post','render_pre')}
res['extras']['particles'] = [p.name for p in bpy.data.particles]
res['extras']['markers'] = [(m.name, m.frame) for m in sc.timeline_markers]
res['extras']['modifiers_animated'] = []
res['extras']['camera_dof'] = bool(sc.camera and sc.camera.data.dof.use_dof)
res['extras']['motion_blur'] = sc.render.use_motion_blur
res['extras']['scenes'] = [s.name for s in bpy.data.scenes]
res['extras']['geo_nodes'] = [ (o.name, m.name) for o in bpy.data.objects for m in o.modifiers if m.type=='NODES']
res['extras']['all_modifier_types'] = sorted({m.type for o in bpy.data.objects for m in o.modifiers})
json.dump(res, open(out, 'w'), indent=1)
print('FCURVES', len(res['fcurves']), 'DRIVERS', len(res['drivers']), 'NLA', len(res['nla']))
