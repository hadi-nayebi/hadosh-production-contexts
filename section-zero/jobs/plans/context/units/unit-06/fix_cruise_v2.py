#!/usr/bin/env python3
"""Unit 6 v2 (Hadi 2026-12-13 03:07): "a few images are missing the cruise ship: two arrows in the house direction, houseboat + cruise ship".
Staying-aboard group = TWO yellow arrows (B061 line 3 'A cruise ship and a houseboat both make room...'; P13 film frame shows both).
P10/P11/P12: comic shows ONE yellow arrow -> the existing arrow IS the cruise-ship arrow (pixel-matches P13's upper-left arrow); add the HOUSEBOAT arrow lower-right (P13 tip ~936,151) and re-point the P10/P11 'houseboat' label leader to it (fresh check v2 + recheck v2b).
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
    d.line([a, (sx, sy)], fill=EDGE, width=w+2); d.polygon([(x+ux*1.5, y+uy*1.5) for x, y in tri], fill=EDGE)
    d.line([a, (sx, sy)], fill=FILL, width=w); d.polygon(tri, fill=FILL)
def relead(im):
    d = ImageDraw.Draw(im)
    d.line([(974, 102), (917, 126)], fill=(7, 12, 16), width=7)      # paint out old leader (label -> cruise-ship tip), stops short of the arrowhead
    from PIL import ImageFilter                                         # recheck v2c: old-leader stub + smear off the cruise-ship head (head ends x<=911, untouched)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle([913, 114, 944, 138], fill=255); ImageDraw.Draw(m).polygon([(912, 132), (913, 120), (919, 120), (919, 134)], fill=255); m = m.filter(ImageFilter.GaussianBlur(1.2))
    im.paste(Image.new('RGB', im.size, (7, 12, 16)), (0, 0), m); d = ImageDraw.Draw(im)
    d.line([(975, 102), (945, 146)], fill=(138, 149, 143), width=2)   # new leader -> houseboat tip, leader colour measured from the frame
def unlabel_line(im):
    # recheck v2d: P11's comic art (already in v1) carries the old leader THROUGH the 'houseboat' label. P10 and P11 share the same
    # comic source (s10) and the label is restored pixel-exact from the frame in both, so P11's label box (x 920-1188, y 38-100)
    # is replaced by P10's clean one (only ~111 px differ = the line).
    ref = Image.open(os.path.join(S, 'p10.jpg')).convert('RGB')
    im.paste(ref.crop((920, 38, 1189, 101)), (920, 38))
CH = {}
for n in (10, 11, 12):
    im = Image.open(os.path.join(D, f'p{n:02d}.jpg')).convert('RGB'); arrow(im, (637, 360), (938, 152))
    if n in (10, 11): relead(im)
    if n == 11: unlabel_line(im)
    im.save(os.path.join(D, f'p{n:02d}.jpg'), quality=95)
    CH[n] = 'second Staying-aboard arrow added (cruise ship + houseboat), houseboat arrow added lower-right (P13 geometry, tip ~936,151); the existing arrow is the cruise-ship arrow' + (' ; houseboat label leader re-pointed to the new arrow' if n in (10, 11) else '')
# P18/P19 checked at 3x zoom: BOTH yellow arrowheads already present (stacked, as in the film frame) -> unchanged (adding one made three).
for k, v in CH.items(): print(f'P{k}: {v}')
