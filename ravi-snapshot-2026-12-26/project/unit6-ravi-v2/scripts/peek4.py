import bpy, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
s = bpy.context.scene; cam = s.camera
ASC = 0.5332858562469482
def px(p):
    c = w2c(s, cam, p); return Vector((c.x * 1280, (1 - c.y) * 720))
def asc(o, f):
    s.frame_set(f); bpy.context.view_layer.update(); m = o.matrix_world
    up = m.to_3x3() @ Vector((0, 1, 0))
    return round((px(m.translation + up * 1e-3) - px(m.translation)).length / 1e-3 * o.data.size * ASC, 2), [round(v, 3) for v in cam.matrix_world.translation], [round(v, 3) for v in m.translation]
a = sys.argv[sys.argv.index('--') + 1:]
for spec in a:
    n, f = spec.rsplit(':', 1); print('PEEK4', n, f, asc(bpy.data.objects[n], int(f)))
