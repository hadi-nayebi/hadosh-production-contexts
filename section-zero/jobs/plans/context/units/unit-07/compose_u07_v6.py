#!/usr/bin/env python3
"""Unit 7 v6 P15 compose+letter+measure (row 48252-R, 2026-12-14).
Labels via compose_u07_v3.b064 logic on render_v6/r15.png, with ONE change:
sport label shifted left 10px at 1280x720 (=12px at 1606x903, desc_v6).
Purpose labels follow their enlarged tips (rt15.json from Blender).
Balloon via unit-01 lettering, same placement as compose_u07_v5.py.
Writes render_v6/p15.jpg (1280x720) + p15_lettered.jpg (1606x903) and
measures on the lettered render: sport/boatness label clearance (pink vs
white text masks in the label ROI, min Euclidean px), balloon clearance
(compose_u07_v5 method), purpose arrow projected lengths vs render_v5."""
import json, os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
os.environ['U07_R'] = os.path.join(H, 'render_v6')
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import compose_u07_v3 as C
import camfit_u07_v2 as CF
import lettering as Lt
Lt.SWITCH_MAX = 0
from scipy import ndimage
from newvis_u07 import Pic, F_B

def b064_v6(n=15):
    base, T = C.load(n); pc = Pic(base, n); O = np.array(T['_origin'])
    for w, col in C.GLOB.items():
        t = np.array(T[w])
        if w == 'house': t = O + (t - O) * 0.62; off = (-80, 0)
        else: off = {'houseboat': (110, -10), 'boatness': (40, 58)}[w]
        C.cap(pc, (min(max(t[0] + off[0], 80), 1200), min(max(t[1] + off[1], 30), 690)), w, 30, col=(236, 236, 240), font=F_B)
    for st, col in C.STEPC.items():
        if st in T:
            t = np.array(T[st]); src = np.array(T['house'] if st in ('wood', 'brick', 'stone') else T[{'home': 'houseboat', 'patrol': 'cutter', 'sport': 'sport boat', 'transport': 'boatness'}[st]])
            d = t - src; d = d / (np.linalg.norm(d) + 1e-6); p = t + d * 34
            p = p + {'patrol': np.array([-40, 8]), 'home': np.array([48, 0]), 'transport': np.array([30, 6]), 'sport': np.array([-10, 0])}.get(st, 0)  # v6: sport left 10px@1280
            C.cap(pc, (min(max(p[0], 60), 1220), min(max(p[1], 24), 700)), 'toward house' if st == 'home' else st, 22, col=col, anchor={'patrol': 'rm', 'home': 'lm', 'transport': 'lm'}.get(st, 'mm'))
    return pc.finish()

def label_clearance(path):
    """sport (pink text) vs boatness (white text) min px in label ROI of a 1606x903 lettered panel."""
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    roi = np.zeros(a.shape[:2], bool); roi[640:860, 950:1450] = True
    pink = roi & ((a[..., 0] - a[..., 1]) > 40) & ((a[..., 0] - a[..., 2]) > 15) & (a[..., 0] > 150)
    # sport arrow shaft is also pink: keep only the lowest pink component cluster (the label, y>690)
    lab, nn = ndimage.label(pink)
    keep = [i for i in range(1, nn + 1) if np.where(lab == i)[0].min() > 690]
    pink = np.isin(lab, keep)
    white = roi & (a.min(2) > 200) & ((a.max(2) - a.min(2)) < 20)
    lab, nn = ndimage.label(white)
    keep = [i for i in range(1, nn + 1) if 690 < np.where(lab == i)[0].mean() < 800 and np.where(lab == i)[1].mean() < 1400]
    white = np.isin(lab, keep)
    dt = ndimage.distance_transform_edt(~white)
    ys, xs = np.where(pink); yw, xw = np.where(white)
    return dict(clearance_px=round(float(dt[pink].min()), 1),
                sport_box=[int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())],
                boatness_box=[int(xw.min()), int(xw.max()), int(yw.min()), int(yw.max())])

desc = json.load(open(os.path.join(H, 'desc_v6.json')))
im = b064_v6(15)
im.save(os.path.join(H, 'render_v6/p15.jpg'), quality=95)
panel = [p for p in desc['panels'] if p['panel'] == 15][0]
big = im.resize((1606, 903), Image.LANCZOS)
L = Lt.layout(panel['balloons'][0], 0.42 * 1606, Lt.B_MAIN)
x = int(1606 - L['w'] - 24); y = 28
Lt.draw(big, L, x, y)
out = os.path.join(H, 'render_v6/p15_lettered.jpg')
big.save(out, quality=90)
print('baseline render_v5:', label_clearance(os.path.join(H, 'render_v5/p15_lettered.jpg')))
print('v6 render_v6:      ', label_clearance(out))
# balloon clearance (compose_u07_v5 method)
a = np.asarray(big.convert('RGB')).astype(int)
cream = (np.abs(a - np.array([243, 234, 214])).sum(2) < 80)
lab, nn = ndimage.label(cream); sizes = ndimage.sum(cream, lab, range(1, nn + 1))
cream = ndimage.binary_fill_holes(lab == (1 + int(np.argmax(sizes))))
content = (np.abs(a - np.array([16, 22, 30])).sum(2) > 40) & ~cream
lab, nn = ndimage.label(content)
near = set(np.unique(lab[ndimage.binary_dilation(cream, iterations=12) & content])) - {0}
keep = content & ~np.isin(lab, list(near))
print(f"p15 balloon clearance_px={float(ndimage.distance_transform_edt(~keep)[cream].min()):.1f} (1606x903)")
# purpose arrow projected lengths, baseline vs v6 (from/to through camera)
for tag in ('render_v5', 'render_v6'):
    s = json.load(open(os.path.join(H, tag, 'r15.json'))); cam = s['cam']
    lens = {}
    for e in s['extra']:
        if e['name'] in ('home', 'patrol', 'sport', 'transport'):
            p = CF.proj(np.array([e['from'], e['to']]), np.array(cam['loc']), np.array(cam['look']), cam['lens'])
            lens[e['name']] = round(float(np.linalg.norm(p[1] - p[0])), 1)
    print(tag, 'purpose arrow projected len px@1280:', lens)
T = json.load(open(os.path.join(H, 'render_v6/rt15.json')))
print('v6 tips:', {k: [round(v[0]), round(v[1])] for k, v in T.items() if k in ('home', 'patrol', 'sport', 'transport')})
