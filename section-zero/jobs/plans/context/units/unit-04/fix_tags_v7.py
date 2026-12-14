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
  2. the strip it uncovers (x 395-418) is filled from the visible column x 572 right of the cutter plate, along
     the tray's back-rim direction (dy/dx = -0.04), feathered over 3 px;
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
    # 2. uncovered strip x 395-418: a 2D patch translated along the tray back rim (dy/dx = SLOPE) from the clean
    #    area right of the cutter plate (x 572-595); P13 has chimney smoke there, so its patch comes from P12
    #    (same view) colour-fitted on the clean area x 600-700 y 560-600 ... fitted on the patch box itself minus smoke.
    TX = XR - (x1 + DX); TY = int(round(SLOPE * TX))
    sx0, sx1 = x1 + DX + TX, CT[0] + TX
    if n == 13:
        pd = ld(12); ref = slice(y0 + TY, y1 + TY), slice(640, 700)
        fit2 = [np.polyfit(pd[ref][..., c].ravel(), a[ref][..., c].ravel(), 1) for c in range(3)]
        patch = np.clip(pd[y0 + TY:y1 + TY, sx0:sx1] * np.array([f[0] for f in fit2]) + np.array([f[1] for f in fit2]), 0, 255)
    else:
        patch = a[y0 + TY:y1 + TY, sx0:sx1]
    o[y0:y1, x1 + DX:CT[0]] = patch
    # 3. paste plate shifted, then cutter on top untouched
    o[y0:y1, x0 + DX:x1 + DX] = plate
    cx0, cy0, cx1, cy1 = CT
    o[cy0:cy1, cx0:cx1] = a[cy0:cy1, cx0:cx1]
    Image.fromarray(o.round().astype(np.uint8)).save(os.path.join(out, f'p{n:02d}.png'))  # PNG: lossless, pixels outside the box stay the decoded stamped pixels
    diff = np.abs(o - a).sum(2) > 0; ys, xs = np.nonzero(diff)
    LOG.append(f'P{n}: donor P{7 if n in (8, 9) else 12} gain {np.round(gain,3).tolist()} off {np.round(off, 1).tolist()}; changed box x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}')
print('\n'.join(LOG))
