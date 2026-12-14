#!/usr/bin/env python3
"""UPDF-U02-TWICE-V5 (row 27177): composite the quoted "twice" token (asset plans/jobs/P051-T/twice_token@2x.png,
recoloured to the panels' sampled numeral ink) onto the v3/v4 comic frames P8-P14. Placement = P051-T plan box
[731.5,493,181,47] origin [0.5,1] (centre x822 between numerals 4 x658 and 8 x986, bottom on numeral baseline y540).
Pulse panels (P8 B013 'Eight is twice four', P11 B014 'canoe is twice a yacht', P13 B015 'That twice belongs') get a
soft brass glow + emphasis ticks. P13/P14: thin ink link 4->8 under the numerals with the token on it; P13 word cards dim.
usage: twice_v5.py <src_dir> <out_dir>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = sys.argv[1:3]
INK = (20, 54, 40)                       # numerals sample (30,73,52) gave 4.46:1 avg on the comic felt (<4.5); darkened like P051-T4
FELT = np.array([182, 170, 148])
tok = Image.open(os.path.join(H, '../../../../jobs/P051-T/twice_token@2x.png')).convert('RGBA')
a = tok.split()[3]; tok = Image.new('RGBA', tok.size, INK + (255,)); tok.putalpha(a)
tok = tok.resize((181, 47), Image.LANCZOS)
CX, BOT = 822, 540
TB = (int(CX - 90.5), BOT - 47, int(CX + 90.5), BOT)
def glow(im):
    g = Image.new('L', im.size, 0); d = ImageDraw.Draw(g)
    d.ellipse([TB[0] - 26, TB[1] - 16, TB[2] + 26, TB[3] + 14], fill=150)
    g = g.filter(ImageFilter.GaussianBlur(14))
    im.paste(Image.new('RGB', im.size, (236, 196, 92)), (0, 0), g)
    d = ImageDraw.Draw(im)
    for dx in (-70, -35, 0, 35, 70):       # comic emphasis ticks above the token = the pulse (clear of numerals 4/8)
        x = CX + dx * 0.9
        d.line([x, TB[1] - 4, x + dx * 0.18, TB[1] - 18], fill=(150, 105, 30), width=4)
def link(im):
    d = ImageDraw.Draw(im)
    x0, x1, y0 = 658, 986, 552
    pts = [(x0 + (x1 - x0) * t, y0 + 34 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 60)]
    d.line(pts, fill=INK, width=5, joint='curve')
    d.polygon([(x1 + 2, y0 - 4), (x1 - 16, y0 + 2), (x1 - 6, y0 + 15)], fill=INK)   # arrowhead at 8
    d.line([(x0, y0 - 6), (x0, y0 + 6)], fill=INK, width=5)
def dim_objects(im, box):
    arr = np.asarray(im).astype(float); x0, y0, x1, y1 = box
    sub = arr[y0:y1, x0:x1]; m = (np.abs(sub - FELT).sum(2) > 70).astype(np.uint8) * 255
    mk = Image.fromarray(m).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    k = np.asarray(mk).astype(float)[..., None] / 255 * 0.38
    arr[y0:y1, x0:x1] = sub * (1 - k) + FELT * k
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
PLAN = {8: 'glow', 9: '', 10: '', 11: 'glow', 12: '', 13: 'glow link dim', 14: 'link'}
for n, how in PLAN.items():
    im = Image.open(os.path.join(SRC, f'p{n:02d}.jpg')).convert('RGB')
    if 'dim' in how: im = dim_objects(im, (370, 160, 1090, 410))   # galleon/yacht/'anything' stacks above the rule
    if 'glow' in how: glow(im)
    if 'link' in how: link(im)
    im.paste(tok, (TB[0], TB[1]), tok)
    im.save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=93)
    print('P%d' % n, how or 'token')
# contrast check: token ink vs felt behind it
L = lambda c: sum(w * ((v / 255) / 12.92 if v / 255 <= .04045 else (((v / 255) + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), c))
f = np.asarray(Image.open(os.path.join(SRC, 'p12.jpg')).convert('RGB'))[TB[1]:TB[3], TB[0]:TB[2]].reshape(-1, 3)
lo = f[f.sum(1).argmin()]; avg = f.mean(0)
print('contrast avg %.2f darkest-felt %.2f' % ((L(avg) + .05) / (L(INK) + .05), (L(lo) + .05) / (L(INK) + .05)))
