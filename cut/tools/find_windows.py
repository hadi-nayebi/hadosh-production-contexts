#!/usr/bin/env python3
"""Find window rectangles on a building plate (video-agnostic asset tool, for the `lights` node).

    python3 tools/find_windows.py plate.png out.json [--lit plate-lit.png [--grid]] [--work 1440] [--min 5] [--max 40] [--fill 0.6] [--med 61] [--region x0,y0,x1,y1]

Windows are the small, nearly rectangular regions that differ from their surroundings: dark glass on
a lit facade, or lit glass on a dark one. The plate is analysed at --work px wide; its luminance is
compared with a local median wider than a window (--med px); pixels far from it in either direction
are candidates. Sizes (--min/--max) are in work pixels. Connected regions are kept
when their size (px, both sides between --min and --max), bounding-box fill (--fill) and aspect
(0.4-2.0) look like a window. With --lit (a lit twin of the same plate), candidates are simply the pixels that are brighter in the
twin, which finds exactly the windows that light up. Output: [[x, y, w, h], ...] normalised to the plate's size (0-1), sorted
top-to-bottom, left-to-right, ready for a lights node's `rectsAsset`.
"""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

a = sys.argv[1:]; src, out = a[0], a[1]
opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
mn, mx, fill, med_px, work = opt('--min', 5), opt('--max', 40), opt('--fill', 0.68), opt('--med', 61), opt('--work', 1440)
im0 = Image.open(src).convert('RGBA'); W0, H0 = im0.size
im = im0.resize((work, round(work * H0 / W0)), Image.LANCZOS); W, H = im.size
arr = np.asarray(im).astype(np.float32); alpha = arr[..., 3] > 200
lum = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
med = ndi.median_filter(lum, size=med_px)
diff = lum - med
cand = alpha & ((diff < -18) | (diff > 30))
if '--lit' in a:
    li = np.asarray(Image.open(a[a.index('--lit') + 1]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
    lum2 = 0.2126 * li[..., 0] + 0.7152 * li[..., 1] + 0.0722 * li[..., 2]
    cand = alpha & (lum2 - lum > 25)
if '--region' in a:
    x0, y0, x1, y1 = map(float, a[a.index('--region') + 1].split(',')); m = np.zeros_like(cand); m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = True; cand &= m
cand = ndi.binary_opening(cand, structure=np.ones((2, 2)))
lab, n = ndi.label(cand)
rects = []
for i, sl in enumerate(ndi.find_objects(lab), 1):
    if sl is None: continue
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    if not (mn <= w <= mx and mn <= h <= mx) or not (0.4 <= w / h <= 2.0): continue   # window-like proportions; cornices and ducts are long and thin
    if (lab[sl] == i).mean() < fill: continue
    rects.append([sl[1].start / W, sl[0].start / H, w / W, h / H])
rects.sort(key=lambda r: (round(r[1] * 40), r[0]))
json.dump([[round(v, 5) for v in r] for r in rects], open(out, 'w'))
print(f'{len(rects)} windows found in {src} ({W0}x{H0}, analysed at {W}x{H})')

# --grid (with --lit): for a facade whose windows sit on a regular grid. Blob detection on the lit difference finds the
# lamps inside the rooms, not the panes (U2-facade-A, 2026-11-29); the column and row profiles of the difference find
# the pane bands exactly. Every column x row cell that is lit in the twin is a window.
