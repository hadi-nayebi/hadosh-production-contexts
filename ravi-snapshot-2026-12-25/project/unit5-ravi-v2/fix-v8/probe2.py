import bpy, json
from mathutils import Vector
sc = bpy.context.scene
names = ['Shaft | canoe', 'Head | canoe', 'Glow run | canoe', 'Nucleus | canoe', 'Pin | canoe', 'Arrow base | canoe',
         'Common grid', 'Origin grid', 'Camera • continuous']
for o in bpy.data.objects:
    if o.name.split(' |')[0] in ('Distant', 'Foot', 'Keystone', 'Lift', 'Projection', 'Tag', 'Root') or o.name.startswith('Arc') and len(names) < 14 or o.name.startswith('Dash') and len(names) < 16 or 'Memory' in ''.join(c.name for c in o.users_collection) or o.name.startswith('Axis pill') or o.name.startswith('Axis size + 0'):
        names.append(o.name)
out = {}
w = sc.world
out['world'] = [(n.type, [tuple(i.default_value)[:4] if hasattr(i, 'default_value') and hasattr(i.default_value, '__len__') else None for i in n.inputs][:2]) for n in w.node_tree.nodes] if w and w.use_nodes else str(w.color if w else None)
out['lights'] = [o.name for o in bpy.data.objects if o.type == 'LIGHT']
out['engine'] = sc.render.engine
for n in names:
    o = bpy.data.objects.get(n)
    if not o: continue
    d = dict(type=o.type, parent=o.parent.name if o.parent else None, coll=[c.name for c in o.users_collection])
    ad = o.animation_data
    if ad and ad.action:
        d['keys'] = {fc.data_path + str(fc.array_index): [len(fc.keyframe_points), fc.keyframe_points[0].co[0], fc.keyframe_points[-1].co[0]] for fc in ad.action.fcurves if fc.data_path in ('location', 'rotation_quaternion', 'scale', 'rotation_euler')}
    if o.type == 'MESH':
        vs = [v.co for v in o.data.vertices]
        if vs:
            d['nverts'] = len(vs)
            d['bbox'] = [[round(min(v[i] for v in vs), 4) for i in range(3)], [round(max(v[i] for v in vs), 4) for i in range(3)]]
        d['mods'] = [m.type for m in o.modifiers]
        d['shapekeys'] = bool(o.data.shape_keys)
    d['fr'] = {}
    out[n] = d
for f in (1, 186, 441, 900, 1101, 1500, 1800, 2500, 3236):
    sc.frame_set(f)
    for n in list(out):
        o = bpy.data.objects.get(n)
        if not o or not isinstance(out[n], dict): continue
        m = o.matrix_world
        out[n]['fr'][f] = dict(t=[round(x, 4) for x in m.translation], z=[round(x, 3) for x in m.col[2].xyz.normalized()], s=[round(x, 4) for x in m.to_scale()])
import time; print('done', time.time())
json.dump(out, open('/tmp/u5/probe2.json', 'w'), indent=1)
