# angle of the camera above each grid plane, per frame (Unit 5). prints elev deg (90 = looking straight down at the plane)
import sys, math, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector
import grid_prep as gp
import u5geom as g
sc = bpy.context.scene
hearth = sc.objects['Distant | hearth']
ctr = lambda o: sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
n = Vector(g.AX[2]).normalized()
out = {}
for f in list(range(470, 500, 8)) + list(range(700, 880, 20)) + list(range(1650, 1800, 25)) + list(range(2840, 3096, 8)):
    sc.frame_set(f)
    cam = sc.camera.matrix_world.translation
    p, d = g.fork_from_hearth(cam, ctr(hearth))
    v = (Vector(cam) - Vector(p)).normalized()
    el = math.degrees(math.asin(max(-1, min(1, abs(v.dot(n))))))
    out[f] = round(el, 1)
print('ELEV', json.dumps(out))
