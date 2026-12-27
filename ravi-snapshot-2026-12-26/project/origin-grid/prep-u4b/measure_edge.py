"""Isolated-grid edge + step check for Unit 4 v4 vs v4b (no Blender). Grid light D = grid-only render - empty plate.
Edge: max D in the outer 8 px columns/rows (limit 3/255) at every proof frame. Steps: walk each projected line 1 px at
a time, mean of D over a 9 px strip, 7 px smoothing, max step between px (limit 2/255) within 200 px of the frame
edge (the only stretch v4b changes); the whole-line worst step is printed for context (crossings).
python3 measure_edge.py PROOFDIR REPORT.json OUT.json"""
import sys, json, math, numpy as np
from PIL import Image
P, R, OUT = sys.argv[1:4]; rep = json.load(open(R)); proj = rep['proj']; W, H = proj['W'], proj['H']
L = lambda p: (lambda a: .2126*a[..., 0] + .7152*a[..., 1] + .0722*a[..., 2])(np.asarray(Image.open(p).convert('RGB'), float))
base = L(f'{P}/empty/plate.png')
res = {'frames': {}, 'steps': {}}
for f in rep['proof_pre']['gridonly']:
    row = {}
    for t in ('v4', 'v4b'):
        D = np.clip(L(f'{P}/{t}-gridonly/f{f:04d}.png') - base, 0, None)
        row[t] = {'right': round(D[:, -8:].max(), 2), 'left': round(D[:, :8].max(), 2), 'top': round(D[:8].max(), 2), 'bottom': round(D[-8:].max(), 2), 'sum': float(D.sum())}
    row['light_kept_pct'] = round(100 * row['v4b']['sum'] / max(row['v4']['sum'], 1), 1)
    res['frames'][f] = row
def walk(D, pts):
    out = []
    for a, b in zip(pts, pts[1:]):
        (x0, y0), (x1, y1) = a[:2], b[:2]; seg = math.hypot(x1-x0, y1-y0); n = max(1, int(round(seg)))
        tx, ty = (x1-x0)/max(seg, 1e-9), (y1-y0)/max(seg, 1e-9); nx, ny = -ty, tx
        for k in range(n):
            x, y = x0+tx*k, y0+ty*k; v = []
            for j in range(-4, 5):
                xi, yi = int(round(x+nx*j)), int(round(y+ny*j)); v.append(D[yi, xi] if 0 <= xi < W and 0 <= yi < H else None)
            out.append((x, y, None if None in v else float(np.mean(v))))
    return out
for f in ('176', '491'):
    if int(f) not in res['frames']: continue
    st = {}
    for t in ('v4', 'v4b'):
        D = np.clip(L(f'{P}/{t}-gridonly/f{int(f):04d}.png') - base, 0, None); worst_edge = worst_all = 0.; where = None
        for n, d in proj['frames'][f].items():
            w = [p for p in walk(D, [q for q in d['pts'] if q[2] > 0]) if p[2] is not None]
            if len(w) < 20: continue
            c = np.convolve(np.pad([p[2] for p in w], 3, mode='edge'), np.ones(7)/7, 'valid'); dc = np.abs(np.diff(c))
            near = np.array([min(p[0], W-p[0], p[1], H-p[1]) < 200 for p in w[1:]])
            worst_all = max(worst_all, dc.max())
            if near.any() and dc[near].max() > worst_edge: worst_edge = float(dc[near].max()); where = n
        st[t] = {'worst_step_within_200px_of_edge': round(worst_edge, 2), 'line': where, 'worst_step_whole_line': round(float(worst_all), 2)}
    res['steps'][f] = st
fr = res['frames']; ed = lambda t: max(max(r[t][k] for k in ('right', 'left', 'top', 'bottom')) for r in fr.values())
res['summary'] = {'frames': len(fr), 'worst_edge_v4': ed('v4'), 'worst_edge_v4b': ed('v4b'), 'edge_pass_v4b': ed('v4b') <= 3,
                  'light_kept_pct_min': min(r['light_kept_pct'] for r in fr.values())}
json.dump(res, open(OUT, 'w'), indent=1, default=float); print(json.dumps(res['summary'])); print(json.dumps(res['steps']))
for f, r in sorted(fr.items()): print(f, 'v4', [r['v4'][k] for k in ('left','right','top','bottom')], 'v4b', [r['v4b'][k] for k in ('left','right','top','bottom')], 'kept', r['light_kept_pct'])
# 3x crop, f491 right edge: v4 | v4b | |diff|x4
a, b = (np.asarray(Image.open(f'{P}/{t}-full/f0491.png').convert('RGB')) for t in ('v4', 'v4b'))
box = (1066, 300, 1280, 480); ca, cb = a[box[1]:box[3], box[0]:box[2]], b[box[1]:box[3], box[0]:box[2]]
dd = np.clip(np.abs(ca.astype(int) - cb.astype(int)) * 4, 0, 255).astype(np.uint8)
row = np.concatenate([ca, np.full((ca.shape[0], 4, 3), 255, np.uint8), cb, np.full((ca.shape[0], 4, 3), 255, np.uint8), dd], 1)
Image.fromarray(row).resize((row.shape[1]*3, row.shape[0]*3), Image.NEAREST).save(f'{P}/crop3x-f491-right-v4-v4b-diff.png')
Image.fromarray(np.concatenate([a, b], 1)).resize((1280, 360)).save(f'{P}/sbs-f491-v4-v4b-small.png')
print('CROPS OK')
