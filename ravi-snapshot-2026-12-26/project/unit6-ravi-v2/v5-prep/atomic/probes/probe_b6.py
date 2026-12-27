import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import b6_u6_heads_world_dir as B, bpy
from mathutils import Vector
sc = bpy.context.scene
for f in (300, 1200, 2346):
    sc.frame_set(f)
    for hn, sn, pn in list(B.families())[:3] + list(B.families())[-2:]:
        if hn not in bpy.data.objects: continue
        h, s, p = (bpy.data.objects[n] for n in (hn, sn, pn))
        hz = h.matrix_world.to_quaternion() @ Vector((0, 0, 1)); sz = s.matrix_world.to_quaternion() @ Vector((0, 0, 1))
        d = (p.matrix_world.translation - s.matrix_world.translation)
        tipdir = (h.matrix_world.translation - s.matrix_world.translation)
        cam = sc.camera.matrix_world.translation; view = (s.matrix_world.translation - cam).normalized()
        print('F', f, hn, 'head^shaft %.1f' % hz.angle(sz), 'head^(pin-start) %.1f' % np.degrees(hz.angle(d)), 'shaft^(pin-start) %.1f' % np.degrees(sz.angle(d)),
              'head^(head-start) %.1f' % np.degrees(hz.angle(tipdir)), '(pin-start)^view %.1f' % np.degrees(d.angle(view)), '|pin-start| %.4f |head-start| %.4f' % (d.length, tipdir.length))
