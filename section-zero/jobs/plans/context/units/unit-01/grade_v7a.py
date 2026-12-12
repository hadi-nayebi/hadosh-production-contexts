#!/usr/bin/env python3
"""Unit 1 v7 colour-fidelity pass (deterministic, frame-driven; no generation).
For each comic panel: (1) low-frequency colour transfer from its own ground-truth frame
(out = panel + blur(frame) - blur(panel)), so brightness, plaster, jars, sun patches and object colours
follow the frame while the comic ink/cel detail stays; (2) small regions whose content must be exact
(CRT screen, book, card+pencil, P12 WORDS) are taken from the frame itself, aligned by edge correlation,
lightly cel-styled (smooth + posterize + frame-edge ink) and feathered in.
usage: grade_v7.py <src_dir> <out_dir>   (P02 base = asp_v6/p02: v7 regen added ivy; P14 already confirmed, copied)"""
import sys, os, numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageChops
H = os.path.dirname(os.path.abspath(__file__))
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
W, HH = 2048, 1152; S = W / 640
SCR = (436, 157, 504, 208)
BOOK = {n: (168, 178, 270, 234) for n in range(1, 12)}; BOOK[12] = (176, 162, 268, 232); BOOK[13] = (172, 188, 234, 248)
CARD = {n: (328, 255, 590, 318) for n in (6, 7, 8, 9, 10, 11)}
EXTRA = {12: [(146, 245, 238, 274)], 1: [], }
R = int(os.environ.get('R', 18))
SMALL = [(215, 0, 475, 95), (470, 0, 640, 270), (84, 180, 132, 236), (130, 50, 215, 135), (20, 160, 60, 200)]

def edges(im): return np.asarray(im.convert('L').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2)), float)

def offset(fe, pe, box):
    x0, y0, x1, y1 = [int(v * S) for v in box]; A = fe[y0:y1, x0:x1]; best = (-9, 0, 0)
    for dy in range(-12, 13, 2):
        for dx in range(-12, 13, 2):
            B = pe[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
            s = ((A - A.mean()) * (B - B.mean())).sum() / (A.std() * B.std() * A.size + 1e-9)
            if s > best[0]: best = (s, dx, dy)
    return best

def styled(fr):
    """frame region in a light cel look: smooth, posterize, ink from the frame's own edges"""
    sm = fr.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.SMOOTH_MORE)
    po = ImageOps.posterize(sm, 4)
    po = Image.blend(sm, po, 0.55)
    e = np.asarray(fr.convert('L').filter(ImageFilter.FIND_EDGES), float)
    ink = np.clip((e - 38) / 60, 0, 1)[..., None] * 0.55
    a = np.asarray(po, float) * (1 - ink) + 25 * ink
    return Image.fromarray(a.clip(0, 255).astype('uint8'))

def patch(pan, frm, box, fe, pe, log, name):
    s, dx, dy = offset(fe, pe, box)
    x0, y0, x1, y1 = [int(v * S) for v in box]
    reg = styled(frm.crop((x0, y0, x1, y1)))
    m = Image.new('L', reg.size, 0); pad = 8
    m.paste(255, (pad, pad, reg.size[0] - pad, reg.size[1] - pad)); m = m.filter(ImageFilter.GaussianBlur(5))
    pan.paste(reg, (x0 + dx, y0 + dy), m)
    log.append(f'{name} box {box} shift ({dx},{dy}) corr {s:.2f}')

for n in range(1, 15):
    name = f'p{n:02d}.jpg'
    base = os.path.join(H, 'comic_test/asp_v6/p02.jpg') if n == 2 else os.path.join(src, name)
    pan = Image.open(base).convert('RGB').resize((W, HH), Image.LANCZOS)
    if n == 14:
        pan.save(os.path.join(out, name), quality=94); print(n, 'copied (confirmed)'); continue
    frm = Image.open(os.path.join(H, f'groundtruth/v1/{name}')).convert('RGB').resize((W, HH), Image.LANCZOS)
    P = np.asarray(pan, float); F = np.asarray(frm, float)
    bP = np.asarray(pan.filter(ImageFilter.GaussianBlur(R)), float); bF = np.asarray(frm.filter(ImageFilter.GaussianBlur(R)), float)
    g = Image.fromarray((P + bF - bP).clip(0, 255).astype('uint8'))
    fe, pe = edges(frm), edges(pan); log = []
    # second pass, small radius, colour-critical small objects (jars, brush jar, vases): frame shifted by measured offset
    _, gx, gy = offset(fe, pe, SCR)
    fs = ImageChops.offset(frm, gx, gy)
    G = np.asarray(g, float); bG = np.asarray(g.filter(ImageFilter.GaussianBlur(6)), float); bS = np.asarray(fs.filter(ImageFilter.GaussianBlur(6)), float)
    G2 = (G + bS - bG).clip(0, 255)
    mk = Image.new('L', (W, HH), 0)
    for b in SMALL: mk.paste(255, tuple(int(v * S) for v in b))
    mk = np.asarray(mk.filter(ImageFilter.GaussianBlur(10)), float)[..., None] / 255
    g = Image.fromarray((G * (1 - mk) + G2 * mk).astype('uint8'))
    patch(g, frm, SCR, fe, pe, log, 'screen')
    patch(g, frm, BOOK[n], fe, pe, log, 'book')
    if n in CARD: patch(g, frm, CARD[n], fe, pe, log, 'card')
    for b in EXTRA.get(n, []): patch(g, frm, b, fe, pe, log, 'extra')
    g.save(os.path.join(out, name), quality=94)
    print(n, os.path.basename(base), '; '.join(log))
