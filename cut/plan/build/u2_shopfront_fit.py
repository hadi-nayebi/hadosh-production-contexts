#!/usr/bin/env python3
"""Fit U2-shopfront-B under U2-facade-B for PLAN 2.7 (gate 4n (2)) and write a still from the real plates.

The facade's window columns are not evenly spaced (it is a generated plate), while the shop strip's four
bays sit at an exact 1440 px pitch. This measures the window row PLAN 2.7 frames (facade B at 2,550 u, the
row at y 100-233 u), centres four columns in the frame, and fits the strip's scale and x so each bay sits
under its window column (least squares on the four centres). The strip is repeated one period on each side so
the frame edges are covered (its end piers are half piers: 150 + 127 px, against 266 px inside).

Prints the transform for the Unit 2 builder (all in frame units, 1000 x 562.5) and the residual per column,
and writes reviews/r3-gate-evidence/7-u2_2.7_shopfront_fit.jpg (unlit) and -lit.jpg.

    python3 plan/build/u2_shopfront_fit.py
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT / 'units/02-work/assets/img'
OUT = ROOT / 'reviews/r3-gate-evidence'
FW, FH, PX = 1000.0, 562.5, 1.92          # frame units; 1920 px / 1000 u
FACADE_W = 2550.0                          # PLAN 2.7: four columns fill the frame
ROW_TOP = 100.0                            # PLAN 2.7: window row 100-233 u
STRIP_Y, STRIP_H = 262.0, 278.0            # PLAN 2.7: shop strip 262-540 u at 1000 u wide
STRIP_PERIOD_PX = 5760                     # four bays: exactly one repeat


def load(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)


def runs(v, th, minlen):
    on = np.r_[0, (v > th).astype(int), 0]
    e = np.flatnonzero(np.diff(on))
    return [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= minlen]


fa, fl = load(IMG / 'U2-facade-B.png'), load(IMG / 'U2-facade-B-lit.png')
sg = load(IMG / 'U2-street-ground.png')
sa, sl = load(IMG / 'U2-shopfront-B.png'), load(IMG / 'U2-shopfront-B-lit.png')
lit = np.abs(fa[..., :3] - fl[..., :3]).max(2) > 30
rows = runs(lit.mean(1), 0.05, 60)
s_f = FACADE_W / fa.shape[1]                       # u per facade px
# the row PLAN 2.7 frames: the lowest full window row above the ground floor the strip replaces
row = rows[-2]
y0 = ROW_TOP - row[0] * s_f                        # facade top in frame units
band = lit[row[0]:row[1]]
cols = runs(band.mean(0), 0.15, 80)
centres_px = np.array([(a + b) / 2 for a, b in cols])
# four columns nearest the plate centre, then centre them in the frame
mid = np.argsort(np.abs(centres_px - fa.shape[1] / 2))[:4]
c4 = np.sort(centres_px[mid])
x0 = FW / 2 - c4.mean() * s_f
win_u = c4 * s_f + x0
# shop strip bays (from the lit difference, inside rows of the bays)
sd = np.abs(sa[..., :3] - sl[..., :3]).max(2) > 12
bays = runs(sd[500:1400].mean(0), 0.3, 400)
bay_px = np.array([(a + b) / 2 for a, b in bays])
# least squares: win_u = x_s + k * bay_px  (k = u per strip px)
A = np.c_[np.ones(4), bay_px]
(x_s, k), *_ = np.linalg.lstsq(A, win_u, rcond=None)
res = win_u - (x_s + k * bay_px)
scale = k * sa.shape[1] / FW                        # strip width relative to the plan's 1000 u
strip_w, strip_h = k * sa.shape[1], k * sa.shape[0]
# the strip's opaque top (its fascia) goes just under the cornice below the framed row and covers the next row's
# window heads: measured on the composite, that row's frames start about 7 u above its lit panes. Placing it by
# the plan's 262-540 u box instead left a 30 u sliver of that row's windows above the fascia (first try).
nxt = rows[-1][0] * s_f + y0                       # next row's lit panes, frame units
OPAQUE_TOP = nxt - 9.5                             # under the cornice, over the window heads
strip_top = OPAQUE_TOP - 160 * k
foot = strip_top + strip_h                         # pavement line: the strip's plinth bottom
fascia = (strip_top + 160 * k, strip_top + 416 * k)
bays_y = (strip_top + 416 * k, strip_top + 1472 * k)
fit = {
    'facade': {'x': round(x0, 2), 'y': round(y0, 2), 'w': FACADE_W, 'h': round(fa.shape[0] * s_f, 2)},
    'windowCentres': [round(v, 1) for v in win_u],
    'windowRow': [round(ROW_TOP, 1), round(ROW_TOP + (row[1] - row[0]) * s_f, 1)],
    'strip': {'x': round(x_s, 2), 'y': round(strip_top, 2), 'w': round(strip_w, 2), 'h': round(strip_h, 2),
              'scaleVsPlan': round(scale, 4), 'repeat': [-1, 0, 1]},
    'bayCentres': [round(x_s + k * b, 1) for b in bay_px],
    'residual': [round(r, 1) for r in res],
    'nextRowPanes': round(nxt, 1), 'foot': round(foot, 2),
    'street': {'note': 'U2-street-ground cropped to its rows below 73.5% (kerb and wet stone), at the facade-to-street ratio of build_u2.py (2800 : 840), top on the foot - 2 u, drawn over the facade and under the strip'},
    'fascia': [round(v, 1) for v in fascia], 'bays': [round(v, 1) for v in bays_y],
}
print(json.dumps(fit, indent=1))


def paste(canvas, img, x, y, w, h):
    W, H = int(round(w * PX)), int(round(h * PX))
    im = Image.fromarray(img.astype(np.uint8), 'RGBA').resize((W, H), Image.LANCZOS)
    canvas.alpha_composite(im, (int(round(x * PX)), int(round(y * PX)))) if x >= 0 and y >= 0 else \
        canvas.paste(im, (int(round(x * PX)), int(round(y * PX))), im)


for tag, F, S in (('', fa, sa), ('-lit', fl, sl)):
    cv = Image.new('RGBA', (1920, 1080), (20, 22, 34, 255))
    paste(cv, F, x0, y0, FACADE_W, fa.shape[0] * s_f)
    # pavement under the plinth: only the street plate's rows below its 73.5% line (kerb and wet stone); its
    # cars and lamp posts are street-distance props that would stand over the facade at this framing (first try)
    k0 = int(0.735 * sg.shape[0]); pave = sg[k0:]
    sw = FACADE_W * 2800 / 840; sh = sw * pave.shape[0] / sg.shape[1]
    paste(cv, pave, FW / 2 - sw / 2, foot - 2, sw, sh)
    for r in (-1, 0, 1):
        paste(cv, S, x_s + r * strip_w, strip_top, strip_w, strip_h)
    OUT.mkdir(parents=True, exist_ok=True)
    cv.convert('RGB').save(OUT / f'7-u2_2.7_shopfront_fit{tag}.jpg', quality=90)
print('wrote', OUT / '7-u2_2.7_shopfront_fit.jpg', 'and -lit.jpg')
