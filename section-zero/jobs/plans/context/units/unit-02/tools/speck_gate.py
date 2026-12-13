#!/usr/bin/env python3
"""speck_gate.py <panels_dir> <frames_dir> [names] — refuses a styled panel with isolated marks the frame lacks.
A speck = pixel that stands out from its own 7x7 neighbourhood in the panel (>30 luma) where the frame is locally
flat (<12), grouped into blobs of 3..60 px. Comic outlines follow real frame edges, so they are not counted.
Threshold calibrated on panels the fresh checkers CONFIRMED (fresh_check_v3.md / fresh_recheck2_v3.md)."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
P, F = sys.argv[1], sys.argv[2]; names = sys.argv[3:] or ['p%02d' % i for i in range(1, 27)]
TRAY = (285, 70, 1110, 665); LIM = int(__import__('os').environ.get('SPECK_LIM', '12')); bad = 0
for n in names:
    try: p = np.asarray(Image.open(f'{P}/{n}.jpg').convert('L'), float); f = np.asarray(Image.open(f'{F}/{n}.jpg').convert('L'), float)
    except FileNotFoundError: continue
    x0, y0, x1, y1 = TRAY; p = p[y0:y1, x0:x1]; f = f[y0:y1, x0:x1]
    rp = np.abs(p - ndimage.median_filter(p, 7)); rf = ndimage.maximum_filter(np.abs(f - ndimage.median_filter(f, 7)), 5)
    d = (rp > 30) & (rf < 12)
    lab, nl = ndimage.label(d); sz = ndimage.sum(d, lab, range(1, nl + 1)) if nl else np.array([])
    k = int(((sz >= 3) & (sz <= 60)).sum()); bad += k > LIM
    print(f'{n}: specks {k} {"FAIL" if k > LIM else "ok"}')
print('GATE', 'FAIL' if bad else 'PASS', f'(limit {LIM}/panel)'); sys.exit(1 if bad else 0)
