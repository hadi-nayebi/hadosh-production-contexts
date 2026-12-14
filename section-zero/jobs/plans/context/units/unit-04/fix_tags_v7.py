#!/usr/bin/env python3
"""UPDF-99-U04-V7 (2026-12-13): fix the truncated 'houseboa' tag in the stamped Unit 4 panels by code.

Defect (v6 comic item 0.9): on P8-P11 and P13-P17 the 'cutter' name plate (x 419-570, y 485-546) sits on top of
the right end of the 'houseboat' plate (x 237-456, y 475-532), so the word reads 'houseboa'.
Fix (Ravi decision: overlapping labels are objectively wrong): the houseboat plate moves 62 px screen-LEFT
(x 175-394): gap to the cutter plate 25 px = 1 cap-height, 3 px clear of the photo card at its left; the cutter
plate stays exactly where it was (on its pole leader, clear of the B044-B047 houseboat-home toy, the axes, the SPEED
line and the bracket, which all sit to its right/below). Moving the cutter right instead (staging row 12295,
+130 px) was rejected: the staging render of B044-B047 (work/u4v7/s16-s29) shows that plate on top of the
houseboat-home toy's plant/smoke and the B046 axes, and in the comic panels it would hit the SPEED drop line (P15)
or the vertical axis (P16/P17).
Method (no hand drawing, everything else byte-faithful outside the box x 170-420, y 470-536):
  1. full houseboat plate = this panel's own pixels for x 237-418 + the hidden right end x 419-456 taken from the
     same plate where it is unobstructed (P7 cream for P8/P9, P12 light green for the rest), colour-matched by the
     per-channel mean over the overlapping plate interior;
  2. the hidden background it uncovers (x 395-456, y 475-532, never visible in any panel) is rebuilt from the
     tray back rim right of the cutter plate (x 572-633), offset chosen to match the untouched boundary rows;
  3. the plate is pasted 62 px left; the cutter plate pixels are re-pasted untouched on top.
usage: fix_tags_v7.py <panels_in> <panels_out>"""
import os, sys, shutil
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
FIX = [8, 9, 10, 11, 13, 14, 15, 16, 17]
HB = (237, 475, 457, 533)   # x0,y0,x1,y1 (exclusive) houseboat plate in the stamped art
CT = (419, 484, 571, 547)   # cutter plate
DX, SLOPE, XR = -62, -0.04, 572
ld = lambda n: np.asarray(Image.open(os.path.join(src, f'p{n:02d}.jpg')).convert('RGB')).astype(float)
LOG = []
for f in sorted(os.listdir(src)):
    if f.endswith('.jpg'): shutil.copy2(os.path.join(src, f), os.path.join(out, f))
for n in FIX:
    a = ld(n); o = a.copy()
    donor = ld(7 if n in (8, 9) else 12)
    x0, y0, x1, y1 = HB
    plate = a[y0:y1, x0:x1].copy()
    # colour-match donor to this panel over plate interior both share (x 330-410, y 480-528, letters included)
    m = (slice(480 - y0, 528 - y0), slice(330 - x0, 410 - x0))
    A = a[y0:y1, x0:x1][m].reshape(-1, 3); Bd = donor[y0:y1, x0:x1][m].reshape(-1, 3)
    fit = [np.polyfit(Bd[:, c], A[:, c], 1) for c in range(3)]   # per-channel gain+offset (fill AND letters)
    off = np.array([f[1] for f in fit]); gain = np.array([f[0] for f in fit])
    cut = CT[0] - x0
    plate[:, cut:] = np.clip(donor[y0:y1, CT[0]:x1] * gain + off, 0, 255)
    # cross-fade 18 px (x 401-418) from this panel's own plate into the donor so no seam shows through the 't'
    dfit = np.clip(donor[y0:y1, x0:x1] * gain + off, 0, 255)
    for k, x in enumerate(range(401, CT[0])):
        w = (k + 1) / 19; c = x - x0
        plate[:, c] = (1 - w) * plate[:, c] + w * dfit[:, c]
    # 2. hidden background the move uncovers (x 395-456, y 475-532 minus the cutter plate): never visible in any
    #    panel, so it is rebuilt from the same tray back rim right of the cutter plate (x 572-633), translated
    #    177 px left with the vertical offset TY that best matches the untouched rows just above (y 473-474) and
    #    just below (y 533-534) the hole. P13 has chimney smoke there, so its patch comes from P14 (same camera,
    #    colour-fitted). Rows 475-477 and 530-532 are blended 3 px into the boundary rows.
    TX = 177; hx0, hx1 = x1 + DX, x1
    pd = ld(14) if n == 13 else a
    if n == 13:
        ref = slice(470, 540), slice(700, 760)
        g2 = [np.polyfit(pd[ref][..., c].ravel(), a[ref][..., c].ravel(), 1) for c in range(3)]
        pd = np.clip(pd * np.array([f[0] for f in g2]) + np.array([f[1] for f in g2]), 0, 255)
    best = None
    for TY in range(-20, 26):
        P = pd[y0 + TY - 2:y1 + TY + 2, hx0 + TX:hx1 + TX]
        e = ((P[:2, :24] - a[y0 - 2:y0, hx0:hx0 + 24]) ** 2).sum() + ((P[-2:, :24] - a[y1:y1 + 2, hx0:hx0 + 24]) ** 2).sum() \
            + ((P[:2, 24:] - a[y0 - 2:y0, hx0 + 24:hx1]) ** 2).sum()
        if best is None or e < best[0]: best = (e, TY)
    TY = best[1]
    patch = pd[y0 + TY:y1 + TY, hx0 + TX:hx1 + TX].copy()
    for k in range(3):   # feather into the untouched boundary rows
        w = (k + 1) / 4
        patch[k] = w * patch[k] + (1 - w) * a[y0 - 1, hx0:hx1]
        patch[-1 - k] = w * patch[-1 - k] + (1 - w) * a[y1, hx0:hx1]
    # rows 475-482 of the hole hide the bottom of the 'coracle' plate (its border runs level at y~479-480 and is
    # visible at x 457-460 between the old houseboat end and the cutter top): continue those rows level from x 457-460
    top = a[y0:CT[1] - 1, 457:461].mean(1)            # (rows, 3)
    patch[:CT[1] - 1 - y0] = top[:, None, :]
    k = CT[1] - 1 - y0; patch[k] = 0.5 * patch[k] + 0.5 * top[-1]   # 1-row blend into the rim patch
    o[y0:y1, hx0:hx1] = patch
    # 3. paste plate shifted, then cutter on top untouched
    o[y0:y1, x0 + DX:x1 + DX] = plate
    cx0, cy0, cx1, cy1 = CT
    o[cy0:cy1, cx0:cx1] = a[cy0:cy1, cx0:cx1]
    Image.fromarray(o.round().astype(np.uint8)).save(os.path.join(out, f'p{n:02d}.png'))  # PNG: lossless, pixels outside the box stay the decoded stamped pixels
    diff = np.abs(o - a).sum(2) > 0; ys, xs = np.nonzero(diff)
    LOG.append(f'P{n}: donor P{7 if n in (8, 9) else 12} gain {np.round(gain,3).tolist()} off {np.round(off, 1).tolist()}; TY {TY}; changed box x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}')
