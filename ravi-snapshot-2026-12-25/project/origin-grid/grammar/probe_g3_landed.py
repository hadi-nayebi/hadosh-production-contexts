import bpy, json
sc = bpy.context.scene
out = {}
out['data_landed'] = [(o.name, [c.name for c in o.users_collection], o.users) for o in bpy.data.objects if o.name.startswith('Landed axis')][:6]
out['n_data_landed'] = sum(1 for o in bpy.data.objects if o.name.startswith('Landed axis'))
out['data_dash'] = sum(1 for o in bpy.data.objects if o.name.startswith(('Dash |', 'Glow run')))
out['data_grid'] = sum(1 for o in bpy.data.objects if o.name.startswith(('Origin grid', 'Common grid')))
out['colls'] = [c.name for c in bpy.data.collections if 'Grammar' in c.name or 'grid' in c.name.lower()]
for n in ('Axis size + 0', 'Axis history + 0', 'Axis speed + 0'):
    o = sc.objects[n]
    bb = [tuple(round(v, 6) for v in c) for c in o.bound_box]
    out[n] = dict(type=o.type, data=o.data.name, parent=o.parent.name if o.parent else None, rot=o.rotation_mode,
                  bb_min=[min(c[i] for c in bb) for i in range(3)], bb_max=[max(c[i] for c in bb) for i in range(3)],
                  keyed=sorted({fc.data_path for fc in o.animation_data.action.fcurves}) if o.animation_data and o.animation_data.action else [],
                  delta=[list(o.delta_location), list(o.delta_rotation_quaternion), list(o.delta_scale)])
print('PROBE2', json.dumps(out, default=str))
