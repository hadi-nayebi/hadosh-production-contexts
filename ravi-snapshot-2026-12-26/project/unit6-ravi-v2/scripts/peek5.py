import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
s = bpy.context.scene; cam = s.camera
def px(p):
    c = w2c(s, cam, p); return Vector((c.x * 1280, (1 - c.y) * 720))
s.frame_set(1100); bpy.context.view_layer.update()
o = bpy.data.objects['Follow houseboat']
m = o.matrix_world; up = m.to_3x3() @ Vector((0, 1, 0))
print('PEEK5 scale', list(o.scale), 'up', list(up), 'uplen', up.length, 'loc', list(m.translation))
for eps in (1e-3, 1e-2, 0.1, 1.0):
    print('PEEK5 eps', eps, (px(m.translation + up * eps) - px(m.translation)).length / eps)
cu = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
print('PEEK5 camup ppu', (px(m.translation + cu * 0.01) - px(m.translation)).length / 0.01)
# bbox height in px
dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
pts = [px(ev.matrix_world @ v.co) for v in me.vertices]; ev.to_mesh_clear()
print('PEEK5 bbox', min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))
