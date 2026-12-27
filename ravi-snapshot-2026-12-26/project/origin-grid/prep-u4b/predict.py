"""Code-only prediction (slot was busy): margins from the two measured full-scale frames (prep-u4 proj-v4-fade.json),
new fade = v4 fade * smoothstep((m-12)/120); grid light of v4 from the prep isolation renders (gridonly - nogrid) scaled
per pixel by the fade ratio of the nearest line point. Approximate: real numbers come from the proof run."""
import json, math, numpy as np
from PIL import Image
P = json.load(open('../prep-u4/proj-v4-fade.json')); W, H = 1280, 720
ease = lambda x: (lambda t: t*t*(3-2*t))(min(1, max(0, x)))
L = lambda p: (lambda a: .2126*a[..., 0] + .7152*a[..., 1] + .0722*a[..., 2])(np.asarray(Image.open(p).convert('RGB'), float))
marg = {}
for f, fr in P['frames'].items():
    for n, d in fr.items():
        for i, p in enumerate(d['pts']):
            m = -1e9 if p[2] <= 0 else min(p[0], W-p[0], p[1], H-p[1]); k = (n, i); marg[k] = min(marg.get(k, 1e9), m)
out = {}
for f in ('176', '491'):
    D = np.clip(L(f'../prep-u4/iso/after-gridonly/f0{f}.png') - L(f'../prep-u4/iso/nogrid/f0{f}.png'), 0, None)
    ratio = np.ones_like(D); best = np.full(D.shape, 1e9)
    yy, xx = np.mgrid[0:H, 0:W]
    for n, d in P['frames'][f].items():
        pts = d['pts']
        for i, p in enumerate(pts):
            if p[2] <= 0: continue
            e = ease((marg[(n, i)] - 12) / 120)
            # densify: segment to next point
            q = pts[i+1] if i+1 < len(pts) else p; e2 = ease((marg.get((n, i+1), marg[(n, i)]) - 12) / 120)
            for t in np.linspace(0, 1, 12):
                x, y = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t; ee = e+(e2-e)*t
                x0, x1, y0, y1 = int(max(0, x-6)), int(min(W, x+7)), int(max(0, y-6)), int(min(H, y+7))
                if x0 >= x1 or y0 >= y1: continue
                dd = (xx[y0:y1, x0:x1]-x)**2 + (yy[y0:y1, x0:x1]-y)**2; sel = dd < best[y0:y1, x0:x1]
                best[y0:y1, x0:x1][sel] = dd[sel]; ratio[y0:y1, x0:x1][sel] = ee
    Db = D * ratio
    e4 = {k: round(float(v), 1) for k, v in (('left', D[:, :8].max()), ('right', D[:, -8:].max()), ('top', D[:8].max()), ('bottom', D[-8:].max()))}
    e4b = {k: round(float(v), 1) for k, v in (('left', Db[:, :8].max()), ('right', Db[:, -8:].max()), ('top', Db[:8].max()), ('bottom', Db[-8:].max()))}
    out[f] = {'v4_edge': e4, 'v4b_edge_predicted': e4b, 'light_kept_pct': round(100*Db.sum()/D.sum(), 1)}
ramped = sum(1 for k, m in marg.items() if m < 132)
out['points_ramped_of'] = [ramped, len(marg)]
json.dump(out, open('predict.json', 'w'), indent=1); print(json.dumps(out, indent=1))
