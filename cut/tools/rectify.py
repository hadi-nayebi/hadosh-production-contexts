#!/usr/bin/env python3
"""Rectify a photographed object to a frontal view: map four source points (a face of the object, measured on the
image) to a rectangle with a homography, so the object sits level on a frontal surface (r4 #1: the radio was shot
from a low three-quarter angle and looked tilted on the sill). The same transform applies to every overlay drawn
in that image's space (dial glow, needle), so they stay registered.

    python3 tools/rectify.py SRC_QUAD DST_QUAD in.png out.png [in2.png out2.png ...]
    quads are 'x,y;x,y;x,y;x,y' in TL, TR, BR, BL order, in source pixels
"""
import sys, numpy as np
from PIL import Image

def quad(s): return [tuple(map(float, p.split(','))) for p in s.split(';')]

def coeffs(dst, src):
    # PIL wants the map from output (dst) pixels back to input (src) pixels
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.linalg.solve(np.array(A), np.array(b)).tolist()

if __name__ == '__main__':
    src, dst = quad(sys.argv[1]), quad(sys.argv[2]); c = coeffs(dst, src)
    files = sys.argv[3:]
    for i in range(0, len(files), 2):
        im = Image.open(files[i]).convert('RGBA')
        im.transform(im.size, Image.PERSPECTIVE, c, Image.BICUBIC).save(files[i + 1])
        print('wrote', files[i + 1])
