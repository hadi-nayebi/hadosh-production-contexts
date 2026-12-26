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
def make_w(A):
    xs = [float(p[0]) for p in A]; ys = [float(p[1]) for p in A]
    assert all(b > c for b, c in zip(xs[1:], xs)), 'anchor new frames must increase'
    assert all(b >= c for b, c in zip(ys[1:], ys)), 'anchor old frames must not decrease'
    n = len(xs); d = [(ys[i+1]-ys[i])/(xs[i+1]-xs[i]) for i in range(n-1)]
    m = [d[0]] + [0.0]*(n-2) + [d[-1]]
    for i in range(1, n-1):
        m[i] = 0.0 if d[i-1]*d[i] <= 0 else 3*(xs[i+1]-xs[i-1]) / ((2*xs[i+1]-xs[i]-xs[i-1])/d[i-1] + (xs[i+1]+xs[i]-2*xs[i-1])/d[i])
    for i in range(n-1):
        if d[i] == 0: m[i] = m[i+1] = 0.0
    def w(g):
        if g <= xs[0]: return ys[0] + (g - xs[0]) * (d[0] if d else 1)
        if g >= xs[-1]: return ys[-1] + (g - xs[-1]) * d[-1]
        for i in range(n-1):
            if xs[i] <= g <= xs[i+1]:
                h = xs[i+1]-xs[i]; t = (g-xs[i])/h
                return ((2*t**3-3*t**2+1)*ys[i] + (t**3-2*t**2+t)*h*m[i] + (-2*t**3+3*t**2)*ys[i+1] + (t**3-t**2)*h*m[i+1])
    return w
w = make_w(M['anchors'])
PW = {pfx: make_w(a) for pfx, a in M.get('prefix_anchors', {}).items()}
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
           'secs': round(time.time() - t0, 1)}, open(REP, 'w'), indent=1)
print('TIMEMAP OK keys', globals().get('nkeys'), ngrid, len(acts), nfc, worst, round(time.time() - t0, 1))
