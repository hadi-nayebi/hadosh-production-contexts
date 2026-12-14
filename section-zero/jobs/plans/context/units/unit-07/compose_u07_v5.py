#!/usr/bin/env python3
"""Unit 7 v5 compose+letter for P9/P15 only (row 47872): labels via compose_u07_v3.b064
(render_v5), balloon via unit-01 lettering placed in the clear top-right zone, then
measure balloon clearance (fresh_check method: cream fill mask, exclude 6px ring,
Euclidean distance to nearest pixel >40 levels from void) on the lettered panel.
Writes render_v5/p09.jpg p15.jpg (1280x720 base) + p09_lettered.jpg p15_lettered.jpg
(1606x903, same scale as out/lettered v3) and prints measurements."""
import json, os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
os.environ['U07_R'] = os.path.join(H, 'render_v5')
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import compose_u07_v3 as C
import lettering as Lt
Lt.SWITCH_MAX = 0
from scipy import ndimage

desc = json.load(open(os.path.join(H, 'desc_v5.json')))
for n in (9, 15):
    im = C.b064(n)  # labels on render_v5/rNN.png
    im.save(os.path.join(H, f'render_v5/p{n:02d}.jpg'), quality=95)
    panel = [p for p in desc['panels'] if p['panel'] == n][0]
    text = panel['balloons'][0]
    # letter at 1606x903 like out/lettered v3
    big = im.resize((1606, 903), Image.LANCZOS)
    for mw in ({9:0.46,15:0.42}[n],):
        L = Lt.layout(text, mw * 1606, Lt.B_MAIN)
        if L['w'] < 0.9 * 1606: break
    x = int(1606 - L['w'] - 24); y = 28
    Lt.draw(big, L, x, y)
    out = os.path.join(H, f'render_v5/p{n:02d}_lettered.jpg')
    big.save(out, quality=90)
    # clearance: cream fill mask
    a = np.asarray(big.convert('RGB')).astype(int)
    cream = (np.abs(a - np.array([243, 234, 214])).sum(2) < 80)
    lab, nn = ndimage.label(cream); sizes = ndimage.sum(cream, lab, range(1, nn + 1))
    cream = ndimage.binary_fill_holes(lab == (1 + int(np.argmax(sizes))))  # balloon only, not pale heads
    void = np.array([16, 22, 30])
    content = (np.abs(a - void).sum(2) > 40) & ~cream
    lab, nn = ndimage.label(content)
    near = set(np.unique(lab[ndimage.binary_dilation(cream, iterations=12) & content])) - {0}
    keep = content & ~np.isin(lab, list(near))  # drop balloon outline/shadow components
    dt = ndimage.distance_transform_edt(~keep)
    clear = float(dt[cream].min())
    print(f"p{n:02d} balloon box x{x} y{y} w{int(L['w'])} h{int(L['h'])} clearance_px={clear:.1f} (1606x903)")
    # tip separations from rt
    T = json.load(open(os.path.join(H, f'render_v5/rt{n:02d}.json')))
    print(f"p{n:02d} tips:", {k: [round(v[0]), round(v[1])] for k, v in T.items()})
