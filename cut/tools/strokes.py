#!/usr/bin/env python3
"""Handwriting stroke paths from a font (video-agnostic asset tool, STANDARDS L4).

    python3 tools/strokes.py font.ttf out.json [--chars "abc..."] [--px 160]

Each glyph is rendered at --px, thinned to a one-pixel skeleton (Zhang-Suen), and traced into pen strokes:
a stroke starts at an endpoint (or the top-left-most pixel of a closed loop) and follows its neighbours,
preferring to keep its direction at junctions; an open stroke is then turned to run top to bottom (mostly
vertical) or left to right (mostly horizontal), as a hand writes. Strokes are ordered the way a hand writes: by component
left to right, then top to bottom. Output per character: {"adv": advance, "strokes": [[[x, y], ...], ...]}
in em units (baseline at y = 0, y down), simplified to about 1 % of the em. Builders turn these into
`path` nodes drawn on with the chalk brush, at the measured speed of handwriting.
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

a = sys.argv[1:]; font_path, out = a[0], a[1]
chars = a[a.index('--chars') + 1] if '--chars' in a else ''.join(chr(c) for c in range(33, 127)) + '–—×≈·'
PX = int(a[a.index('--px') + 1]) if '--px' in a else 160
font = ImageFont.truetype(font_path, PX); asc, desc = font.getmetrics()

def thin(img):  # Zhang-Suen
    I = img.copy().astype(np.uint8)
    while True:
        changed = False
        for step in (0, 1):
            P = np.pad(I, 1); n = [P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:], P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2]]
            B = sum(n); A = sum(((n[k] == 0) & (n[(k + 1) % 8] == 1)) for k in range(8))
            c1 = (n[0] * n[2] * n[4] == 0) if step == 0 else (n[0] * n[2] * n[6] == 0)
            c2 = (n[2] * n[4] * n[6] == 0) if step == 0 else (n[0] * n[4] * n[6] == 0)
            m = (I == 1) & (B >= 2) & (B <= 6) & (A == 1) & c1 & c2
            if m.any(): I[m] = 0; changed = True
        if not changed: return I

N8 = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
def trace(sk):
    pts = set(zip(*np.nonzero(sk))); strokes = []
    nb = lambda p: [(p[0] + dy, p[1] + dx) for dy, dx in N8 if (p[0] + dy, p[1] + dx) in pts]
    def walk(start):
        path = [start]; pts.discard(start); prev = None; cur = start
        while True:
            cand = nb(cur)
            if not cand: return path
            if prev is not None and len(cand) > 1:  # keep direction at junctions
                d0 = (cur[0] - prev[0], cur[1] - prev[1]); cand.sort(key=lambda q: -((q[0] - cur[0]) * d0[0] + (q[1] - cur[1]) * d0[1]))
            nxt = cand[0]; path.append(nxt); pts.discard(nxt); prev, cur = cur, nxt
    while pts:
        ends = [p for p in pts if len(nb(p)) == 1]
        start = min(ends or pts, key=lambda p: (p[1] + p[0] * 0.6))  # leftmost-topmost endpoint first, as a hand starts
        s = walk(start)
        # pen direction: Latin handwriting runs top to bottom and left to right. A mostly vertical stroke starts at its
        # upper end (s, c, 2, z), a mostly horizontal one at its left end (e, v, n); closed loops keep their start.
        (y0, x0), (y1, x1) = s[0], s[-1]; dy, dx = y1 - y0, x1 - x0
        if abs(dy) + abs(dx) > 2 and ((abs(dy) > 0.5 * abs(dx) and dy < 0) or (abs(dy) <= 0.5 * abs(dx) and dx < 0)): s = s[::-1]
        if len(s) >= 3: strokes.append(s)
    # thinning leaves short spurs where a thick stroke bends; a spur touches another stroke, while a dot (i, j, '.')
    # stands alone. Drop short strokes (< 5% of the em) that touch another stroke.
    def touches(a, others): return any(abs(p[0] - q[0]) <= 2 and abs(p[1] - q[1]) <= 2 for p in a for o in others for q in o)
    keep = [st for i, st in enumerate(strokes) if len(st) >= 0.05 * PX or not touches(st, strokes[:i] + strokes[i + 1:])]
    return keep

def simplify(path, eps):
    if len(path) < 3: return path
    (x0, y0), (x1, y1) = path[0], path[-1]; dx, dy = x1 - x0, y1 - y0; L = (dx * dx + dy * dy) ** .5 or 1e-9
    d = [abs(dy * x - dx * y + x1 * y0 - y1 * x0) / L for x, y in path]; i = int(np.argmax(d))
    if d[i] <= eps: return [path[0], path[-1]]
    return simplify(path[:i + 1], eps)[:-1] + simplify(path[i:], eps)

res = {'_about': f'Stroke paths for {font_path} (tools/strokes.py). em units, baseline y = 0, y down.', 'ascent': asc / PX, 'descent': desc / PX, 'glyphs': {}}
for ch in chars:
    bb = font.getbbox(ch); adv = font.getlength(ch) / PX
    if bb[2] <= bb[0]: res['glyphs'][ch] = {'adv': adv, 'strokes': []}; continue
    W, H = bb[2] + 8, asc + desc + 8
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).text((4, 4), ch, font=font, fill=255)
    sk = thin(np.asarray(im) > 110)
    strokes = []
    for s in trace(sk):
        pts = [((x - 4) / PX, (y - 4 - asc) / PX) for y, x in s]
        strokes.append([[round(x, 4), round(y, 4)] for x, y in simplify(pts, 0.01)])
    res['glyphs'][ch] = {'adv': round(adv, 4), 'strokes': strokes}
json.dump(res, open(out, 'w'))
print(f"{len(res['glyphs'])} glyphs, {sum(len(g['strokes']) for g in res['glyphs'].values())} strokes -> {out}")
