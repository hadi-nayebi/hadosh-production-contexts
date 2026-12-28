"""Measures for the bible's texture minimums (the v3 reviewer's method, section 2.2 and 6.5):
  fine grain  = std(L - blur3(L)) / mean(L)   over a region (L = relative luminance)
  mid relief  = std(blur3(L) - blur20(L)) / mean(L)
  lit/shade   = median L of a lit region / median L of a shaded region of the same material
  contrast    = WCAG ratio of a glyph core against its 2-6 px ring (95th percentile behind light text)
usage: python3.13 measure_skin.py IMAGE x0 y0 x1 y1 [name] ...   (regions as quadruples, name optional)
"""
import sys
import json
import numpy as np
from PIL import Image, ImageFilter


def lum(img):
    a = np.asarray(img.convert('RGB'), float)/255.0
    a = np.where(a <= 0.04045, a/12.92, ((a+0.055)/1.055)**2.4)
    return 0.2126*a[..., 0]+0.7152*a[..., 1]+0.0722*a[..., 2]


def blur(L, r):
    im = Image.fromarray(np.clip(L*65535, 0, 65535).astype(np.uint16).astype(np.int32), mode='I')
    im = Image.fromarray((L*255).clip(0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), float)/255.0


def skin(path, box):
    img = Image.open(path)
    L = lum(img)
    Lb3 = blur_f(L, 1.5)
    Lb20 = blur_f(L, 10.0)
    x0, y0, x1, y1 = box
    m = L[y0:y1, x0:x1].mean()
    fine = (L-Lb3)[y0:y1, x0:x1].std()/m
    mid = (Lb3-Lb20)[y0:y1, x0:x1].std()/m
    return dict(mean_L=round(float(m), 4), fine_pct=round(100*float(fine), 2), mid_pct=round(100*float(mid), 2))


def blur_f(L, sigma):
    """float gaussian blur via separable numpy convolution (no 8-bit quantisation)"""
    r = int(3*sigma)+1
    x = np.arange(-r, r+1)
    k = np.exp(-x*x/(2*sigma*sigma)); k /= k.sum()
    P = np.pad(L, r, mode='edge')
    A = np.apply_along_axis(lambda v: np.convolve(v, k, mode='valid'), 1, P)
    B = np.apply_along_axis(lambda v: np.convolve(v, k, mode='valid'), 0, A)
    return B


if __name__ == '__main__':
    path = sys.argv[1]
    vals = sys.argv[2:]
    out = {}
    i = 0
    while i+3 < len(vals):
        box = tuple(int(v) for v in vals[i:i+4])
        name = vals[i+4] if i+4 < len(vals) and not vals[i+4].lstrip('-').isdigit() else f'r{i//4}'
        out[name] = skin(path, box)
        i += 5 if name == (vals[i+4] if i+4 < len(vals) else None) else 4
    print(json.dumps(out, indent=1))
