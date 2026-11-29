#!/usr/bin/env python3
"""Cut an object out of a delivered plate into its own RGBA image (video-agnostic).

    python3 tools/cutout.py <plate> <out.png> --frame 1000x562.5 --poly "x,y x,y ..." [--feather 1.5]

The plate fills the reference frame (world units, as a unit's world plate does); the polygon is in those units.
Output: the polygon's bounding box at the plate's full resolution, alpha 1 inside the polygon, 0 outside, with the
edge softened by `feather` plate pixels (anti-aliasing, so the cut-out sits on the plate without a halo). It prints
the box in world units, which is where the cut-out must be drawn to land exactly on its source pixels.

Use: an object in a photographed plate that has to move (the board's own eraser lifted from its rail) is the same
object, cut from the same pixels, so it never swaps for a different-looking asset at the moment it moves (I1, I7).
The plate is not changed; the spot it leaves is covered by a clone patch of the same plate.
"""
import argparse, json
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('plate'); ap.add_argument('out')
ap.add_argument('--frame', default='1000x562.5'); ap.add_argument('--poly', required=True); ap.add_argument('--feather', type=float, default=1.5)
a = ap.parse_args()
FW, FH = (float(v) for v in a.frame.split('x'))
im = Image.open(a.plate).convert('RGBA'); W, H = im.size; sx, sy = W / FW, H / FH
pts = [tuple(float(v) for v in p.split(',')) for p in a.poly.split()]
x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts); x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
pad = 2 + int(a.feather * 2)                                     # room for the soft edge, in plate pixels
X0, Y0 = int(x0 * sx) - pad, int(y0 * sy) - pad; X1, Y1 = int(x1 * sx) + pad + 1, int(y1 * sy) + pad + 1
SS = 4                                                            # supersampled polygon for a clean edge
mask = Image.new('L', ((X1 - X0) * SS, (Y1 - Y0) * SS), 0)
ImageDraw.Draw(mask).polygon([((x * sx - X0) * SS, (y * sy - Y0) * SS) for x, y in pts], fill=255)
mask = mask.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
if a.feather > 0: mask = mask.filter(ImageFilter.GaussianBlur(a.feather / 2))
cut = im.crop((X0, Y0, X1, Y1)); cut.putalpha(mask); cut.save(a.out, optimize=True)
box = [round(X0 / sx, 3), round(Y0 / sy, 3), round((X1 - X0) / sx, 3), round((Y1 - Y0) / sy, 3)]
print(json.dumps({'out': a.out, 'px': [X1 - X0, Y1 - Y0], 'world_box': box}))
