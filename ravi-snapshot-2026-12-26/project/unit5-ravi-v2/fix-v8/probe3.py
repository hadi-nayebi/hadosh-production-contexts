import bpy, json, sys, math
from mathutils import Vector
sc = bpy.context.scene
O = Vector((3.7927, 2.2242, 1.0270))
rep = {}
for coll in ('Grammar dashes', 'Grammar landed axes', '08  /  Mean • 13 boat vectors', '09  /  Fleet in passage'):
    c = bpy.data.collections.get(coll)
    rep[coll] = [o.name for o in c.objects][:60] if c else None
# segment alpha profile of one grid line
seg = bpy.data.objects.get('Origin grid | line Px | seg 1')
fc = [f for f in seg.animation_data.action.fcurves if f.data_path == 'color' and f.array_index == 3][0]
rep['seg_keys'] = [(round(k.co[0]), round(k.co[1], 4)) for k in fc.keyframe_points]
rep['seg_alpha_frames'] = {f: round(fc.evaluate(f), 4) for f in (186, 200, 250, 290, 300, 320, 334, 400, 748, 760, 800, 1744, 1800, 2000, 2019, 3092, 3200, 3236)}
# arc segment geometry at f1800
arcs = sorted([o for o in bpy.data.objects if o.name.startswith('Arc | canoe')], key=lambda o: int(o.name.rsplit(' ', 1)[1]))
sc.frame_set(1800)
rep['arc'] = []
for o in arcs:
    m = o.matrix_world
    rep['arc'].append([o.name, [round(x, 4) for x in m.translation],
                       [round(x, 4) for x in (m.translation + m.col[2].xyz)],
                       [round(x, 4) for x in m.to_scale()], round(o.color[3], 3)])
for f in (1700, 1750, 1850, 2000, 2200, 3236):
    sc.frame_set(f)
    rep['arc_scale_%d' % f] = [round(o.matrix_world.to_scale().z, 5) for o in arcs]
    rep['arc_col_%d' % f] = [round(o.color[3], 3) for o in arcs]
# dash geometry
dashes = sorted([o for o in bpy.data.objects if o.name.startswith('Dash | canoe')], key=lambda o: o.name)
for f in (1800, 3236, 1101):
    sc.frame_set(f)
    rep['dash_%d' % f] = [[o.name, [round(x, 4) for x in o.matrix_world.translation],
                           [round(x, 4) for x in o.matrix_world.to_scale()], round(o.color[3], 3)] for o in dashes]
# axis ticks: which space, alpha keys
ax = [o for o in bpy.data.objects if o.name.startswith('Axis ') and 'pill' not in o.name and 'word' not in o.name]
rep['axis_count'] = len(ax)
sc.frame_set(441)
rep['axis441'] = [[o.name, [round(x, 3) for x in o.matrix_world.translation], round(o.color[3], 3)] for o in ax[:8]]
rep['axis_alpha'] = {o.name: round(o.color[3], 3) for o in ax[:4]}
# hearth + shaft tail positions key frames
for n in ('Distant | hearth', 'Shaft | canoe', 'Head | canoe', 'Pin | canoe'):
    o = bpy.data.objects[n]; rep[n] = {}
    for f in (186, 441, 748, 880, 990, 1101, 1354, 1612, 1745, 1800, 2019, 2972, 3075, 3236):
        sc.frame_set(f)
        rep[n][f] = [[round(x, 4) for x in o.matrix_world.translation], round(o.matrix_world.to_scale().z, 5), round(o.color[3], 3)]
json.dump(rep, open('/tmp/u5/probe3.json', 'w'), indent=1)
print('probe3 done')
