#!/usr/bin/env python3
"""Unit 2 v2 colour/geometry fidelity pass (deterministic, frame-driven, no generation), Unit 1 grade_v7 method.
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

def soft(fr):
    """frame region with only a light cel flattening (no added ink), so frame text keeps its regular weight"""
    sm = fr.filter(ImageFilter.SMOOTH_MORE)
    return Image.blend(sm, ImageOps.posterize(sm, 5), 0.3)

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
WIDE = {2, 6, 8, 15}  # panels with nothing near the rim: wide frame band removes the comic's invented inner felt border
TAG = (636, 88, 896, 168); CARDS = (14, 310, 262, 556); EIGHT = (944, 1004, 560, 620)
BOARD = (290, 405, 1110, 555)
FELT = {5, 10, 12, 14, 22}  # fresh_check_v2: v1 panels with invented inner bands / speckled felt
PATCH = {20: [BOARD], 22: [BOARD], 8: [(300, 230, 1060, 442)], 19: [(330, 440, 1070, 522), TAG], 3: [(946, 466, 1020, 560), (900, 345, 1075, 405)], 4: [(612, 552, 700, 628)],
         17: [TAG], 18: [TAG], '20a': [TAG], 21: [TAG], '21a': [TAG], 23: [TAG, CARDS], 24: [TAG, CARDS], 25: [TAG, CARDS, (896, 548, 1004, 628)]}
# exact-content frame patches (Unit 1 v7 method): p08 rule-arm angle, p19 marker position, p03 fading 8, p04 '4' counter,
# 'c. 1600' tag (regular weight, dark green), the leaf/key cards (open trefoil key bow), the '[8]' box
LOG = []
for a in sys.argv[3:]:
    n = int(a) if a.isdigit() else a; nm = f'p{n:02d}' if isinstance(n, int) else f'p{n}'
    fr = Image.open(os.path.join(H, 'groundtruth/v1' if isinstance(n, int) else 'groundtruth/v2', nm + '.jpg')).convert('RGB').resize((W, HH))
    f = sorted(glob.glob(os.path.join(src, f'media-generation-u02-{nm}-v2-*.jpg')))[-1]
    pa = Image.open(f).convert('RGB').resize((W, HH), Image.LANCZOS)
    pa, s, dx, dy = align(fr, pa)
    fa, pa_ = np.asarray(fr, float), np.asarray(pa, float)
    bf = np.asarray(fr.filter(ImageFilter.GaussianBlur(R)), float); bp = np.asarray(pa.filter(ImageFilter.GaussianBlur(R)), float)
    o = (pa_ + bf - bp).clip(0, 255)
    # (3) rim from frame
    box = tray_boxes(fa)
    if box[0] < 200: box = (265, 47, 1130, 684)  # cards at left (P23-P25) fool the green detector; tray is fixed in this unit
    m = np.asarray(ring_mask(box, 104, 6, 20), float)[..., None] / 255
    st = np.asarray(styled(fr), float); so = np.asarray(soft(fr), float)
    o = o * (1 - m) + so * m
    # (3a) plain felt from the frame where the frame itself is plain felt (low local detail), objects stay comic
    if n in FELT:
        g = np.asarray(fr.convert('L'), float); gb = np.asarray(fr.convert('L').filter(ImageFilter.GaussianBlur(3)), float)
        det = np.asarray(Image.fromarray((np.abs(g - gb) * 8).clip(0, 255).astype('uint8')).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4)), float)
        x0, y0, x1, y1 = box; inside = np.zeros_like(g); inside[y0 + 20:y1 - 20, x0 + 20:x1 - 20] = 1
        fm = (inside * (det < 60)).astype('uint8') * 255
        fm = np.asarray(Image.fromarray(fm).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(5)), float)[..., None] / 255
        o = o * (1 - fm) + so * fm
    # (3b) exact-content patches from the frame (Unit 1 v7 method): book corner on every panel + per-panel content fixes
    from PIL import ImageDraw
    pm = Image.new('L', (W, HH), 0); dd = ImageDraw.Draw(pm)
    for bx in [(0, 0, 150, 240)] + PATCH.get(n, []): dd.rectangle(bx, fill=255)
    pm = np.asarray(pm.filter(ImageFilter.GaussianBlur(6)), float)[..., None] / 255
    o = o * (1 - pm) + so * pm
    # (4) teal ink where the frame has teal ink
    r, g, b = fa[..., 0], fa[..., 1], fa[..., 2]
    teal = (g > r + 15) & (g > b + 3) & (g < 140) & (r < 90)
    tm = np.asarray(Image.fromarray((teal * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)), float)[..., None] / 255
    lum = o.mean(axis=2, keepdims=True); dark = (lum < 110).astype(float)
    tealcol = np.array([29, 75, 54], float) * (0.6 + 0.4 * lum / 110)
    w = tm * dark
    o = o * (1 - w) + tealcol * w
    Image.fromarray(o.clip(0, 255).astype('uint8')).save(os.path.join(out, nm + '.jpg'), quality=93)
    LOG.append(f'{nm} align s={s:.2f} dx={dx} dy={dy} tray={box} teal_px={int(teal.sum())}')
print('\n'.join(LOG))
