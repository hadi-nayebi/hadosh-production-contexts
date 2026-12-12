#!/usr/bin/env python3
"""v9 P10 pillar smoothing (fresh_check_v9 LOOK-1). Frame-driven, deterministic: inside the left pillar box
(x0-130, y285-565 @1280), wherever the ground-truth frame itself is flat plaster (low local gradient), the comic's
scratch strokes are replaced by a smooth version whose colour follows the frame; edges the frame has (stool, ledge) stay.
usage: pillar_v9.py <in.jpg> <out.jpg>"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(H, '../..')
src, out = sys.argv[1], sys.argv[2]
pan = Image.open(src).convert('RGB'); W, HH = pan.size; s = W / 1280
frm = Image.open(os.path.join(U, 'groundtruth/v1/p10.jpg')).convert('RGB').resize((W, HH), Image.LANCZOS)
fe = np.asarray(frm.convert('L').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(6 * s)), float)
flat = np.clip((14 - fe) / 8, 0, 1)                       # 1 = frame is flat plaster here
box = np.zeros((HH, W))
# wall only, never the stool (stool box x43-160 y359-528 @1280, visual grounding on gB/p10): above it full pillar, beside it x<38
for bx in [(0, 285, 120, 352), (0, 352, 38, 565)]:
    a0, b0, a1, b1 = [int(v * s) for v in bx]; box[b0:b1, a0:a1] = 1
x0, y0, x1, y1 = [int(v * s) for v in (0, 285, 130, 565)]
box = np.asarray(Image.fromarray((box * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(4 * s)), float) / 255
m = (flat * box)[..., None]
P = np.asarray(pan, float)
sm = np.asarray(pan.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(5 * s)), float)
bS = np.asarray(Image.fromarray(sm.astype('uint8')).filter(ImageFilter.GaussianBlur(20 * s)), float)
bF = np.asarray(frm.filter(ImageFilter.GaussianBlur(20 * s)), float)
smooth = sm + bF - bS                                    # smooth plaster, frame's shading and darkness
o = P * (1 - m) + smooth * m
Image.fromarray(o.clip(0, 255).astype('uint8')).save(out, quality=94)
print('pillar smoothed, mask mean in box %.2f' % (m[y0:y1, x0:x1].mean()))
