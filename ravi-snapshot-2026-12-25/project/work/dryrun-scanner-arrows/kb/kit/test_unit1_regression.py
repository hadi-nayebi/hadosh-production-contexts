"""Proves kit/motion.py IS Unit 1's motion: run on Unit 1 FINAL and compare with its baked F-curves.
blender -b unit1-final/Atelier-Ravi-FINAL.blend -P kit/test_unit1_regression.py -- out.json"""
import bpy, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as M
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
res = {}
for n in ('B001 | Words', 'B001 | Numbers', 'B002 | English', 'B003 | First numbers'):
    o = bpy.data.objects[n]
    L, C = int(o['launch_frame']), int(o['contact_frames'][0]); T = C - L
    W = []
    for f in range(L, C + 20):
        sc.frame_set(f); W.append(o.matrix_world.translation.copy())
    O, B = W[0], W[T]
    mid = T // 2
    g = 2 * (W[mid].z - O.lerp(B, mid / T).z) / (mid * (T - mid))
    pts = M.arc_points(O, B, T, Vector((0, 0, 1)), g)
    err_f = max((p - w).length for p, w in zip(pts, W[:T + 1]))
    hb = M.bounce_heights(float(o['gravity_per_frame']))
    err_b = max(abs((B.z + h) - w.z) for h, w in zip(hb, W[T:T + 20]))
    sc.frame_set(C)
    def proj(p, i):
        v = w2c(sc, sc.camera, p); return (v.x * 1280, (1 - v.y) * 720)
    fits = lambda pix, pts: all(20 < x < 1260 and y > 30 for x, y in pix)
    sol = M.solve_arc(O, B, T, Vector((0, 0, 1)), proj, g0=float(o['gravity_per_frame']), g_step=.0025, fits=fits)
    res[n] = dict(T=T, flight_g=round(g, 5), kit_solved_g=round(sol['g'], 5), kit_rise_px=round(sol['rise_px'], 1),
                  max_flight_err=err_f, max_bounce_err=err_b, contact_frames=list(o['contact_frames']),
                  kit_contacts=M.contact_frames(C), ok=err_f < 1e-4 and err_b < 1e-4 and abs(sol['g'] - g) < 1e-6
                  and list(o['contact_frames']) == M.contact_frames(C))
json.dump(res, open(out, 'w'), indent=1)
print('REGRESSION', 'ALL OK' if all(v['ok'] for v in res.values()) else 'MISMATCH', json.dumps(res))
