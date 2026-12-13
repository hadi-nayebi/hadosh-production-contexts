#!/usr/bin/env python3
"""Unit 4 v1 colour fidelity pass (copied from unit-03/grade_v1_u03.py ← unit-02/grade_v2.py: steps 1,2,4 only; rim/patch steps are Unit-2 geometry) (deterministic, frame-driven, no generation), Unit 1 grade_v7 method.
Per redone panel: (1) align the comic to its own ground-truth frame by edge correlation;
(2) low-frequency colour transfer out = panel + blur(frame) - blur(panel), so tray felt, guide wood, rim and table
colours follow the frame while the ink/cel detail stays; (3) the tray rim ring (one sage rim + one dark-green lip in
the frame) is taken from the frame, cel-styled, so the comic never invents extra bands; (4) frame teal-green ink
(numerals, number line, "c. 1600" text, compass) is re-coloured in the comic where the frame has it, so numerals are
never black. usage: grade_v2.py <comic_dir> <out_dir> <n...>"""
import sys, os, glob, numpy as np
from PIL import Image, ImageFilter, ImageOps
H = os.path.dirname(os.path.abspath(__file__))
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
W, HH = 1280, 720

def edges(im): return np.asarray(im.convert('L').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2)), float)

def align(fr, pa):
    fe, pe = edges(fr), edges(pa); A = fe[60:660, 60:1220]; best = (-9, 0, 0)
    for dy in range(-20, 21, 2):
        for dx in range(-20, 21, 2):
            B = pe[60 + dy:660 + dy, 60 + dx:1220 + dx]
            s = ((A - A.mean()) * (B - B.mean())).sum() / (A.std() * B.std() * A.size + 1e-9)
            if s > best[0]: best = (s, dx, dy)
    s, dx, dy = best
    sh = Image.new('RGB', (W, HH)); sh.paste(pa, (-dx, -dy))
    a = np.asarray(sh).copy(); b = np.asarray(pa)
    if dx > 0: a[:, W - dx:] = b[:, W - dx:]
    if dx < 0: a[:, :-dx] = b[:, :-dx]
    if dy > 0: a[HH - dy:] = b[HH - dy:]
    if dy < 0: a[:-dy] = b[:-dy]
    return Image.fromarray(a), s, dx, dy

def styled(fr):
    sm = fr.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.SMOOTH_MORE)
    po = Image.blend(sm, ImageOps.posterize(sm, 4), 0.5)
    e = np.asarray(fr.convert('L').filter(ImageFilter.FIND_EDGES), float)
    a = np.asarray(po, float); ink = (e > 38)[..., None]
    return Image.fromarray(np.where(ink, a * 0.35, a).clip(0, 255).astype('uint8'))

def tray_boxes(fa):
    r, g, b = fa[..., 0], fa[..., 1], fa[..., 2]
    green = (g > r + 2) & (g > b + 8) & (g > 100)
    ys, xs = np.where(green)
    ox0, oy0, ox1, oy1 = np.percentile(xs, 0.5), np.percentile(ys, 0.5), np.percentile(xs, 99.5), np.percentile(ys, 99.5)
    return int(ox0), int(oy0), int(ox1), int(oy1)

def ring_mask(box, inset=40, outset=6, blur=6):
    from PIL import ImageDraw
    x0, y0, x1, y1 = box; m = Image.new('L', (W, HH), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([x0 - outset, y0 - outset, x1 + outset, y1 + outset], 34, fill=255)
    d.rounded_rectangle([x0 + inset, y0 + inset, x1 - inset, y1 - inset], 18, fill=0)
    return m.filter(ImageFilter.GaussianBlur(blur))

R = 16
LOG = []
for a in sys.argv[3:]:
    nm = f'p{int(a):02d}' if a.isdigit() else f'p{a}'
    fr = Image.open(os.path.join(H, 'groundtruth/v1', nm + '.jpg')).convert('RGB').resize((W, HH))
    f = sorted(glob.glob(os.path.join(src, f'media-generation-u04-{nm}-v1*.jpg')), key=os.path.getmtime)[-1]  # newest accepted call (REJECTED-* renamed away)
    pa = Image.open(f).convert('RGB').resize((W, HH), Image.LANCZOS)
    pa, s, dx, dy = align(fr, pa)
    fa, pa_ = np.asarray(fr, float), np.asarray(pa, float)
    bf = np.asarray(fr.filter(ImageFilter.GaussianBlur(R)), float); bp = np.asarray(pa.filter(ImageFilter.GaussianBlur(R)), float)
    o = (pa_ + bf - bp).clip(0, 255)
    r, g, b = fa[..., 0], fa[..., 1], fa[..., 2]
    teal = (g > r + 15) & (g > b + 3) & (g < 140) & (r < 90)
    tm = np.asarray(Image.fromarray((teal * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)), float)[..., None] / 255
    lum = o.mean(axis=2, keepdims=True); dark = (lum < 110).astype(float)
    tealcol = np.array([29, 75, 54], float) * (0.6 + 0.4 * lum / 110)
    w = tm * dark
    o = o * (1 - w) + tealcol * w
    Image.fromarray(o.clip(0, 255).astype('uint8')).save(os.path.join(out, nm + '.jpg'), quality=93)
    LOG.append(f'{nm} src={os.path.basename(f)[:40]} align s={s:.2f} dx={dx} dy={dy} teal_px={int(teal.sum())}')
print('\n'.join(LOG))