print('\n'.join(LOG))

# ---- v7 look note (consolidation_v6 comic −0.05): "P7–P9 long arrows greener than frame" ----
# Measured (median of dark teal stroke pixels, flower box x 450-1000 y 60-300): P8/P9 panel (30,74,57) vs their own
# player frame groundtruth/v1 (28,72,74) = blue 17 low = greener; P7 (31,77,71) vs (28,72,73). Fix by code: per-channel
# mean/std transfer of the stroke pixels (only those, soft mask) in the flower box toward the frame's stroke statistics.
from PIL import ImageFilter
GT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'groundtruth', 'v1')
def strokes(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # teal fan strokes only: fresh_check_v15 found the green 'coracle' arrow (30,117,66) caught too → require b/g > 0.65
    return (g > r + 25) & (g < 170) & (b < g + 40) & (r < 120) & (b > 0.65 * g)
BOX = (100, 20, 1000, 480)
for n in (7, 8, 9):
    pth = os.path.join(out, f'p{n:02d}.png') if os.path.exists(os.path.join(out, f'p{n:02d}.png')) else os.path.join(src, f'p{n:02d}.jpg')
    a = np.asarray(Image.open(pth).convert('RGB')).astype(float)
    f = np.asarray(Image.open(os.path.join(GT, f'p{n:02d}.jpg')).convert('RGB').resize((a.shape[1], a.shape[0]))).astype(float)
    x0, y0, x1, y1 = BOX
    A = a[y0:y1, x0:x1]; Fm = f[y0:y1, x0:x1]
    ma = strokes(A); mf = strokes(Fm)
    sa, sf = A[ma], Fm[mf]
    mu_a, sd_a, mu_f, sd_f = sa.mean(0), sa.std(0) + 1e-6, sf.mean(0), sf.std(0)
    T = np.clip((A - mu_a) / sd_a * sd_f + mu_f, 0, 255)
    w = np.asarray(Image.fromarray((ma * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(float)[..., None] / 255
    o = a.copy(); o[y0:y1, x0:x1] = A * (1 - w) + T * w
    Image.fromarray(o.round().astype(np.uint8)).save(os.path.join(out, f'p{n:02d}.png'))
    nb = strokes(o[y0:y1, x0:x1]); print(f'P{n} arrows: panel median {np.median(sa,0).tolist()} -> {np.median(o[y0:y1, x0:x1][nb],0).tolist()} (frame {np.median(sf,0).tolist()})')

# ---- fresh_check_v17: on P8/P9 the short green ray down to 'coracle' is teal in the stamped art (frame: green,
# x 480-491, y ~298-441; panels_v5 had 0 green pixels there already). Recolour by code: stroke pixels of the panel that
# lie on the frame's green-ray mask (dilated 2 px) take the frame's green statistics (mean/std transfer, soft mask).
def green(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (g > 95) & (g > r + 45) & (b < 0.65 * g) & (r < 90)
for n in (8, 9):
    pth = os.path.join(out, f'p{n:02d}.png')
    a = np.asarray(Image.open(pth).convert('RGB')).astype(float)
    f = np.asarray(Image.open(os.path.join(GT, f'p{n:02d}.jpg')).convert('RGB').resize((a.shape[1], a.shape[0]))).astype(float)
    gm = green(f)
    gmd = np.asarray(Image.fromarray((gm * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    st = gmd & (g > r + 20) & (r < 130) & (g < 200)
    sa, sf = a[st], f[gm]
    T = np.clip((a - sa.mean(0)) / (sa.std(0) + 1e-6) * sf.std(0) + sf.mean(0), 0, 255)
    w = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(float)[..., None] / 255
    o = a * (1 - w) + T * w
    Image.fromarray(o.round().astype(np.uint8)).save(pth)
    print(f'P{n} coracle ray: {int(st.sum())} px -> median {np.median(o[st], 0).round().tolist()} (frame green {np.median(sf, 0).tolist()}); green px now {int(green(o).sum())}')
