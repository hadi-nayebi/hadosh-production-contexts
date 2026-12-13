#!/usr/bin/env python3
"""P30 (B035.1, NEW beat, motion PROPOSED, not in the video): the graded P28 panel (frame p30 = p28 = p27, max diff
6/255) + a code-drawn faint warm shimmer rising straight up off the orange speedboat tag, no arrow/line/label
(appendix item 1b). The tag is located from the p30 frame itself (orange pixels), never guessed.
usage: p30_shimmer_v2.py <panels_dir>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); d = sys.argv[1]
fr = np.asarray(Image.open(os.path.join(H, 'groundtruth/v1/p30.jpg')).convert('RGB'), int)
r, g, b = fr[..., 0], fr[..., 1], fr[..., 2]
orange = (r > 200) & (g > 140) & (g < 200) & (b < 130) & (r - b > 90)
ys, xs = np.where(orange)
x0, y0, x1, y1 = np.percentile(xs, 2), np.percentile(ys, 2), np.percentile(xs, 98), np.percentile(ys, 98)
cx = (x0 + x1) / 2
base = Image.open(os.path.join(d, 'p28.jpg')).convert('RGB')
W, HH = base.size
glow = Image.new('L', (W, HH), 0); gd = ImageDraw.Draw(glow)
gd.rounded_rectangle([x0 - 10, y0 - 8, x1 + 10, y1 + 8], 12, fill=120)          # soft warm halo round the tag
for k, (hw, a) in enumerate([(26, 70), (16, 90), (8, 110)]):                     # vertical shimmer column, fading up
    for yy in range(int(y0) - 150, int(y0)):
        t = (y0 - yy) / 150.0; al = int(a * (1 - t) ** 1.5)
        gd.line([cx - hw * (1 - 0.4 * t), yy, cx + hw * (1 - 0.4 * t), yy], fill=max(glow.getpixel((int(cx), yy)), al))
glow = glow.filter(ImageFilter.GaussianBlur(9))
warm = Image.new('RGB', (W, HH), (255, 214, 150))
out = Image.composite(warm, base, glow.point(lambda v: int(v * 0.55)))
out.save(os.path.join(d, 'p30.jpg'), quality=93)
print(f'p30: tag box ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}); shimmer 150 px up from tag top, peak alpha {int(255*0.55*110/255)}/255')
