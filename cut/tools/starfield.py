#!/usr/bin/env python3
"""A night-sky star plate for space shots (r4 #52: the Earth sat on flat black, over half the frame empty).
Star counts per magnitude follow roughly N(<m) ~ 10^(0.45 m) (the visible-star count rises ~2.8x per magnitude); each
star is a small gaussian with a slight colour temperature spread; a faint diagonal band stands in for the Milky Way.
    python3 tools/starfield.py out.png [width height seed]"""
import sys, numpy as np
from PIL import Image
out = sys.argv[1]; Wd, Ht = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (3840, 2160); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 7
r = np.random.default_rng(seed); img = np.zeros((Ht, Wd, 3), np.float32)
yy, xx = np.mgrid[0:Ht, 0:Wd].astype(np.float32)
band = np.exp(-((xx * 0.35 - yy + Ht * 0.1) / (Ht * 0.22)) ** 2)            # a soft diagonal band
noise = np.asarray(Image.fromarray((r.random((Ht // 64, Wd // 64)) * 255).astype(np.uint8)).resize((Wd, Ht), Image.BICUBIC), np.float32) / 255
img += (band * (0.010 + 0.006 * noise))[..., None] * np.array([0.75, 0.8, 1.0])
temps = np.array([[1.0, 0.85, 0.7], [1.0, 0.95, 0.9], [0.95, 0.97, 1.0], [0.8, 0.88, 1.0]])
for mag in range(1, 8):
    n = int(1.2 * 10 ** (0.45 * mag) * Wd * Ht / (3840 * 2160))
    bright = 1.4 * 10 ** (-0.32 * (mag - 1)); sig = max(0.6, 2.2 - 0.25 * mag)
    xs = r.uniform(0, Wd, n); ys = r.uniform(0, Ht, n)
    inband = r.random(n) < 0.35
    ys[inband] = np.clip(xs[inband] * 0.35 + Ht * 0.1 + r.normal(0, Ht * 0.12, inband.sum()), 0, Ht - 1)
    for x, y in zip(xs, ys):
        c = temps[r.integers(0, 4)] * bright * r.uniform(0.6, 1.0); R = int(np.ceil(3 * sig)); x0, y0 = int(x), int(y)
        ya, yb, xa, xb = max(0, y0 - R), min(Ht, y0 + R + 1), max(0, x0 - R), min(Wd, x0 + R + 1)
        g = np.exp(-(((xx[ya:yb, xa:xb] - x) ** 2 + (yy[ya:yb, xa:xb] - y) ** 2) / (2 * sig * sig)))
        img[ya:yb, xa:xb] += g[..., None] * c
Image.fromarray((np.clip(img, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8)).save(out)
print('wrote', out)
