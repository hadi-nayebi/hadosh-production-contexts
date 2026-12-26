import bpy, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera
def ppu_up(o):
    p = o.matrix_world.translation
    up = (o.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    a = w2c(sc, cam, p); b = w2c(sc, cam, p+up*0.01)
    return ((Vector(((b.x-a.x)*1280, (b.y-a.y)*720))).length)*100
def em_px(o): return ppu_up(o)*o.matrix_world.to_scale().y*o.data.size
inks = [o for o in bpy.data.objects if o.type == 'FONT' and '1600' in o.data.body]
res = {'inks': [(o.name, o.parent.name if o.parent else None) for o in inks]}
for f in range(1, sc.frame_end+1, 5):
    sc.frame_set(f)
    row = []
    for o in inks:
        v = w2c(sc, cam, o.matrix_world.translation)
        vis = 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0 and o.matrix_world.to_scale().y > 1e-3
        row.append(round(em_px(o), 1) if vis else 0)
    if any(row): res[f] = row
json.dump(res, open(sys.argv[-1], 'w'))
