#!/usr/bin/env python3
"""Unit 4 v2 panel fixes from fresh_check_v1.md (exact-content patches from OUR frames, the Unit 2 grade_v2 method:
the frame's own pixels are feathered into the comic where the restyle drew content wrong). panels_v1 -> panels_v2.
P4 speedboat hull + orange drop line; P9 invented arrowhead below 'cutter'; P8 = P9 comic (frames 279.33 s vs 282.6 s
differ only in the keepsake card, measured) + card from its frame; P14/P15/P16 = P10 comic (CONFIRMED; frames differ
only by the bracket text, mean |d| 0.44) + bracket from frame; P17 = P14 + right-angle test line from its frame."""
import os, shutil
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); S, D, G = (os.path.join(H, x) for x in ('panels_v1', 'panels_v2', 'groundtruth/v1'))
os.makedirs(D, exist_ok=True)
for f in os.listdir(S): shutil.copy(os.path.join(S, f), os.path.join(D, f))
SZ = (1280, 720)
def patch(dst_img, frame_no, boxes, feather=6):
    fr = Image.open(os.path.join(G, f'p{frame_no:02d}.jpg')).convert('RGB').resize(SZ)
    m = Image.new('L', SZ, 0); d = ImageDraw.Draw(m)
    for b in boxes: d.rectangle([int(b[0] * SZ[0]), int(b[1] * SZ[1]), int(b[2] * SZ[0]), int(b[3] * SZ[1])], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(feather)); return Image.composite(fr, dst_img, m)
op = lambda n: Image.open(os.path.join(D if n != 'v1' else S, f'p{n:02d}.jpg')).convert('RGB').resize(SZ)
save = lambda im, n: im.save(os.path.join(D, f'p{n:02d}.jpg'), quality=93)
save(patch(op(4), 4, [(0.13, 0.05, 0.31, 0.25), (0.358, 0.10, 0.402, 0.875)]), 4)
p9 = patch(op(9), 9, [(0.33, 0.735, 0.46, 0.84)]); save(p9, 9)
save(patch(p9, 8, [(0.70, 0.50, 0.945, 0.75)]), 8)
p14 = patch(op(10), 14, [(0.20, 0.745, 0.53, 0.835)])
for n in (14, 15, 16): save(p14, n)
save(patch(p14, 17, [(0.372, 0.20, 0.415, 0.335)], feather=3), 17)
# P5: background soft again: the frame's own blurred window/shelf pixels wherever the frame has no sharp content above the tray
import numpy as np
fr5 = Image.open(os.path.join(G, 'p05.jpg')).convert('RGB').resize(SZ); a = np.asarray(fr5.convert('L'), float)
m = np.zeros_like(a); m[:, :-1] = np.abs(np.diff(a, axis=1)); m[:-1, :] = np.maximum(m[:-1, :], np.abs(np.diff(a, axis=0)))
sharp = Image.fromarray(((m > 30) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(15))
bg = Image.new('L', SZ, 0); ImageDraw.Draw(bg).rectangle([0, 0, SZ[0], int(0.62 * SZ[1])], fill=255)
mask = Image.fromarray(np.minimum(np.asarray(bg), 255 - np.asarray(sharp)).astype('uint8')).filter(ImageFilter.GaussianBlur(4))
save(patch(Image.composite(fr5, op(5), mask), 5, [(0.13, 0.05, 0.31, 0.25)]), 5)
save(patch(op(7), 7, [(0.30, 0.25, 0.42, 0.70)], feather=4), 7)  # fresh_check_v2: coracle arrow bright green + blue-teal hub from the frame
print('panels_v2 written')
