#!/usr/bin/env python3
"""Unit 7 storyboard v2: redraw of the house local-space panels P3 P4 P5 P7 P8 (independent fresh check v1, 2026-12-13 ~03:40 EST:
P3 11 heads, P4 12 heads + doubled 'timber cabin' text, P5 8 readable heads + ambiguous 'age' leader, P7 12, P8 12).
Rule: every local space shows exactly 13 arrows from ONE origin, every head visible.
Data: locked B067 "Same size, same age." -> stone cottage set to the timber cabin's values (48 m2, 75 yr), never the intake's 65/143
(home_space.py data fix recorded as job row DATA-U07-COTTAGE). The two coincident tips are drawn a few px apart (display separation
only, "land close together"); no numbers are printed on these panels.
Display camera for the tilted panels: yaw 35 deg, pitch 45 deg (staging b068 uses 17/68, which stacks the heads on top of each other);
map scale x1.45 and a 92 px minimum shaft so the short arrows near the mean stay readable; tips pushed apart to >=24 px.
Drawn in code only (no generator pass): the generator restyle is what dropped arrows in v1. Reuses newvis_u07.Pic / assets / INK.
Writes groundtruth/v1/newvis/pNN.jpg + groundtruth/v1/nocap_p/pNN.jpg and updates restore_boxes_v1.json for these panels."""
import os, sys, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import newvis_u07 as nv
from PIL import Image
Pic, CREAM, INK, LEAD, LBL, CABIN, COTT, QCHIP = nv.Pic, nv.CREAM, nv.INK, nv.LEAD, nv.LBL, nv.CABIN, nv.COTT, nv.QCHIP
HOMES = list(nv.HOMES); HOMES[8] = ('stone cottage', 48, 75, 'stone')   # locked B067: same size, same age as the timber cabin
K, LMIN, SEP = 1.45, 92.0, 24.0
def spread(tips, C, fixed=()):
    """push tips apart (screen px) to >= SEP, keeping each tip on roughly its own direction; min shaft LMIN"""
    t = np.array(tips, float)
    for _ in range(200):
        moved = False
        for i in range(len(t)):
            for j in range(i + 1, len(t)):
                d = t[j] - t[i]; L = np.hypot(*d)
                if L < SEP:
                    if L < 1e-6: d = np.array([0.0, -1.0]); L = 1.0
                    push = (SEP - L) / 2 + 0.5; u = d / L
                    if i not in fixed: t[i] -= u * push
                    if j not in fixed: t[j] += u * push
                    moved = True
        if not moved: break
    for i in range(len(t)):
        v = t[i] - C; L = np.hypot(*v)
        if L < LMIN: t[i] = C + v / max(L, 1e-6) * LMIN
    return [tuple(p) for p in t]
def map2(C):
    aa = np.array([(a, b) for _, a, b, _ in HOMES], float)
    v = (aa - aa[:12].mean(0)) * [1.55, -1.63] * K
    tips = [(C[0] + x, C[1] + y) for x, y in v]
    tips[8] = (tips[8][0] + 3, tips[8][1] - 20)   # coincident with the cabin: drawn just above it
    return spread(tips, np.array(C), fixed=(0, 8))
def map2d(n, chip=False):
    C = (720, 372); pc = Pic(nv.void(), n); pts = map2(C)
    pc.line(C, (C[0] + 300, C[1]), (102, 120, 116), 1.6); pc.line(C, (C[0], C[1] - 205), (102, 120, 116), 1.6)
    pc.paste(LBL['floor-area'], [C[0] + 310, C[1] - 16, 131, 31]); pc.paste(LBL['age'], [C[0] - 28, C[1] - 248, 57, 32])
    for i, p in enumerate(pts):
        hi = i in (0, 8)
        pc.arrow(C, p, (246, 222, 170) if hi else CREAM, 4.6 if hi else 4.0, head=19 if hi else 17, rim=False)
    for i in (0, 8): pc.glow(pts[i], 13, (255, 226, 160), 110)
    pc.glow(C, 9, (249, 210, 116), 200)
    pc.paste(CABIN, [120, 410, 145, 101.2], record=False); pc.paste(COTT, [118, 236, 150, 104], record=False)
    pc.line((268, 455), (pts[0][0] - 14, pts[0][1] + 4), LEAD, 1.4); pc.line((270, 290), (pts[8][0] - 14, pts[8][1] - 4), LEAD, 1.4)
    pc.text((192, 530), 'timber cabin', 26); pc.text((193, 358), 'stone cottage', 26)
    if chip: pc.paste(QCHIP, [C[0] + 40, C[1] - 250, 52, 52])
    return pc.finish(), pts, C
def proj3(C, yaw=35, pitch=45):
    ya, pi = math.radians(yaw), math.radians(pitch)
    return lambda x, y, lvl: (C[0] + x * math.cos(ya) - y * math.sin(ya), C[1] + (x * math.sin(ya) + y * math.cos(ya)) * math.cos(pi) - lvl * math.sin(pi))
