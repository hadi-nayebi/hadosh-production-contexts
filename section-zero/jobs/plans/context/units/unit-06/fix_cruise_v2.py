#!/usr/bin/env python3
"""Unit 6 v2 (Hadi 2026-12-13 03:07): "a few images are missing the cruise ship: two arrows in the house direction, houseboat + cruise ship".
Staying-aboard group = TWO yellow arrows (B061 line 3 'A cruise ship and a houseboat both make room...'; P13 film frame shows both).
P10/P11/P12: comic shows ONE yellow arrow -> add the second, geometry from our own P13 frame (origin 636,360; tips 905,140 + 936,151).
P18/P19 (B064 rotated view): both yellow arrows present, stacked as in the film -> unchanged. Code only, no generator; colours sampled from P13/P18 arrows."""
import os, math, shutil
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, 'panels_v1'); D = os.path.join(H, 'panels_v2'); os.makedirs(D, exist_ok=True)
for f in os.listdir(S): shutil.copy(os.path.join(S, f), os.path.join(D, f))
FILL, EDGE = (236, 201, 108), (150, 112, 44)
def arrow(im, a, b, w=5, head=22):
    d = ImageDraw.Draw(im); (ax, ay), (bx, by) = a, b; L = math.hypot(bx-ax, by-ay); ux, uy = (bx-ax)/L, (by-ay)/L
    sx, sy = bx-ux*head, by-uy*head; px, py = -uy, ux
    tri = [(bx, by), (sx+px*head*.48, sy+py*head*.48), (sx-px*head*.48, sy-py*head*.48)]
    d.line([a, (sx, sy)], fill=EDGE, width=w+3); d.polygon([(x+ux*1.5, y+uy*1.5) for x, y in tri], fill=EDGE)
    d.line([a, (sx, sy)], fill=FILL, width=w); d.polygon(tri, fill=FILL)
CH = {}
for n in (10, 11, 12):
    im = Image.open(os.path.join(D, f'p{n:02d}.jpg')).convert('RGB'); arrow(im, (637, 360), (938, 152)); im.save(os.path.join(D, f'p{n:02d}.jpg'), quality=95)
    CH[n] = 'second Staying-aboard arrow added (cruise ship + houseboat), geometry from P13 frame'
# P18/P19 checked at 3x zoom: BOTH yellow arrowheads already present (stacked, as in the film frame) -> unchanged (adding one made three).
for k, v in CH.items(): print(f'P{k}: {v}')
