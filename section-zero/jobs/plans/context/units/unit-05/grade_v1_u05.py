#!/usr/bin/env python3
"""Unit 5 v1 panels (copied from unit-04/grade_v1_u04.py: align + low-frequency colour transfer; teal/rim steps dropped, no tray here).
GEN panels: comic (newest accepted call in comic_v1/) aligned to the panel's OWN nocap frame by edge correlation, then
out = comic + blur(frame) - blur(comic): background haze, glow position/size and void colour follow the frame, ink/cel detail stays.
CODE panels: deterministic cel pass of the panel's own nocap frame (styled()). HINGE: Unit 4 P10 panel (same moment, see PROMPTS.md).
Writes panels_v1/pNN.jpg (unlettered; balloons are placed by build_pdf_u05.py)."""
import os, glob, json, shutil, numpy as np
from PIL import Image, ImageFilter, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'panels_v1'); os.makedirs(OUT, exist_ok=True)
W, HH, R = 1280, 720, 16
NC = lambda n: Image.open(os.path.join(H, 'groundtruth/v1/nocap_p', f'p{n:02d}.jpg')).convert('RGB').resize((W, HH))
def edges(im): return np.asarray(im.convert('L').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2)), float)
def align(fr, pa):
    fe, pe = edges(fr), edges(pa); A = fe[60:660, 60:1220]; best = (-9, 0, 0, 1.0)
    for sc in (1.0, 0.95, 0.9, 0.87, 0.84):
        ps = pa.resize((round(W * sc), round(HH * sc)), Image.LANCZOS); can = Image.new('RGB', (W, HH), (6, 10, 16))
        ox, oy = (W - ps.size[0]) // 2, (HH - ps.size[1]) // 2; can.paste(ps, (ox, oy)); ce = edges(can)
        for dy in range(-30, 31, 3):
            for dx in range(-30, 31, 3):
                B = ce[60 + dy:660 + dy, 60 + dx:1220 + dx]
                s = ((A - A.mean()) * (B - B.mean())).sum() / (A.std() * B.std() * A.size + 1e-9)
                if s > best[0]: best = (s, dx, dy, sc, can)
    s, dx, dy, sc, can = best
    sh = Image.new('RGB', (W, HH), (6, 10, 16)); sh.paste(can, (-dx, -dy))
    return sh, s, dx, dy, sc
def styled(fr):
    sm = fr.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.SMOOTH)
    po = Image.blend(sm, ImageOps.posterize(sm, 4), 0.5)
    e = np.asarray(fr.convert('L').filter(ImageFilter.FIND_EDGES), float)
    a = np.asarray(po, float); ink = (e > 38)[..., None]
    a = np.where(np.asarray(fr.convert('L'))[..., None] < 40, soft(fr), a)   # dark void/background stays soft (no hard posterize ovals)
    return Image.fromarray(np.where(ink, a * 0.55, a).clip(0, 255).astype('uint8'))
def soft(fr):
    """background pass: median + light smooth only (no posterize) so the navy haze and glows stay soft (fresh check v1 look note)."""
    return np.asarray(fr.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.SMOOTH), float)
def gen(n, src):
    fr = NC(n); f = sorted(glob.glob(os.path.join(H, 'comic_v1', f'media-generation-u05-{src}-*.jpg')), key=os.path.getmtime)[-1]
    pa = Image.open(f).convert('RGB').resize((W, HH), Image.LANCZOS); pa, s, dx, dy, sc = align(fr, pa)
    bf = np.asarray(fr.filter(ImageFilter.GaussianBlur(R)), float); bp = np.asarray(pa.filter(ImageFilter.GaussianBlur(R)), float)
    o = (np.asarray(pa, float) + bf - bp).clip(0, 255)
    # fresh check v1 fix: the comic may only carry ink on the frame's OWN objects (arrows, boats, origin dot). Outside a dilated
    # object mask of the nocap frame, the panel is the frame's soft background (glow, haze) -> removes invented discs/bands/rectangles.
    e = np.asarray(fr.convert('L').filter(ImageFilter.FIND_EDGES), float)
    m = Image.fromarray(((e > 22) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4))
    m = (np.asarray(m, float) / 255)[..., None]
    o = o * m + soft(fr) * (1 - m)
    if src == 'p14-v1b':  # fresh check v2: disc remnant of the shared fan comic near the pink tip / P14 far-glow rim -> own frame there
        x0, y0, x1, y1 = 440, 170, 530, 255
        o[y0:y1, x0:x1] = np.asarray(styled(fr), float)[y0:y1, x0:x1]
    Image.fromarray(o.astype('uint8')).save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=93)
    return f'p{n:02d} GEN src={os.path.basename(f)[:44]} align s={s:.2f} dx={dx} dy={dy} scale={sc}'
PLAN = {1: 'hinge', **{n: 'code' for n in (2, 3, 4, 5, 6, 7, 8, 9, 15, 21, 22, 23, 24, 25)},
        16: 'p16-v2l', 17: 'p16-v2l', 18: 'p18-v2l', 19: 'p19-v2l', 20: 'p20-v2l',
        10: 'p14-v1b', 11: 'p14-v1b', 12: 'p14-v1b', 13: 'p14-v1b', 14: 'p14-v1b', 26: 'p26-v1', 27: 'p27-v1'}
LOG = []
import sys
ONLY = {int(x) for x in sys.argv[1:]}
for n, how in PLAN.items():
    if ONLY and n not in ONLY: continue
    if how == 'hinge':
        shutil.copy(os.path.join(H, '..', 'unit-04', 'panels_v1', 'p10.jpg'), os.path.join(OUT, 'p01.jpg')); LOG.append('p01 HINGE = unit-04/panels_v1/p10.jpg')
    elif how == 'code':
        styled(NC(n)).save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=93); LOG.append(f'p{n:02d} CODE cel pass of nocap frame')
    else:
        LOG.append(gen(n, how))
json.dump(PLAN, open(os.path.join(H, 'panel_sources_v1.json'), 'w'), indent=1)
print('\n'.join(LOG))
