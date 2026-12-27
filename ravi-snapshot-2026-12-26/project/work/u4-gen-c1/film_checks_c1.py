"""U4-GEN-C1 film checks on the evaluated GEN dump (Blender-evaluated arrays, drawn = gate_u4_gen.Dump.drawn).
Run from PROJ: python3 work/u4-gen-c1/film_checks_c1.py --dir unit4-build/dump-gen-c01/ --label gen [--json OUT] [--plant]
Checks (C1 = compare frames 1-680):
 H  B023 history rods/arrowheads/vectors/heads/lengths: drawn on 0 frames (must-fix otherwise)
 L  3 leaders (B035 | Copper line, Leader thread | houseboat, Leader thread | carrack): not drawn from f18 on;
    drawn frames must lie in f1-17; alpha/scale series f1-20 printed (fade evidence)
 F  Focus ring / Focus ring.001 drawn inside f182-235 / f440-492 windows; drawn frames + scale range printed
 Z  no 'GridZ'/spindle key drawn before f58 (Z axis introduced in B036, drawn from f58); drawn frames printed
Known-bad: --plant forces Rod | B023 EARLIER drawn at f100 and Leader thread | carrack drawn at f30 -> must FAIL."""
import sys, json, os, numpy as np
sys.path.insert(0, 'unit4-build')
import gate_u4_gen as G
a = sys.argv
D = a[a.index('--dir') + 1]; L = a[a.index('--label') + 1]
out = a[a.index('--json') + 1] if '--json' in a else None
meta, mw, pres, col, ch = G.load_dump(D, L)
mw = np.array(mw); pres = np.array(pres); col = np.array(col)
d = G.Dump(meta, mw, pres, col, ch)
if '--plant' in a:
    i = d.idx['Rod | B023 EARLIER']; d.pres[100 - d.f0, i] = 1; d.col[100 - d.f0, i, 3] = 1; d.mw[100 - d.f0, i, :, :3] = np.eye(3)
    i = d.idx['Leader thread | carrack']; d.pres[30 - d.f0, i] = 1; d.col[30 - d.f0, i, 3] = 1; d.mw[30 - d.f0, i, :, :3] = np.eye(3)
F = np.arange(d.f0, d.f0 + pres.shape[0]); inC1 = F <= 680
res = {'dump': D + L, 'frames': [int(F[0]), int(F[-1])], 'checks': {}}; ok = True
def fr(name): m = d.drawn(name) & inC1; return [int(x) for x in F[m]]
hist = [k for k in d.keys if 'B023' in k]
bad = {k: G._ranges(fr(k)) for k in hist if fr(k)}
res['checks']['H_b023_hidden'] = {'objects': len(hist), 'drawn': bad, 'pass': not bad and len(hist) > 0}
leaders = ['B035 | Copper line', 'Leader thread | houseboat', 'Leader thread | carrack']
lres = {}
for k in leaders:
    if k not in d.idx: lres[k] = {'missing': True, 'pass': False}; continue
    i = d.idx[k]; f = fr(k)
    sc = np.linalg.norm(d.mw[:, i, :, :3], axis=1).max(1)
    ser = [(int(F[j]), int(d.pres[j, i]), round(float(d.col[j, i, 3]), 3), round(float(sc[j]), 3)) for j in range(min(20, len(F)))]
    lres[k] = {'drawn': G._ranges(f), 'pass': all(x <= 17 for x in f), 'f1_20 (f,pres,alpha,scale)': ser}
res['checks']['L_leaders_gone_from_f18'] = lres
fres = {}
for k, (lo, hi) in [('Focus ring', (182, 235)), ('Focus ring.001', (440, 492))]:
    if k not in d.idx: fres[k] = {'missing': True, 'pass': False}; continue
    i = d.idx[k]; f = fr(k); sc = np.linalg.norm(d.mw[:, i, :, :3], axis=1).max(1)
    w = (F >= lo) & (F <= hi)
    fres[k] = {'drawn': G._ranges(f), 'window': [lo, hi], 'scale_min_max_in_window': [round(float(sc[w].min()), 4), round(float(sc[w].max()), 4)],
               'pass': bool(f) and all(lo <= x <= hi for x in f)}
res['checks']['F_focus_rings'] = fres
z = {k: G._ranges(fr(k)) for k in d.keys if ('GridZ' in k or 'spindle' in k.lower()) and fr(k)}
za = {k: G._ranges(fr(k)) for k in d.keys if ('Z axis' in k or 'Axis | Z' in k or k.endswith('| Z')) and fr(k)}
early = {k: G._ranges([x for x in fr(k) if x < 58]) for k in d.keys if ('GridZ' in k or 'spindle' in k.lower()) and any(x < 58 for x in fr(k))}
res['checks']['Z_no_spindle_before_f58'] = {'spindle_drawn': z, 'drawn_before_f58': early, 'other_Z_named_drawn': za, 'pass': not early, 'note': 'Z axis introduced in Unit 4 B036, drawn from f58 (BRIEF-COMMON); a spindle before f58 = story-order fault'}
for c in res['checks'].values():
    if isinstance(c, dict) and 'pass' in c: ok &= bool(c['pass'])
    else: ok &= all(v['pass'] for v in c.values())
res['overall'] = 'PASS' if ok else 'FAIL'
print(json.dumps(res, indent=1))
if out: json.dump(res, open(out, 'w'), indent=1)
sys.exit(0 if ok else 1)
