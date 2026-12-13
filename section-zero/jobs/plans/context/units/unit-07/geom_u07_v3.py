#!/usr/bin/env python3
"""Unit 7 v3 — 2D projection of the exact Blender geometry of blender_u07_v3.py (pinhole, sensor-width-fit 36 mm, 1280x720),
used to search seed + camera so every one of the 13 cone heads is FULLY visible (no shaft or head of another arrow within
the head's footprint + margin) and the local space opens ALL ROUND (largest angular gap of the tips around the origin on screen).
Mirrors blender_u07_v3.py: curve = far start (L - F*FAR + off*FAR) -> cubic Bezier L, L+F*len*BEND*0.3, L+d*len*0.25, L+d*len*0.6
-> T - d*head; cone base radius w*2.6, height head."""
import numpy as np, itertools, math
W, H = 1280, 720
FAR, BEND, HEAD = 16.0, 0.9, 0.16
def look(loc, tgt):
    f = np.asarray(tgt, float) - loc; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f); return f, r, u
def proj(P, loc, tgt, lens):
    loc = np.asarray(loc, float); f, r, u = look(loc, tgt); v = np.atleast_2d(P) - loc; z = v @ f; x = v @ r; y = v @ u; s = lens / 36 * W
    z = np.maximum(z, 1e-3); return np.stack([W / 2 + s * x / z, H / 2 - s * y / z], -1), z
def bez(p0, p1, p2, p3, n=22):
    t = np.linspace(0, 1, n + 1)[:, None]; return p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3
F = np.array([1.0, 0, 0])
def curve3(a):
    d = np.asarray(a['dir'], float); d /= np.linalg.norm(d); L0 = np.zeros(3); T = d * a['len']; hd = a.get('head', HEAD)
    if a.get('straight'): return np.linspace(d * 0.02, T - d * hd, 12), T, d
    off = np.array([0, *a.get('far_off', [0, 0])]) * 0.02; start = L0 - F * FAR + off * FAR
    far = np.linspace(start, L0, 4)
    return np.vstack([far[:-1], bez(L0, L0 + F * a['len'] * BEND * 0.3, L0 + d * a['len'] * 0.25, L0 + d * a['len'] * 0.6), [T - d * hd]]), T, d
def head3(T, d, r, h, n=10):
    a = np.cross(d, [0, 0, 1.0]);
    if np.linalg.norm(a) < 1e-3: a = np.cross(d, [0, 1.0, 0])
    a /= np.linalg.norm(a); b = np.cross(d, a); B = T - d * h
    rim = [B + r * (math.cos(k * 2 * math.pi / n) * a + math.sin(k * 2 * math.pi / n) * b) for k in range(n)]
    pts = [T, B] + rim + [(T + q) / 2 for q in rim] + [(B + q) / 2 for q in rim]
    return np.array(pts)
def segdist(P, A):   # min distance from each point in P (k,2) to polyline A (m,2)
    a, b = A[:-1], A[1:]; ab = b - a; L2 = (ab ** 2).sum(1) + 1e-9
    t = np.clip(((P[:, None, :] - a[None]) * ab[None]).sum(2) / L2[None], 0, 1)
    q = a[None] + t[..., None] * ab[None]; return np.sqrt(((P[:, None, :] - q) ** 2).sum(2)).min(1)
def analyse(arrows, cam, frame=(200, 58, 1232, 664), margin=6):
    """returns dict: head_clear (min px between any head footprint and a foreign shaft edge / foreign head), view (min deg to view ray),
    tipsep, inframe, gap (largest angular gap of tips around the origin on screen, deg)."""
    loc, tgt, lens = np.array(cam['loc'], float), np.array(cam['look'], float), cam.get('lens', 40); s = lens / 36 * W
    f, _, _ = look(loc, tgt)
    C, HP, TP, HW, ang = [], [], [], [], []
    for a in arrows:
        c3, T, d = curve3(a); p, z = proj(c3, loc, tgt, lens); keep = z > 0.3; C.append(p[keep]); HW.append(a.get('w', 0.018) * s / np.median(z[keep][-25:]))
        h3 = head3(T, d, a.get('w', 0.018) * 2.6, a.get('head', HEAD)); hp, _ = proj(h3, loc, tgt, lens); HP.append(hp); TP.append(proj(T, loc, tgt, lens)[0][0])
        ray = (T - loc) / np.linalg.norm(T - loc); ang.append(math.degrees(math.acos(min(1, abs(d @ ray)))))
    n = len(arrows); clear = 1e9; worst = None
    for i in range(n):
        for j in range(n):
            if i == j: continue
            dd = segdist(HP[i], C[j]).min() - HW[j]
            dh = np.sqrt(((HP[i][:, None] - HP[j][None]) ** 2).sum(2)).min()
            v = min(dd, dh)
            if v < clear: clear, worst = v, (arrows[i]['name'], arrows[j]['name'])
    allp = np.vstack(HP); x0, y0, x1, y1 = frame
    inframe = bool((allp[:, 0] >= x0).all() and (allp[:, 0] <= x1).all() and (allp[:, 1] >= y0).all() and (allp[:, 1] <= y1).all())
    O = proj(np.zeros(3), loc, tgt, lens)[0][0]; th = sorted(math.degrees(math.atan2(-(t[1] - O[1]), t[0] - O[0])) % 360 for t in TP)
    gaps = [(th[(k + 1) % n] - th[k]) % 360 for k in range(n)]
    sep = min(np.linalg.norm(TP[i] - TP[j]) for i, j in itertools.combinations(range(n), 2))
    return {'head_clear': round(float(clear), 1), 'worst': worst, 'view': round(min(ang), 1), 'tipsep': round(float(sep), 1), 'inframe': inframe,
            'gap': round(max(gaps), 1), 'origin': [round(float(O[0]), 1), round(float(O[1]), 1)], 'tips': {a['name']: [round(float(t[0]), 1), round(float(t[1]), 1)] for a, t in zip(arrows, TP)}}
