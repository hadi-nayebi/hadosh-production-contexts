#!/usr/bin/env python3
"""Windows on a regular facade grid, from a dark plate and its lit twin (video-agnostic asset tool).

    python3 tools/grid_windows.py dark.png lit.png out.json [--work 1440]

Blob detection on the lit difference finds the lamps inside the rooms, not the panes. The difference's column and
row profiles find the pane bands: a band is a run (>= 8 px at the working width) above 45% of the profile's 95th
percentile; bands under 60% of the median band width are slivers and dropped. Every column x row cell that is lit in the twin (its mean difference above half the median cell's) is a
window. Output: [[x, y, w, h], ...] as fractions of the plate, the format tools/find_windows.py writes.
"""
import json, sys
import numpy as np
from PIL import Image
a = sys.argv[1:]; dark, lit, out = a[0], a[1], a[2]; Wk = int(a[a.index('--work') + 1]) if '--work' in a else 1440
im = Image.open(dark); Hk = round(Wk * im.height / im.width)
A = np.asarray(im.convert('L').resize((Wk, Hk))).astype(float); B = np.asarray(Image.open(lit).convert('L').resize((Wk, Hk))).astype(float)
D = np.clip(B - A, 0, None)
def bands(p):
    m = p > 0.45 * np.percentile(p, 95); out, i = [], 0
    while i < len(m):
        if m[i]:
            j = i
            while j < len(m) and m[j]: j += 1
            if j - i >= 8: out.append((i, j))
            i = j
        else: i += 1
    return out
cols, rows = bands(D.mean(0)), bands(D.mean(1))
keep = lambda B: [b for b in B if b[1] - b[0] >= 0.6 * np.median([q[1] - q[0] for q in B])]   # drop slivers (a lamp's glow between panes)
cols, rows = keep(cols), keep(rows)
cells = [(c, r, D[r[0]:r[1], c[0]:c[1]].mean()) for r in rows for c in cols]
med = np.median([v for *_, v in cells])
R = [[round(c[0] / Wk, 5), round(r[0] / Hk, 5), round((c[1] - c[0]) / Wk, 5), round((r[1] - r[0]) / Hk, 5)] for c, r, v in cells if v > 0.5 * med]
json.dump(R, open(out, 'w')); print(f'{len(R)} windows ({len(cols)} columns x {len(rows)} rows) -> {out}')
