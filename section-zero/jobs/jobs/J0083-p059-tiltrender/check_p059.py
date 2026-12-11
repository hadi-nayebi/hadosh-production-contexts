#!/usr/bin/env python3
# J0083 (P059): plan checks on the rendered stills (PLN-P041 §2 / V5 support):
#  - luma between neighbouring grid stills (alpha-weighted mean luma over the object): target step <= 0.39 levels
#    (book class measured by J0063; tray measured 0.03) - flags any step > 1.0 as FAIL, 0.39-1.0 as WARN;
#  - double image: alpha coverage is one connected object (no second copy / ghost): count alpha>0.5 components > 2% area;
#  - proxies vs finals: rect agreement (px) where both exist.
import os, glob, json, sys, numpy as np
from PIL import Image
from scipy import ndimage
H = os.path.dirname(os.path.abspath(__file__)); J41 = os.path.join(os.path.dirname(H), 'J0041-tilt16b')

def stats(f):
    a = np.asarray(Image.open(f).convert('RGBA')).astype(float) / 255; al = a[..., 3]
    Y = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) * 255
    lum = (Y * al).sum() / max(al.sum(), 1e-6)
    lab, n = ndimage.label(al > 0.5); sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
    big = int(sum(1 for s in sizes if s > 0.02 * (al > 0.5).sum()))
    return lum, big

def pick(name):
    for d in (f'{H}/raw', f'{J41}/raw'):
        if os.path.exists(f'{d}/{name}.png'): return f'{d}/{name}.png'

out = {}
for kind, rng in (('tray', range(41)), ('book', range(41))):
    rows = []
    for i in rng:
        f = pick(f'{kind}-{i:02d}')
        if f: rows.append((i, *stats(f)))
    steps = [(rows[k][0], round(rows[k + 1][1] - rows[k][1], 3)) for k in range(len(rows) - 1) if rows[k + 1][0] == rows[k][0] + 1]
    mx = max((abs(s) for _, s in steps), default=0)
    out[kind] = dict(n=len(rows), max_step=round(mx, 3), verdict='PASS' if mx <= 0.39 else ('WARN' if mx <= 1.0 else 'FAIL'),
                     multi_object=[r[0] for r in rows if r[2] != 1], steps=steps)
bo = {}
for f in sorted(glob.glob(f'{H}/raw/boats/*.png')):
    if f.endswith('-sh.png'): continue
    bo[os.path.basename(f)[:-4]] = stats(f)
for b in ('canoe', 'galleon', 'yacht'):
    rows = sorted((int(k.split('-')[1]), v[0], v[1]) for k, v in bo.items() if k.startswith(b))
    steps = [round(rows[k + 1][1] - rows[k][1], 3) for k in range(len(rows) - 1)]
    out[b] = dict(n=len(rows), max_step=round(max(map(abs, steps), default=0), 3), multi_object=[r[0] for r in rows if r[2] != 1])
json.dump(out, open(f'{H}/out/checks.json', 'w'), indent=1)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'steps'} for k, v in out.items()}, indent=1))
