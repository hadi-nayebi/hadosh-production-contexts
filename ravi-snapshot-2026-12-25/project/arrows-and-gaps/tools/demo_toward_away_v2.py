# b1 v2 (Dec 23, 2026 ~15:20): rebuild the two demo arrows in a COPY of the Unit 5 demo scene with
# the kit's view rules (head length fitted on screen, darker base cap when pointing away, glow
# eased when pointing at the camera) and render the one proof frame. Nothing is saved.
# blender -b -t 2 work/u5-demo.blend -P demo_toward_away_v2.py -- <light parent> <out png> <frame>
import bpy, sys, os
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import arrows
from mathutils import Vector
a_ = sys.argv[sys.argv.index('--') + 1:]
light_parent, out, f = a_[0], a_[1], int(a_[2])
s = bpy.context.scene; s.frame_set(f)
for o in [o for o in bpy.data.objects if 'Demo ' in o.name]:
    bpy.data.objects.remove(o, do_unlink=True)
cam = s.camera; m = cam.matrix_world
C = m.translation.copy(); B = (m.to_3x3() @ Vector((0, 0, 1))).normalized()
X = (m.to_3x3() @ Vector((1, 0, 0))).normalized(); Y = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
F = s.render.resolution_x * cam.data.lens / cam.data.sensor_width
heads = [o for o in bpy.data.objects if o.name.startswith('Head |') and o.scale.z > 1e-6]
d0 = sorted((C - o.location).dot(B) for o in heads)[len(heads) // 2]
mat = bpy.data.materials['Glass • object emission']
r = 1.6 * d0 / F
def P(x, y, d): return C - B * d + X * (x * d / F) + Y * (y * d / F)
specs = [('Demo toward', P(-560, -60, d0 * 1.35), P(-150, -260, d0 * 0.80), (0.55, 0.95, 0.85, 1)),
         ('Demo away',   P(-560, 60, d0 * 0.80), P(-150, 260, d0 * 1.35), (1.0, 0.75, 0.45, 1))]
track = arrows.CameraTrack(s, [f])
for name, a, b, col in specs:
    root = arrows.arrow_3d(name, a, b, r, mat, view=track, frame=f)
    face = arrows.facing(track, f, b, b - a)
    bl = arrows.capped_bloom(0.4, face)
    for o in [root] + list(root.children_recursive):
        o.color = col; o['flat'] = False; o['bloom'] = bl
    print('DEMO2 %s facing=%.3f bloom=%.2f fit=%s cap=%s' % (name, face, bl, root.get('arrow_view_fit'),
          any(c.get('arrow_base_cap') for c in root.children_recursive)), flush=True)
bpy.context.view_layer.update()
sys.path.insert(0, light_parent); import light
rr = light.Renderer(s)
try:
    s.frame_set(f); rr.render(out)
finally:
    rr.close()
print('RENDERED', out)
