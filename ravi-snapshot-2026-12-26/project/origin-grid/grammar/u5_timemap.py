# u5_timemap.py — whole-unit monotone time map for Unit 5 (GG3, grid grammar, Dec 24 2026).
# blender -b SRC.blend -t 2 -P u5_timemap.py -- MAP.json OUT.blend REPORT.json
# MAP: {"new_end": N, "anchors": [[g_new, w_old], ...]}  (monotone non-decreasing in both; flat = hold)
# Every F-curve of every animated non-grid object gets, at new integer frame g, the value it had at old frame w(g)
# (Fritsch–Carlson monotone cubic through the anchors, so warps are smooth and never run backwards).
# Origin-grid objects are deleted first (they are rebaked for the new timing). Markers are mapped to the first new
# frame whose w >= old frame. Proof built in: every rebuilt curve is checked at every new frame; fail -> nothing saved.
import bpy, sys, json, time, math
t0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:]
M = json.load(open(a[0])); OUT = a[1]; REP = a[2]
N = int(M['new_end'])
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from timewarp import make_w, build   # A00c: one shared curve (longer-neighbour tangents; see timewarp.py)
w, PW = build(M)   # A00c: prefix clocks equal the default outside their window, C1 joins
G = list(range(1, N + 1)); W = [w(g) for g in G]
WP = {pfx: [f(g) for g in G] for pfx, f in PW.items()}
for pfx, ws in WP.items(): assert all(b >= c - 1e-9 for b, c in zip(ws[1:], ws)), 'prefix map not monotone ' + pfx
assert all(b >= c - 1e-9 for b, c in zip(W[1:], W)), 'map not monotone'
sc = bpy.context.scene
# 1. delete grid objects
grid = [o for o in bpy.data.objects if o.name.startswith('Origin grid')]
gacts = {o.animation_data.action for o in grid if o.animation_data and o.animation_data.action}
ngrid = len(grid)
bpy.data.batch_remove(grid); bpy.data.batch_remove([x for x in gacts if x.users == 0])
# 2. resample
acts = {}; actW = {}
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action:
        acts[ad.action.name] = ad.action
        actW[ad.action.name] = next((WP[p] for p in WP if o.name.startswith(p)), W)
# A00c: a separate prefix clock is allowed ONLY for camera objects (camera-only easing). Any other object on a
# different clock from the default would leave its narrated beat (the old 'Common'/'Distant' prefixes did: up to 51 f).
pmatch = {}
for o in bpy.data.objects:
    p_ = next((p for p in WP if o.name.startswith(p)), None)
    if p_ and o.animation_data and o.animation_data.action:
        pmatch.setdefault(p_, []).append(o.name)
        assert o.type == 'CAMERA', 'A00c: non-camera object on a prefix clock: %s (%s)' % (o.name, p_)
print('PREFIX CLOCKS', {k: v for k, v in pmatch.items()})
nfc = 0; worst = 0.0
for an, act in acts.items():
    Wa = actW[an]
    for fc in act.fcurves:
        const = any(k.interpolation == 'CONSTANT' for k in fc.keyframe_points)
        vals = [fc.evaluate(x) for x in Wa]
        import numpy as _np
        v = _np.asarray(vals, 'f8'); gg = _np.asarray(G, 'f8')
        keep = _np.zeros(N, bool); keep[0] = keep[-1] = True
        if const:
            ch = _np.abs(_np.diff(v)) > 0
            keep[1:] |= ch; keep[:-1] |= ch
        else:
            if N > 2:
                keep[1:-1] = _np.abs(v[:-2] - 2 * v[1:-1] + v[2:]) > 1e-7 * max(1., float(_np.abs(v).max()))
        fc.keyframe_points.clear()
        nk_ = int(keep.sum())
        fc.keyframe_points.add(nk_)
        fc.keyframe_points.foreach_set('co', _np.column_stack([gg[keep], v[keep]]).ravel().astype('f4'))
        fc.keyframe_points.foreach_set('interpolation', [0 if const else 1] * nk_)  # CONSTANT=0, LINEAR=1
        nkeys = globals().get('nkeys', 0) + nk_; globals()['nkeys'] = nkeys
        fc.update()
        for g, v in zip(G, vals):
            e = abs(fc.evaluate(g) - v)
            if e > worst: worst = e
        nfc += 1
assert worst < 2e-4, 'proof failed: worst %.3g' % worst
# 3. markers + range
mk = []
for mrk in sc.timeline_markers:
    old = mrk.frame
    new = next((g for g, x in zip(G, W) if x >= old - 1e-6), N)
    mk.append([mrk.name, old, new]); mrk.frame = new
sc.frame_start = 1; sc.frame_end = N
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
json.dump({'grid_deleted': ngrid, 'actions': len(acts), 'fcurves': nfc, 'worst': worst, 'new_end': N,
           'markers': mk, 'w_samples': {str(g): round(w(g), 3) for g in range(1500, N + 1, 10)},
           'secs': round(time.time() - t0, 1), 'prefix_objects': pmatch, 'curve': 'timewarp.py A00c'}, open(REP, 'w'), indent=1)
print('TIMEMAP OK keys', globals().get('nkeys'), ngrid, len(acts), nfc, worst, round(time.time() - t0, 1))
