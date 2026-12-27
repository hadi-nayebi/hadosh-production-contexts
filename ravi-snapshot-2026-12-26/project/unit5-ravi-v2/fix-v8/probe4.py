import bpy, json
from mathutils import Vector
sc = bpy.context.scene
O = Vector((3.7927, 2.2242, 1.0270)); FAR = Vector((3.7926, 3.2373, 0.8848))
cam = sc.camera
names = [o.name for o in bpy.data.objects if o.name.startswith(('Axis pill', 'Axis word', 'Tag |'))]
data = {'cam': {}, 'obj': {n: {} for n in names}, 'axis': {}, 'grid': {}, 'hearth_scale': {}, 'shafts': {}}
ax = [o for o in bpy.data.objects if o.name.startswith(('Axis size', 'Axis history', 'Axis speed'))]
GR = {g: [o for o in bpy.data.objects if o.name.startswith(g + ' | line') and ' | seg ' in o.name] for g in ('Origin grid','Common grid')}
for f in range(1, 3237):
    sc.frame_set(f)
    m = cam.matrix_world
    data['cam'][f] = [[round(x, 5) for x in m.translation], [round(x, 5) for x in m.to_quaternion()]]
    for n in names:
        o = bpy.data.objects[n]; mm = o.matrix_world
        data['obj'][n][f] = [[round(x, 4) for x in mm.translation], [round(x, 3) for x in mm.to_scale()], round(o.color[3], 3)]
    data['axis'][f] = round(max(o.color[3] for o in ax), 3)
    for g in ('Origin grid', 'Common grid'):
        segs = GR[g]
        vals = sorted(o.color[3] for o in segs)
        data['grid'].setdefault(g, {})[f] = [round(vals[len(vals) // 2], 4), round(max(vals), 4), len(segs)]
    h = bpy.data.objects['Distant | hearth']
    data['hearth_scale'][f] = [round(h.matrix_world.to_scale().x, 5), [round(x, 4) for x in h.matrix_world.translation]]
json.dump(data, open('/tmp/u5/frames.json', 'w'))
print('frames dumped')
