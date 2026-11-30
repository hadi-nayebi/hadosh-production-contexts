#!/usr/bin/env python3
"""Paint a thin painted mark out of a plate (video-agnostic). Inside a box, pixels whose red-minus-green exceeds the
row's median by THRESH are masked, the mask is dilated by GROW px, and each masked run is filled by linear
interpolation between the unmasked pixels to its left and right in the same row. Horizontal fill keeps horizontal
detail (dial scales, print lines) continuous across a near-vertical mark. Alpha is left unchanged.

Use: a photographed dial whose own needle would double the animated needle layer (r4-verify H1).

    python3 tools/paint_out.py in.png out.png --box x0,y0,x1,y1 [--thresh 15] [--grow 2] [--report]
"""
import argparse, numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--box', required=True); ap.add_argument('--thresh', type=float, default=15); ap.add_argument('--grow', type=int, default=2)
ap.add_argument('--report', action='store_true')
o = ap.parse_args()
x0, y0, x1, y1 = map(int, o.box.split(','))
im = Image.open(o.src).convert('RGBA'); a = np.asarray(im).astype(np.float64).copy()
sub = a[y0:y1, x0:x1]
d = sub[..., 0] - sub[..., 1]
mask = d > (np.median(d, axis=1, keepdims=True) + o.thresh)
for _ in range(o.grow):   # horizontal dilation only, so the fill's two ends stay outside the mark
    m = mask.copy(); m[:, 1:] |= mask[:, :-1]; m[:, :-1] |= mask[:, 1:]; mask = m
filled = 0
for r in range(mask.shape[0]):
    cols = np.nonzero(mask[r])[0]
    if not len(cols): continue
    runs = np.split(cols, np.nonzero(np.diff(cols) > 1)[0] + 1)
    for run in runs:
        L, R = run[0] - 1, run[-1] + 1
        if L < 0 or R >= mask.shape[1]: raise SystemExit(f'row {y0 + r}: mark touches the box edge; widen --box')
        for c in run:
            t = (c - L) / (R - L)
            sub[r, c, :3] = (1 - t) * sub[r, L, :3] + t * sub[r, R, :3]
        filled += len(run)
a[y0:y1, x0:x1] = sub
Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8), 'RGBA').save(o.dst)
if o.report: print(f'filled {filled} px in rows {y0}-{y1}, columns {x0}-{x1}')
