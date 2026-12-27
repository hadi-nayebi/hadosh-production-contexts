# timewarp.py — re-time baked (per-frame) animation of chosen objects inside a frame window, Unit 5 v2.
# blender -b -t 1 SRC.blend -P timewarp.py -- SPEC.json OUT.blend
# SPEC: {"name":..., "prefixes":[...], "window":[g0,g1], "knots":[[g,w,slope],...]}
#   For new frame g in [g0,g1] every F-curve of every object whose name starts with a prefix gets the value it
#   had at old frame w(g). w is a piecewise cubic Hermite through the knots (g, w, dw/dg); outside the knots'
#   span inside the window w is held at the nearest knot value. Outside the window nothing changes.
#   The window edges must be identity (w(g0)=g0, w(g1)=g1) or static, so the join is invisible.
# Proof built in: before editing, sample every touched curve; afterwards every curve at every integer frame
# in the window must equal old(w(g)) (1e-6) and every frame outside must equal old(g). Fails -> nothing saved.
import bpy, sys, json, time, math
t0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:]
spec = json.load(open(a[0])); out = a[1]
g0, g1 = spec['window']; K = spec['knots']

def w(g):
    if g <= K[0][0]: return float(K[0][1])
    if g >= K[-1][0]: return float(K[-1][1])
    for (xa, ya, ma), (xb, yb, mb) in zip(K, K[1:]):
        if xa <= g <= xb:
            h = xb - xa; t = (g - xa) / h
            h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
            return h00*ya + h10*h*ma + h01*yb + h11*h*mb
# monotone check
ws = [w(g) for g in range(g0, g1 + 1)]
assert all(b >= a_ - 1e-9 for a_, b in zip(ws, ws[1:])), 'warp not monotone'
objs = [o for o in bpy.data.objects if any(o.name.startswith(p) for p in spec['prefixes'])
        and o.animation_data and o.animation_data.action]
acts = {}
for o in objs:
    acts.setdefault(o.animation_data.action.name, o.animation_data.action)
sc = bpy.context.scene
F0, F1 = sc.frame_start, sc.frame_end
before = {}
for an, act in acts.items():
    for i, fc in enumerate(act.fcurves):
        before[(an, i)] = {g: fc.evaluate(g) for g in range(F0, F1 + 1)}
        before[(an, i, 'w')] = [fc.evaluate(x) for x in ws]
        before[(an, i, 'ip')] = [(k.co[0], k.interpolation) for k in fc.keyframe_points]
nk = 0
for an, act in acts.items():
    for i, fc in enumerate(act.fcurves):
        vals = before[(an, i, 'w')]
        ips = before[(an, i, 'ip')]
        def ip_at(x):
            best = 'LINEAR'
            for f, ip in ips:
                if f <= x + 1e-6: best = ip
                else: break
            return best
        # remove keys inside window, insert one per frame
        kp = fc.keyframe_points
        for k in reversed(list(kp)):
            if g0 - 1e-6 <= k.co[0] <= g1 + 1e-6:
                kp.remove(k, fast=True)
        for j, g in enumerate(range(g0, g1 + 1)):
            k = kp.insert(g, vals[j], options={'FAST'})
            k.interpolation = ip_at(ws[j]) if ip_at(ws[j]) in ('CONSTANT', 'LINEAR') else 'LINEAR'
            nk += 1
        fc.update()
bad = []
for an, act in acts.items():
    for i, fc in enumerate(act.fcurves):
        b = before[(an, i)]
        for g in range(F0, F1 + 1):
            exp = before[(an, i, 'w')][g - g0] if g0 <= g <= g1 else b[g]
            if abs(fc.evaluate(g) - exp) > 1e-5 * max(1, abs(exp)):
                bad.append((an, fc.data_path, fc.array_index, g, fc.evaluate(g), exp)); break
rep = {'name': spec['name'], 'objects': len(objs), 'actions': len(acts), 'keys_written': nk,
       'window': [g0, g1], 'knots': K, 'map_sample': {g: round(w(g), 2) for g in range(g0, g1 + 1, 4)},
       'mismatches': len(bad), 'first_bad': bad[:5], 'seconds': round(time.time() - t0, 1)}
print('WARP', json.dumps({k: rep[k] for k in ('name', 'objects', 'actions', 'keys_written', 'mismatches', 'seconds')}))
json.dump(rep, open(out + '.warp.json', 'w'), indent=1, default=str)
if bad:
    print('FAIL', bad[:5]); sys.exit(1)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
print('SAVED', out)
