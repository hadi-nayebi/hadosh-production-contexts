#!/usr/bin/env python3
"""Unit 7 v7 P9/P10 redraw compose+letter+measure (row 50835 ESC-U07-P9P10-RENDER-1300, 2026-12-14).
Specs render_v7/r09.json (from render_v5 fan, cam +0.40x +0.30z) and r10.json
(from render_v3, cam +0.45x +0.30z): scene shifted left/down so fan tips (P9)
and brick/material labels (P10) clear the top-right narration balloon keepout.
Labels via compose_u07_v3.b064 logic, one change: P9 house label offset -115
(was -80, 'e' sat on fan shaft). Writes render_v7/p09.jpg p10.jpg (1280x720
UNLETTERED, labels only) + p09_lettered.jpg p10_lettered.jpg (1606x903 proof)
and measures balloon clearance (compose_u07_v5 cream-mask method)."""
import json, os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
os.environ['U07_R'] = os.path.join(H, 'render_v7')
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import compose_u07_v3 as C
import lettering as Lt
Lt.SWITCH_MAX = 0
from scipy import ndimage
from newvis_u07 import Pic, F_B

def b064_v7(n):
    base, T = C.load(n); pc = Pic(base, n); O = np.array(T['_origin'])
    for w, col in C.GLOB.items():
        t = np.array(T[w])
        if w == 'house': t = O + (t - O) * 0.62; off = (-115 if n == 9 else -80, 0)
        else: off = {'houseboat': (110, -10), 'boatness': (40, 58)}[w]
        C.cap(pc, (min(max(t[0] + off[0], 80), 1200), min(max(t[1] + off[1], 30), 690)), w, 30, col=(236, 236, 240), font=F_B)
    for st, col in C.STEPC.items():
        if st in T:
            t = np.array(T[st]); src = np.array(T['house'] if st in ('wood', 'brick', 'stone') else T[{'home': 'houseboat', 'patrol': 'cutter', 'sport': 'sport boat', 'transport': 'boatness'}[st]])
            d = t - src; d = d / (np.linalg.norm(d) + 1e-6); p = t + d * 34
            p = p + {'patrol': np.array([-40, 8]), 'home': np.array([48, 0]), 'transport': np.array([30, 6])}.get(st, 0)
            C.cap(pc, (min(max(p[0], 60), 1220), min(max(p[1], 24), 700)), 'toward house' if st == 'home' else st, 22, col=col, anchor={'patrol': 'rm', 'home': 'lm', 'transport': 'lm'}.get(st, 'mm'))
    if n == 9: C.cap(pc, (O[0] + 30, O[1] + 46), 'the shared origin', 22, col=(255, 226, 150), anchor='lm')
    return pc.finish()

desc = json.load(open(os.path.join(H, 'desc_v6.json')))
for n in (9, 10):
    im = b064_v7(n); im.save(os.path.join(H, f'render_v7/p{n:02d}.jpg'), quality=95)
    panel = [p for p in desc['panels'] if p['panel'] == n][0]
    big = im.resize((1606, 903), Image.LANCZOS)
    L = Lt.layout(panel['balloons'][0], 0.46 * 1606, Lt.B_MAIN)
    x = int(1606 - L['w'] - 24); y = 28; Lt.draw(big, L, x, y)
    out = os.path.join(H, f'render_v7/p{n:02d}_lettered.jpg'); big.save(out, quality=90)
    a = np.asarray(big.convert('RGB')).astype(int)
    cream = (np.abs(a - np.array([243, 234, 214])).sum(2) < 80)
    lab, nn = ndimage.label(cream); sizes = ndimage.sum(cream, lab, range(1, nn + 1))
    cream = ndimage.binary_fill_holes(lab == (1 + int(np.argmax(sizes))))
    content = (np.abs(a - np.array([16, 22, 30])).sum(2) > 40) & ~cream
    lab, nn = ndimage.label(content)
    near = set(np.unique(lab[ndimage.binary_dilation(cream, iterations=12) & content])) - {0}
    keep = content & ~np.isin(lab, list(near))
    clear = float(ndimage.distance_transform_edt(~keep)[cream].min())
    print(f"p{n:02d} balloon x{x} y{y} w{int(L['w'])} h{int(L['h'])} clearance_px={clear:.1f} @1606x903 ({clear*1280/1606:.1f} @1280)")
