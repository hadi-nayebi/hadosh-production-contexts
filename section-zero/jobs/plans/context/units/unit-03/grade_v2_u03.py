#!/usr/bin/env python3
"""Unit 3 v2 frame-fidelity pass (Unit 2 grade_v2.py method, adapted to the tilted tray; deterministic, no generation).
Per panel: (1) align comic to its OWN ground-truth frame by edge correlation; (2) low-frequency colour transfer
(out = comic + blur(frame) - blur(comic)); (3) TRAY RIM FROM ITS OWN FRAME: the tray silhouette is segmented from that
frame (non-wood region), and a ring from 10 px outside the silhouette to ~RIMW px inside is replaced by the lightly
cel-flattened frame, so there is never a black outer outline or a second inner bevel; (4) PLAIN FELT + GRID FROM THE
FRAME: inside the tray, every pixel where the frame shows only felt/faint grid (no object, text, line or highlight)
takes the frame, so invented arrowheads, hatch strokes, extra chevrons, end-rings, dark shadow ovals and saturated grid
lines cannot survive; objects keep the comic look; (5) WOOD: comic wood pixels much darker than the frame (black plank
strokes) take the frame; (6) per-panel exact-content frame patches (cards, listed regions) as in Unit 1 v7 / Unit 2 v2;
(7) teal ink where the frame has teal ink.
usage: grade_v2_u03.py <out_dir> <panel>=<comic.jpg> ...   (frame = groundtruth/v1/<panel>.jpg)"""
import sys, os, json, numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W, HH = 1280, 720
RIMW = 46

def edges(im): return np.asarray(im.convert('L').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2)), float)

