#!/usr/bin/env python3
"""Make printed text on a page image unreadable, keeping it as grey text texture (STANDARDS T4: texture text carries
no information). Pixels darker than the surrounding paper (ink) are blended toward a blurred copy.

    python3 tools/texturize_print.py in.png out.png [--blur 9]
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
a = sys.argv[1:]; src, dst = a[0], a[1]; r = int(a[a.index('--blur') + 1]) if '--blur' in a else 9
im = Image.open(src).convert('RGBA'); A = np.asarray(im).astype(float); rgb = Image.fromarray(A[..., :3].astype(np.uint8))
bl = np.asarray(rgb.filter(ImageFilter.GaussianBlur(r))).astype(float)
paper = np.asarray(rgb.filter(ImageFilter.MaxFilter(15))).astype(float).mean(2)
ink = np.clip((paper - A[..., :3].mean(2) - 12) / 40, 0, 1)[..., None]
A[..., :3] = A[..., :3] * (1 - ink) + bl * ink
Image.fromarray(A.astype(np.uint8), 'RGBA').save(dst); print(f'{src} -> {dst}')