def map3d(n, h, mat, hilite=False, axis_rise=None, tiers=False):
    C = (820, 440) if n == 5 else (700, 400); pc = Pic(nv.void(), n); P = proj3(C)   # v2 P5: shifted right/down so the balloon gets a clear top-left zone
    aa = np.array([(a, b) for _, a, b, _ in HOMES], float); v = (aa - aa[:12].mean(0)) * [1.55, -1.63] * K
    z = np.array([{'wood': 1, 'brick': 0, 'stone': -1}[m] for *_, m in HOMES], float) * 150 * h
    if not tiers and not hilite: z = z * 0
    tips = [P(x, y, lv) for (x, y), lv in zip(v, z)]
    if h == 0: tips[8] = (tips[8][0] + 2, tips[8][1] - 20)
    tips = spread(tips, np.array(C), fixed=(0, 8) if hilite else ())
    lvls = {'wood': 150 * h, 'brick': 0, 'stone': -150 * h}
    def plane(lv, col, a, edge, hw=330, hh=170):
        q = [P(*c, lv) for c in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]]
        pc.poly(q, col, a); [pc.line(q[i], q[(i + 1) % 4], edge, 1.2) for i in range(4)]
    if tiers:
        for m in ('stone', 'brick', 'wood'): plane(lvls[m], INK[m], 14, tuple(int(c * .6) for c in INK[m]), 290, 150)
    else: plane(0, (90, 120, 130), 22, (70, 92, 98), *((300, 150) if n == 5 else (330, 170)))
    fa = P(360, 0, 0); ag = P(0, -230, 0)
    pc.line(C, fa, (120, 140, 134), 1.8); pc.line(C, ag, (120, 140, 134), 1.8)
    if not tiers:   # P8 v2: axis words collided with the tier labels and a wood shaft ran along 'age'; P5/P7 carry the axis names
        pc.text((fa[0] + 62, fa[1] + 6), 'floor area', 24, col=(203, 215, 207))
        pc.text((ag[0] + 30, ag[1] - 14), 'age', 24, col=(203, 215, 207))
    if axis_rise is not None:
        top = (C[0], C[1] - 270); mid = (C[0], C[1] - 270 * axis_rise)
        pc.arrow(C, mid, (203, 215, 207), 3.0, head=13, rim=False); pc.dashed(mid, top, (203, 215, 207), 2, alpha=120)
        pc.text((C[0] - 74, C[1] - 278), 'material', 26, col=(203, 215, 207))
    for i, p in enumerate(tips):
        m = HOMES[i][3]; col = INK[m] if mat else CREAM
        hi = hilite and i in (0, 8)
        pc.arrow(C, p, (255, 236, 196) if hi else col, 4.8 if hi else 3.8, head=19 if hi else 16, alpha=255 if (not hilite or hi) else 150, rim=False)
    if hilite:
        a, b = tips[0], tips[8]
        for q in (a, b): pc.glow(q, 13, (255, 230, 170), 110)
        x = min(a[0], b[0]) - 34
        pc.dashed((x, a[1] + 10), (x, b[1] - 10), (232, 230, 238), 2, alpha=210)
        pc.arrow((x, (a[1] + b[1]) / 2), (x, a[1] + 4), (232, 230, 238), 2.2, head=11, rim=False)
        pc.arrow((x, (a[1] + b[1]) / 2), (x, b[1] - 4), (232, 230, 238), 2.2, head=11, rim=False)
        pc.paste(CABIN, [110, a[1] - 70, 145, 101.2], record=False); pc.paste(COTT, [108, b[1] - 50, 150, 104], record=False)
        pc.line((258, a[1] - 20), (a[0] - 12, a[1]), LEAD, 1.4); pc.line((262, b[1]), (b[0] - 12, b[1]), LEAD, 1.4)
        pc.text((182, a[1] + 48), 'timber cabin', 26); pc.text((183, b[1] + 72), 'stone cottage', 26)
    if tiers:
        for k, m in enumerate(('wood', 'brick', 'stone')):
            e = P(290, -150, lvls[m]); y = e[1]
            pc.line(e, (e[0] + 60, y), LEAD, 1.2); pc.paste(LBL[m], [e[0] + 64, y - LBL[m].size[1] / 2] + list(LBL[m].size))
    pc.glow(C, 9, (249, 210, 116), 200)
    return pc.finish(), tips, C
MAKE = {3: lambda: map2d(3), 4: lambda: map2d(4, chip=True), 5: lambda: map3d(5, 0.0, False, axis_rise=0.6),
        7: lambda: map3d(7, 1.0, True, hilite=True), 8: lambda: map3d(8, 1.0, True, tiers=True)}
if __name__ == '__main__':
    only = {int(x) for x in sys.argv[1:]} or set(MAKE); rep = {}
    for n in sorted(only):
        nv.NEWBOX.pop(str(n), None); im, tips, C = MAKE[n]()
        im.save(os.path.join(nv.NV, f'p{n:02d}.jpg'), quality=95); im.save(os.path.join(nv.NP, f'p{n:02d}.jpg'), quality=95)
        d = [math.dist(tips[i], tips[j]) for i in range(13) for j in range(i + 1, 13)]
        rep[n] = dict(arrows=len(tips), min_tip_sep=round(min(d), 1), min_len=round(min(math.dist(C, t) for t in tips), 1))
    rb_p = os.path.join(H, 'restore_boxes_v1.json'); rb = json.load(open(rb_p))
    for n in only: rb[str(n)] = nv.NEWBOX.get(str(n), [])
    json.dump(rb, open(rb_p, 'w'), indent=0)
    print(json.dumps(rep))