def align(fr, pa):
    """edge correlation, searched at half resolution (+-20 px full-res in 2 px steps, same grid as Unit 2)"""
    fe = edges(fr.resize((W // 2, HH // 2))); pe = edges(pa.resize((W // 2, HH // 2)))
    A = fe[30:330, 30:610]; A = A - A.mean(); sa = A.std(); best = (-9, 0, 0)
    for dy in range(-10, 11):
        for dx in range(-10, 11):
            B = pe[30 + dy:330 + dy, 30 + dx:610 + dx]
            s = (A * (B - B.mean())).sum() / (sa * B.std() * A.size + 1e-9)
            if s > best[0]: best = (s, 2 * dx, 2 * dy)
    s, dx, dy = best
    sh = Image.new('RGB', (W, HH)); sh.paste(pa, (-dx, -dy))
    a = np.asarray(sh).copy(); b = np.asarray(pa)
    if dx > 0: a[:, W - dx:] = b[:, W - dx:]
    if dx < 0: a[:, :-dx] = b[:, :-dx]
    if dy > 0: a[HH - dy:] = b[HH - dy:]
    if dy < 0: a[:-dy] = b[:-dy]
    return Image.fromarray(a), s, dx, dy

def soft(fr):
    sm = fr.filter(ImageFilter.SMOOTH_MORE)
    return Image.blend(sm, ImageOps.posterize(sm, 5), 0.3)

def mimg(m): return Image.fromarray((np.clip(m, 0, 1) * 255).astype('uint8'))
def marr(im): return np.asarray(im, float) / 255

def tray_mask(fa):
    import scipy.ndimage as nd
    r, g, b = fa[..., 0], fa[..., 1], fa[..., 2]
    wood = (r > g + 28) & (r > b + 40)
    nw = nd.binary_opening(~wood, iterations=3)
    lab, n = nd.label(nw)
    cy, cx = HH // 2, W // 2
    ids = [lab[y, x] for y, x in [(cy, cx), (cy + 40, cx), (cy - 40, cx), (cy, cx + 80)] if lab[y, x] > 0]
    if not ids:
        sizes = nd.sum(nw, lab, range(1, n + 1)); ids = [int(np.argmax(sizes)) + 1]
    m = np.isin(lab, ids)
    return nd.binary_fill_holes(nd.binary_closing(m, iterations=6))

def ring(tm, rimw):
    import scipy.ndimage as nd
    din = nd.distance_transform_edt(tm); dout = nd.distance_transform_edt(~tm)
    r = ((tm & (din <= rimw)) | (~tm & (dout <= 10))).astype(float)
    return marr(mimg(r).filter(ImageFilter.GaussianBlur(3)))

def object_mask(fr):
    """frame pixels that are content (boats, tags, text, lines, highlights), not plain felt or faint grid"""
    import scipy.ndimage as nd
    sm = np.asarray(fr.resize((W // 2, HH // 2)), float)
    base = np.stack([nd.median_filter(sm[..., c], size=15) for c in range(3)], -1)
    base = np.asarray(Image.fromarray(base.clip(0, 255).astype('uint8')).resize((W, HH), Image.BILINEAR), float)
    fa = np.asarray(fr, float)
    d = np.abs(fa - base).max(axis=2)
    sat = fa.max(axis=2) - fa.min(axis=2); bsat = base.max(axis=2) - base.min(axis=2)
    m = (d > 30) | (np.abs(sat - bsat) > 22)
    m = nd.binary_dilation(m, iterations=3)
    return marr(mimg(m.astype(float)).filter(ImageFilter.GaussianBlur(2)))

def grade(nm, comic_path, patches=(), cards=True, log=None):
    fr = Image.open(os.path.join(H, 'groundtruth/v1', nm + '.jpg')).convert('RGB').resize((W, HH))
    pa = Image.open(comic_path).convert('RGB').resize((W, HH), Image.LANCZOS)
    pa, s, dx, dy = align(fr, pa)
    fa, pa_ = np.asarray(fr, float), np.asarray(pa, float)
    R = 16
    bf = np.asarray(fr.filter(ImageFilter.GaussianBlur(R)), float); bp = np.asarray(pa.filter(ImageFilter.GaussianBlur(R)), float)
    o = (pa_ + bf - bp).clip(0, 255)
    so = np.asarray(soft(fr), float)
    tm = tray_mask(fa)
    # (4) felt + grid from frame inside tray, objects stay comic
    om = object_mask(fr)
    import scipy.ndimage as nd
    inside = marr(mimg(nd.binary_erosion(tm, iterations=4).astype(float)).filter(ImageFilter.GaussianBlur(3)))
    fm = (inside * (1 - om))[..., None]
    o = o * (1 - fm) + so * fm
    # (3) rim ring from the frame
    rm = ring(tm, RIMW)[..., None]
    o = o * (1 - rm) + so * rm
    # (5) wood: comic much darker than frame outside tray -> frame
    outside = 1 - nd.binary_dilation(tm, iterations=12).astype(float)
    dl = fa.mean(axis=2) - o.mean(axis=2)
    wm = marr(mimg(nd.binary_dilation((dl > 28) * outside > 0, iterations=1).astype(float)).filter(ImageFilter.GaussianBlur(1.5)))[..., None]
    o = o * (1 - wm) + so * wm
    # (5b) v2 fresh-check fix: everything off the tray (wood, book, cards, inset photo) is the frame itself; the
    # generator redraws the book with a second cover and inks black grain strokes, which no blend removes
    offt = marr(mimg((1 - nd.binary_dilation(tm, iterations=6)).astype(float)).filter(ImageFilter.GaussianBlur(3)))[..., None]
    o = o * (1 - offt) + fa * offt
    # (6) exact-content patches
    pm = Image.new('L', (W, HH), 0); dd = ImageDraw.Draw(pm)
    boxes = list(patches)
    if cards: boxes.append(CARDS.get(nm, CARDS_DEFAULT))
    for bx in boxes:
        if bx: dd.rectangle(bx, fill=255)
    pmm = marr(pm.filter(ImageFilter.GaussianBlur(5)))[..., None]
    o = o * (1 - pmm) + fa * pmm   # exact frame pixels (soft frame greyed tag text, recheck2)
    # (7) teal ink where the frame has teal ink
    r, g, b = fa[..., 0], fa[..., 1], fa[..., 2]
    teal = (g > r + 15) & (g > b + 3) & (g < 140) & (r < 90)
    tmk = marr(mimg(teal.astype(float)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)))[..., None]
    lum = o.mean(axis=2, keepdims=True); dark = (lum < 110).astype(float)
    tealcol = np.array([29, 75, 54], float) * (0.6 + 0.4 * lum / 110)
    w = tmk * dark * (1 - rm) * (1 - pmm)
    o = o * (1 - w) + tealcol * w
    Image.fromarray(o.clip(0, 255).astype('uint8')).save(os.path.join(out, nm + '.jpg'), quality=93)
    msg = f'{nm} align s={s:.2f} dx={dx} dy={dy} tray_px={int(tm.sum())} felt_frac={float(fm.mean()):.3f} rim_frac={float(rm.mean()):.3f} wood_fix={float(wm.mean()):.4f}'
    if log is not None: log.append(msg)
    return msg

CARDS_DEFAULT = (0, 440, 200, 606)
CARDS = {'p01': None, 'p02': None, 'p31': (0, 590, 200, 720)}
PATCH = json.load(open(os.path.join(H, 'patches_v2.json'))) if os.path.exists(os.path.join(H, 'patches_v2.json')) else {}

if __name__ == '__main__':
    L = []
    for a in sys.argv[2:]:
        nm, path = a.split('=', 1)
        print(grade(nm, path, [tuple(b) for b in PATCH.get(nm, [])], log=L), flush=True)
