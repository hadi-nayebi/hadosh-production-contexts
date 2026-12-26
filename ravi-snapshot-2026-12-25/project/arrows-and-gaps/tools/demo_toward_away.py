# Adds two kit arrow_3d arrows to a COPY of a Unit 5 scene at one frame: one pointing toward
# the camera, one pointing away, same world thickness. Proof for the 3D standard.
# blender -b <u5 copy> -P demo_toward_away.py -- frame out.blend
import bpy, sys, os
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import arrows
from mathutils import Vector
mode, f, out = sys.argv[-3], int(sys.argv[-2]), sys.argv[-1]   # mode: old | new
s = bpy.context.scene; s.frame_set(f)
cam = s.camera; m = cam.matrix_world
C = m.translation.copy(); B = (m.to_3x3() @ Vector((0, 0, 1))).normalized()
X = (m.to_3x3() @ Vector((1, 0, 0))).normalized(); Y = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
F = s.render.resolution_x * cam.data.lens / cam.data.sensor_width
# depth of the cluster centre (median head apex)
heads = [o for o in bpy.data.objects if o.name.startswith('Head |') and o.scale.z > 1e-6]
d0 = sorted((C - o.location).dot(B) for o in heads)[len(heads) // 2]
mat = bpy.data.materials['Glass • object emission']
r = 1.6 * d0 / F                       # ~3.2 px shaft at the cluster's depth
def P(x, y, d): return C - B * d + X * (x * d / F) + Y * (y * d / F)
specs = [('Demo toward', P(-560, -60, d0 * 1.35), P(-150, -260, d0 * 0.80), (0.55, 0.95, 0.85, 1)),
         ('Demo away',   P(-560, 60, d0 * 0.80), P(-150, 260, d0 * 1.35), (1.0, 0.75, 0.45, 1))]
for name, a, b, col in specs:
    if mode == 'old':
        # the film's current rule: thickness fixed in SCREEN pixels at the tip (pix=depth/F)
        # and the old head proportions (length 5.7x, base 3.9x the shaft, Unit 5 measured)
        rt = 1.6 * (C - b).dot(B) / F
        root = arrows.arrow_3d(name, a, b, rt, mat, head=(5.7 * 2 * rt, 3.9 * 2 * rt))
    else:
        root = arrows.arrow_3d(name, a, b, r, mat)
    for o in [root] + list(root.children_recursive):
        o.color = col; o['flat'] = False; o['bloom'] = 0.4
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
print('DEMO ok r=%.5f d0=%.3f' % (r, d0))
