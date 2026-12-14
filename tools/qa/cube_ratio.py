"""Measure drawn cube extents in a still by colour and print the width and height ratio of two cubes.
usage: cube_ratio.py PNG --a amber --b cream [--box x0 y0 x1 y1] [--truth 0.454]"""
import sys, argparse, numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('png'); ap.add_argument('--a', default='amber'); ap.add_argument('--b', default='cream')
ap.add_argument('--abox', nargs=4, type=int); ap.add_argument('--bbox', nargs=4, type=int); ap.add_argument('--truth', type=float)
a = ap.parse_args(); im = np.asarray(Image.open(a.png).convert('RGB')).astype(int); R, G, B = im[..., 0], im[..., 1], im[..., 2]
masks = {'amber': (R > 140) & (G > 60) & (G < 170) & (B < 90) & (R - B > 90), 'cream': (R > 190) & (G > 180) & (B > 150) & (R - B < 70)}
def ext(m, box):
    x0, y0, x1, y1 = box; m = m[y0:y1, x0:x1]; cols = np.where(m.sum(0) >= 3)[0]; rows = np.where(m.sum(1) >= 3)[0]
    return (cols[-1] - cols[0] + 1, rows[-1] - rows[0] + 1, x0 + cols[0], x0 + cols[-1], y0 + rows[0], y0 + rows[-1])
A = ext(masks[a.a], a.abox); Bx = ext(masks[a.b], a.bbox)
w, h = Bx[0] / A[0], Bx[1] / A[1]
print(f'{a.a} {A}  {a.b} {Bx}  width ratio {w:.3f}  height ratio {h:.3f}' + (f'  truth {a.truth}  worst error {max(abs(w-a.truth), abs(h-a.truth)):.3f}' if a.truth else ''))
