#!/usr/bin/env python3
"""panels_v4 for Unit 3 storyboard v4 (row 11956).

Base = panels_v2b, the stamped comic set the v4 PDF was built from
(Hadi visual stamp 2026-12-13 00:10). Two held-film panels were
byte-identical copies (p22=p23, p27=p28; groundtruth frames identical),
so panels_v4 counted 31 distinct images for 33 panels. Fix, storyboard
emphasis only, no new content and nothing covered:
- p23 ("Yet both are boats.", hold): soft glow along the existing green
  canoe-hovercraft bar that desc_v4 says stays on.
- p28 (B035): soft orange pulse outline around the speedboat tag, the
  JSON pulse cue on "speedboat" (say-speedboat-b035, 245.98 s) named in
  desc_v4 moves.
Every other panel is copied byte-for-byte. Result: 33 files, 33 distinct.
"""
import os, shutil
from PIL import Image, ImageDraw, ImageFilter

H = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(H, 'panels_v2b'), os.path.join(H, 'panels_v4')
os.makedirs(OUT, exist_ok=True)
for f in sorted(os.listdir(SRC)):
    if f.endswith('.jpg'):
        shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))

# p23: glow along the green canoe-hovercraft bar (between the tags)
im = Image.open(os.path.join(OUT, 'p23.jpg')).convert('RGB')
ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
d.line([(520, 405), (870, 575)], fill=(120, 220, 110, 95), width=24)
ov = ov.filter(ImageFilter.GaussianBlur(12))
im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'), (0, 0))
im.save(os.path.join(OUT, 'p23.jpg'), quality=93)

# p28: pulse outline around the speedboat tag
im = Image.open(os.path.join(OUT, 'p28.jpg')).convert('RGB')
ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
d.rounded_rectangle([552, 538, 718, 588], 14, outline=(255, 140, 30, 230), width=8)
ov = ov.filter(ImageFilter.GaussianBlur(4))
im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'), (0, 0))
im.save(os.path.join(OUT, 'p28.jpg'), quality=93)
print('panels_v4 written:', len([f for f in os.listdir(OUT) if f.endswith('.jpg')]), 'files')
