import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
s = bpy.context.scene; cam = s.camera; W, H = 1280, 720
ASC = 0.5332858562469482
def px(p):
    c = w2c(s, cam, p); return Vector((c.x * W, (1 - c.y) * H))
def asc(o, f):
    s.frame_set(f); bpy.context.view_layer.update(); m = o.matrix_world; up = m.to_3x3() @ Vector((0, 1, 0))
    return round((px(m.translation + up * 1e-3) - px(m.translation)).length / 1e-3 * o.data.size * ASC, 1)
for n, fs in [('Destination', [1400, 1500, 1600, 1700, 1830, 1950, 2050]),
              ('Use 0', [1310, 1330]), ('Use 1', [1310, 1330]), ('Use 2', [1310, 1330]), ('Use 3', [1310, 1330]),
              ('Follow houseboat', [1000, 1100, 1250]), ('Follow cutter', [1000, 1100, 1250]),
              ('ID houseboat', [120, 300]), ('ID cutter', [120, 300]), ('Voyage', [1250, 1310])]:
    o = bpy.data.objects[n]; print('PEEK', n, [(f, asc(o, f)) for f in fs])
