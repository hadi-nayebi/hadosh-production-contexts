#!/usr/bin/env python3
"""Unit 6 v1 panels (copied from unit-05/grade_v1_u05.py: align + low-frequency colour transfer + object-mask keep).
GEN panels: comic (newest accepted call in comic_v1/ for the panel's source) aligned to the panel's OWN nocap frame by edge
correlation, then out = comic + blur(frame) - blur(comic); comic kept only inside a dilated object mask of the frame (arrows, labels,
chips, wireframes), outside = the frame's soft background. RESTORE (v1, new for Unit 6): every word label / name chip / ceramic box
visible in the panel (exact boxes from the staging JSON nodes, + pad) is copied back pixel-exact from the panel's own nocap frame,
so no word is ever redrawn by the generator. CODE panels: deterministic soft cel pass of the nocap frame (styled()).
Writes panels_v1/pNN.jpg (unlettered; balloons are placed by build_pdf_u06.py). usage: grade_v1_u06.py [panel ...]"""
import os, glob, json, sys, numpy as np
from PIL import Image, ImageFilter, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'panels_v1'); os.makedirs(OUT, exist_ok=True)
W, HH, R = 1280, 720, 16
NC = lambda n: Image.open(os.path.join(H, 'groundtruth/v1/nocap_p', f'p{n:02d}.jpg')).convert('RGB').resize((W, HH))
def edges(im): return np.asarray(im.convert('L').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2)), float)
def align(fr, pa):
    fe, pe = edges(fr), edges(pa); A = fe[60:660, 60:1220]; best = (-9, 0, 0, 1.0, None)
    for sc in (1.0, 0.97, 0.94, 0.9, 0.87):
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
def soft(fr): return np.asarray(fr.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.SMOOTH), float)
def styled(fr):
    """v1d fix (fresh_check_v1.md Recheck v1d): posterize only bright strokes (lum>90; the soft origin glow is never banded),
    soft ink outline (x0.75) only, and every thin light line / leader is put back by lighten (max) from the frame."""
    sm = fr.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.SMOOTH)
    po = np.asarray(Image.blend(sm, ImageOps.posterize(sm, 4), 0.5), float)
    lum = np.asarray(fr.convert('L'), float); bg = np.asarray(fr.convert('L').filter(ImageFilter.GaussianBlur(7)), float)
    a = np.where((lum > 90)[..., None], po, soft(fr))
    e = np.asarray(fr.convert('L').filter(ImageFilter.FIND_EDGES), float)
    ink = ((e > 38) & (lum < bg))[..., None]
    a = np.where(ink, a * 0.75, a)
    line = ((lum - bg) > 6)[..., None]
    a = np.where(line, np.maximum(a, np.asarray(fr, float)), a)
    return a.clip(0, 255)
RB = json.load(open(os.path.join(H, 'restore_boxes_v1.json')))   # panel -> [[x,y,w,h], ...] (staging JSON node boxes, film px)
def restore(o, fr, n, pad=8):
    a = np.asarray(fr, float); o = o.copy()
    for x, y, w, h in RB.get(str(n), []):
        x0, y0 = max(0, int(x - pad)), max(0, int(y - pad)); x1, y1 = min(W, int(x + w + pad)), min(HH, int(y + h + pad))
        o[y0:y1, x0:x1] = a[y0:y1, x0:x1]
    return o
def gen(n, src):
    fr = NC(n); fs = sorted(glob.glob(os.path.join(H, 'comic_v1', f'media-generation-u06-{src}-*.jpg')), key=os.path.getmtime)
    if not fs: return f'p{n:02d} MISSING comic {src}'
    pa = Image.open(fs[-1]).convert('RGB').resize((W, HH), Image.LANCZOS); pa, s, dx, dy, sc = align(fr, pa)
    bf = np.asarray(fr.filter(ImageFilter.GaussianBlur(R)), float); bp = np.asarray(pa.filter(ImageFilter.GaussianBlur(R)), float)
    o = (np.asarray(pa, float) + bf - bp).clip(0, 255)
    e = np.asarray(fr.convert('L').filter(ImageFilter.FIND_EDGES), float)
    m = Image.fromarray(((e > 22) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4))
    m = (np.asarray(m, float) / 255)[..., None]
    o = o * m + soft(fr) * (1 - m)
    if n in STRICT:   # fresh_check_v1: generator doubled/smeared thin arrows, darkened leaders, invented origin rings -> thin structure back from the frame
        lum = np.asarray(fr.convert('L'), float); bg = np.asarray(fr.convert('L').filter(ImageFilter.GaussianBlur(7)), float)
        sat = np.asarray(fr.convert('HSV'), float)[..., 1]
        lm = ((lum - bg > 14) | ((sat > 70) & (lum > 45)))
        lm = Image.fromarray((lm * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
        lm = (np.asarray(lm, float) / 255)[..., None]
        o = o * (1 - lm) * 0.0 + o * (1 - lm) + np.asarray(fr, float) * lm
        # away from frame structure: frame background, so nothing invented survives (rings, discs, sparkles)
        far = Image.fromarray((((lum - bg) > 6) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
        far = (np.asarray(far, float) / 255)[..., None]
        o = o * far + soft(fr) * (1 - far)
    o = restore(o, fr, n)
    fa = np.asarray(fr, float)
    for x0, y0, x1, y1 in PATCH.get(n, []): o[y0:y1, x0:x1] = fa[y0:y1, x0:x1]
    Image.fromarray(o.astype('uint8')).save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=93)
    return f'p{n:02d} GEN' + (' PATCH' if n in PATCH else '') + (' STRICT' if n in STRICT else '') + f' src={os.path.basename(fs[-1])[:46]} align s={s:.2f} dx={dx} dy={dy} scale={sc} restored {len(RB.get(str(n), []))} boxes'
STRICT = {1, 4, 9, 10, 11, 12, 13}
# recheck v1b (fresh_check_v1.md): residual generator ghosts -> these rects copied back pixel-exact from the panel's own frame (x0,y0,x1,y1)
PATCH = {1: [(546, 500, 606, 536)], 4: [(630, 505, 674, 556), (608, 196, 656, 252), (556, 488, 604, 532)],
         12: [(655, 262, 745, 335), (770, 172, 836, 215), (835, 122, 881, 161)], 13: [(840, 138, 950, 184), (1185, 182, 1208, 235)],
         19: [(262, 494, 297, 528)]}   # fresh_check_v1.md OFF/MISSING panels (thin-structure restore)
PLAN = json.load(open(os.path.join(H, 'panel_plan_v1.json')))   # panel -> 'code' | '<src id>'
ONLY = {int(x) for x in sys.argv[1:]}; LOG = []
for k, how in PLAN.items():
    n = int(k)
    if ONLY and n not in ONLY: continue
    if how == 'code':
        fr = NC(n); o = restore(styled(fr), fr, n)
        Image.fromarray(o.astype('uint8')).save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=93); LOG.append(f'p{n:02d} CODE soft cel pass of nocap frame')
    else: LOG.append(gen(n, how))
json.dump(PLAN, open(os.path.join(H, 'panel_sources_v1.json'), 'w'), indent=1)
print('\n'.join(LOG))
