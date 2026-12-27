"""Kit self-test on an EMPTY scene (no render). Run:
blender -b --factory-startup -t 1 --python-exit-code 1 -P kit/selftest.py
Prints expected values and exits non-zero on any failure."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import motion as M, style, render_preset, origins, exits, timing, audio, encode, qa

ok = True
def chk(name, cond, detail=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, detail, flush=True)

# arc: true ballistic, lands exactly, constant sideways speed and constant gravity
L, B, T, g = Vector((0, 0, 0)), Vector((3, 1, 0.5)), M.FLIGHT_FRAMES, 0.004
P = M.arc_points(L, B, T, Vector((0, 0, 1)), g)
d2 = [P[i + 1] - 2 * P[i] + P[i - 1] for i in range(1, T)]
chk('arc lands on target at frame T', (P[-1] - B).length < 1e-9 and (P[0] - L).length < 1e-9)
chk('arc sideways speed constant', max(abs(v.x) + abs(v.y) for v in d2) < 1e-6)
chk('arc gravity constant = -g', max(abs(v.z + g) for v in d2) < 1e-6, 'g %.4f' % g)
apex_i = max(range(T + 1), key=lambda i: P[i].z - (L.lerp(B, i / T)).z)
chk('apex mid-flight above the chord', apex_i == T // 2, 'apex frame %d, lift %.4f' % (apex_i, P[apex_i].z - L.lerp(B, .5).z))
# rise rule on a fake camera (screen y = -z * 400 px)
sol = M.solve_arc(L, B, T, Vector((0, 0, 1)), lambda p, i: (p.x * 100, 360 - p.z * 400))
chk('shared rise rule meets 80 px', sol['met'] and sol['rise_px'] >= 80, 'rise %.1f px, g %.4f' % (sol['rise_px'], sol['g']))
# grow from dot
G = M.grow_profile(T, 8)
steps = [b - a for a, b in zip(G[:8], G[1:9])]
chk('grow: 3% dot at launch', abs(G[0] - .03) < 1e-12, '%.3f' % G[0])
chk('grow: 100% at apex, never above', abs(G[8] - 1) < 1e-12 and max(G) <= 1 + 1e-12)
chk('grow: ease-out (growth slows)', steps == sorted(steps, reverse=True), [round(s, 3) for s in steps])
# bounce
H = M.bounce_heights(.01)
cf = M.contact_frames(100)
peaks = [max(H[a:b + 1]) for a, b in zip(M.contact_frames(0)[:-1], M.contact_frames(0)[1:])]
chk('bounce contacts C,+9,+15,+19', cf == [100, 109, 115, 119], cf)
chk('bounce peaks 10g:4.5g:2g', all(abs(p - k * .01) < 1e-9 for p, k in zip(peaks, (10, 4.5, 2))), [round(p, 4) for p in peaks])
# keyframe a real object on an empty scene
o = bpy.data.objects.new('kit_test', None); bpy.context.scene.collection.objects.link(o)
for i, p in enumerate(P):
    o.location = p; o.keyframe_insert('location', frame=10 + i); o.scale = (G[i],) * 3; o.keyframe_insert('scale', frame=10 + i)
bpy.context.scene.frame_set(10 + 8); chk('object at apex frame is full size', abs(o.scale.x - 1) < 1e-6)
exits.exit_shrink(o, 60)
bpy.context.scene.frame_set(67); mid = o.scale.x; bpy.context.scene.frame_set(74)
chk('shrink exit: 14 frames, half at midpoint, zero at end', abs(mid - .5) < .02 and o.scale.x < 1e-6, 'mid %.3f end %.3f' % (mid, o.scale.x))
# per-asset exits + neighbourhood
plan = exits.ExitPlan()
plan.add('WORDS', 'word', 1, 1058, 'shrink', 'single solid title word, grew from a dot; mirror the entrance')
plan.add('canoe card', 'word', 2, 1100, 'dissolve', 'test row: deliberately mixed to prove the flag fires')
plan.add('tray layer', 'layer', 2, 1700, 'dissolve', 'whole tray layer clears at once for the scene change')
fl = plan.neighbourhood_check(5)
chk('neighbourhood flags word shrink vs dissolve 1.4 s apart', len(fl) == 1 and fl[0]['type'] == 'word', fl)
try:
    plan.add('x', 'word', 2, 2000, 'shrink', ''); chk('exit without reason refused', False)
except ValueError:
    chk('exit without reason refused', True)
# other modules
chk('contrast ink on paper', style.contrast(style.INK, style.PAPER) > 10, '%.1f:1' % style.contrast(style.INK, style.PAPER))
chk('font per kind exists', all(os.path.exists(style.font_path(k)) for k in style.FONTS))
rows = render_preset.apply(bpy.context.scene, threads=1)
chk('render preset applied and checks clean', all(r[1] for r in rows), [r[0] for r in rows if not r[1]])
chk('pause table: question ~1.6 s', abs(timing.target('question') - 1.6) < 1e-9)
W = timing.remap_fn([(100, 13), (200, -5)]); chk('remap moves voice+picture together', (W(50), W(150), W(250)) == (50, 163, 258))
chk('encode preset CRF 15 / AAC 256k', '15' in encode.VIDEO and '256k' in encode.AUDIO)
chk('qa checklist has exits + environment', {'exits', 'environment'} <= {c[0] for c in qa.CHECKLIST})
print('SELFTEST', 'ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
