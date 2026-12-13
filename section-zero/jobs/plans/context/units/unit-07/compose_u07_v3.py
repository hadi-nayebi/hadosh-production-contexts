#!/usr/bin/env python3
"""Unit 7 v3 (copy of compose_u07_v2.py; reads render_v3, homes data from spec_u07_v3). Unit 7 v2: composite the Blender 3D renders (/home/hatch/workspace/section-zero/polish/plans/context/units/unit-07/render_v2/rNN.png + rtNN.json tip pixels) into panel bases.
Only film elements are added: b066 ceramic props (timber cabin, stone manor), the A0 stone-cottage prop (PROMPTS.md A0), b059 '?' chip,
and plain word labels (no axes, no planes, no 2D fan). Writes groundtruth/v1/newvis/pNN.jpg + nocap_p/pNN.jpg and restore boxes.
usage: compose_u07_v2.py [panel numbers]"""
import os, sys, json, math, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import newvis_u07 as NV0
from newvis_u07 import Pic, CABIN, COTT, QCHIP, NEWBOX, A, NV, NP, H, INK, F_B
import camfit_u07_v2 as CF
R = os.environ.get('U07_R', '/home/hatch/workspace/section-zero/polish/plans/context/units/unit-07/render_v3')   # v3: lit renders + all-round homes space
MANOR = Image.open(A + 'b066/stone-manor.png').convert('RGBA')
def load(n):
    return Image.open(f'{R}/r{n:02d}.png').convert('RGB'), json.load(open(f'{R}/rt{n:02d}.json'))
def spec(n): return json.load(open(f'{R}/r{n:02d}.json' if os.path.exists(f'{R}/r{n:02d}.json') else f'{R}/spec_p{n}.json'))
def proj(n, P):
    c = spec(n)['cam']; return CF.proj(np.atleast_2d(np.array(P, float)), np.array(c['loc']), np.array(c['look']), c['lens'])
def prop(pc, img, at, h, side=1):
    w = img.width / img.height * h; x = at[0] + (34 if side > 0 else -34 - w); y = at[1] - h / 2
    x = min(max(8, x), 1272 - w); y = min(max(8, y), 712 - h); pc.paste(img, (x, y, w, h)); return (x, y, w, h)
def cap(pc, xy, t, size=22, col=(232, 230, 238), font=NV0.F_SB, anchor='mm'): return pc.text(xy, t, size, col=col, font=font, anchor=anchor)
def homes(n):
    base, T = load(n if n != 4 else 3)
    if n == 4:   # same moment, closer: 1.12x push-in on the pair (a separate image, not a copy)
        cx, cy = (T['timber cabin'][0] + T['stone cottage'][0]) / 2, (T['timber cabin'][1] + T['stone cottage'][1]) / 2
        k = 1.12; w, h = 1280 / k, 720 / k; x0 = min(max(0, cx - w * 0.45), 1280 - w); y0 = min(max(0, cy - h * 0.5), 720 - h)
        base = base.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((1280, 720), Image.LANCZOS)
        T = {k_: [(v[0] - x0) * k, (v[1] - y0) * k] for k_, v in T.items()}
    pc = Pic(base, n); O = T['_origin']
    if n in (1, 2):
        cb = prop(pc, CABIN, T['timber cabin'], 92 if n == 1 else 104); mn = prop(pc, MANOR, T['stone manor'], 92 if n == 1 else 104, side=-1)   # v2b: manor prop left of its tip, so it never covers the timber lodge head
        cap(pc, (cb[0] + cb[2] + 10, cb[1] + cb[3] / 2 - 12), 'timber cabin', 21, anchor='lm'); cap(pc, (cb[0] + cb[2] + 10, cb[1] + cb[3] / 2 + 14), '48 sq m, 75 yr', 19, anchor='lm')
        cap(pc, (mn[0] - 10, mn[1] + mn[3] / 2 - 12), 'stone manor', 21, anchor='rm'); cap(pc, (mn[0] - 10, mn[1] + mn[3] / 2 + 14), '284 sq m, 135 yr', 19, anchor='rm')
        if n == 1:   # v3: 'house' sits just BELOW the incoming bundle on screen (v3 bundle rises to the left; the v2 spot was on the shaft)
            fb = proj(n, [[-4.0, 0, 0]])[0][0]; u = (np.array(fb) - np.array(O)); u = u / (np.linalg.norm(u) + 1e-6); nv = np.array([-u[1], u[0]]); nv = nv if nv[1] > 0 else -nv
            p = np.array(O) + u * 250 + nv * 78; cap(pc, (p[0], p[1]), 'house', 30, col=(246, 207, 117), font=F_B)
        if n == 2:   # v2d: floor area = how far a home leans from plain 'house' (theta), age = which way round it turns (phi); words beside the halo, no axis lines
            cap(pc, (44, 612), 'floor area: how far it leans', 23, col=(226, 224, 232), anchor='lm')   # v3: bottom-left corner, clear of the all-round arrows
            cap(pc, (44, 646), 'age: which way round', 23, col=(226, 224, 232), anchor='lm')
    if n in (3, 4, 5, 7):
        a, b = T['timber cabin'], T['stone cottage']
        up, lo = (a, b) if a[1] < b[1] else (b, a); cab_up = a[1] < b[1]
        side = 1 if a[0] < 900 else -1
        p1 = prop(pc, CABIN if cab_up else COTT, (up[0], up[1] - (34 if n != 7 else 58)), 70 if n != 4 else 80, side)   # v3b: P7 cabin prop lifted clear of the neighbouring wood heads
        p2 = prop(pc, COTT if cab_up else CABIN, (lo[0], lo[1] + (34 if n != 7 else 10)), 70 if n != 4 else 80, side)
        cap(pc, (p1[0] + p1[2] + 10, p1[1] + p1[3] / 2), 'timber cabin' if cab_up else 'stone cottage', 21, anchor='lm')
        cap(pc, (p2[0] + p2[2] + 10, p2[1] + p2[3] / 2), 'stone cottage' if cab_up else 'timber cabin', 21, anchor='lm')
        if n in (3, 4): cap(pc, (max(p1[0], p2[0]) + max(p1[2], p2[2]) + 10, (p1[1] + p1[3] + p2[1]) / 2), 'both: 48 sq m, 75 yr', 19, col=(255, 232, 186), anchor='lm')
        if n == 4: q = 46; pc.paste(QCHIP, ((a[0] + b[0]) / 2 - q / 2 - 40 * side, (a[1] + b[1]) / 2 - q / 2 + 70, q, q))
        if n == 5: t = T['material']; cap(pc, (t[0] + 8, t[1] - 24), 'material', 26, col=(214, 232, 228))
    if n == 6:   # materials not yet sorted: a colour key at the top right instead of labels at mixed group centres
        for k, m in enumerate(('wood', 'brick', 'stone')): cap(pc, (1080, 90 + k * 44), m, 30, col=INK[m], font=F_B, anchor='lm')
    if n == 8:
        import spec_u07_v3 as S
        for m in ('wood', 'brick', 'stone'):
            pts = np.array([T[h[0]] for h in S.HOMES if h[3] == m]); c = pts.mean(0); d = c - np.array(O); d = d / (np.linalg.norm(d) + 1e-6)
            far = pts[np.argmax((pts - np.array(O)) @ d)]; p = far + d * 52
            cap(pc, (min(max(p[0], 70), 1210), min(max(p[1], 30), 690)), m, 28, col=INK[m], font=F_B)
    return pc.finish()
GLOB = {'house': (246, 207, 117), 'houseboat': (240, 190, 90), 'boatness': (120, 214, 150)}
STEPC = {'wood': INK['wood'], 'brick': INK['brick'], 'stone': INK['stone'], 'home': (244, 160, 92), 'patrol': (110, 172, 232), 'sport': (232, 140, 182), 'transport': (120, 214, 150)}
def b064(n):   # P9-P15: shared-origin 3D view; labels only (no haze, no planes)
    base, T = load(n); pc = Pic(base, n); O = np.array(T['_origin'])
    for w, col in GLOB.items():
        t = np.array(T[w])
        if w == 'house': t = O + (t - O) * 0.62; off = (-80, 0)   # beside the shaft, clear of the material steps at the tip
        else: off = {'houseboat': (110, -10), 'boatness': (40, 58) if n != 14 else (-150, 52)}[w]   # v2b: P14 boatness label left, clear of the transport step
        cap(pc, (min(max(t[0] + off[0], 80), 1200), min(max(t[1] + off[1], 30), 690)), w, 30, col=(236, 236, 240), font=F_B)
    for st, col in STEPC.items():
        if st in T and not (n == 11 and st in ('wood', 'brick', 'stone')):   # P11: materials labelled once, at the origin copies
            t = np.array(T[st]); src = np.array(T['house'] if st in ('wood', 'brick', 'stone') else T[{'home': 'houseboat', 'patrol': 'cutter', 'sport': 'sport boat', 'transport': 'boatness'}[st]])
            d = t - src; d = d / (np.linalg.norm(d) + 1e-6); p = t + d * 34
            p = p + {'patrol': np.array([-40, 8]), 'home': np.array([48, 0]), 'transport': np.array([30, 6])}.get(st, 0)
            cap(pc, (min(max(p[0], 60), 1220), min(max(p[1], 24), 700)), 'toward house' if st == 'home' else st, 22, col=col, anchor={'patrol': 'rm', 'home': 'lm', 'transport': 'lm'}.get(st, 'mm'))   # B073: 'the houseboat's step pointed toward house'
    if n == 9: cap(pc, (O[0] + 30, O[1] + 46), 'the shared origin', 22, col=(255, 226, 150), anchor='lm')
    if n == 11:
        for m in ('wood', 'brick', 'stone'):
            if f'{m}@o' in T: t = np.array(T[f'{m}@o']); d = t - O; d = d / (np.linalg.norm(d) + 1e-6); p = t + d * 30; cap(pc, (p[0], p[1]), m, 20, col=INK[m])
    return pc.finish()
FAMS = [('nature', ['wood', 'stone'], (150, 200, 120)), ('things people make', ['boat', 'house', 'brick', 'home'], (240, 200, 120)),
        ('how we describe', ['size', 'age', 'speed', 'floor area'], (180, 170, 240)), ('things people do', ['patrol', 'sport', 'transport'], (110, 190, 230))]
SHOWF = {16: (), 17: ('nature',), 18: ('nature', 'things people make', 'how we describe'), 19: tuple(f[0] for f in FAMS), 20: ()}
def concept(n):
    base, T = load(n); pc = Pic(base, n); O = np.array(T['_origin']); D13 = NV0.D13
    for name in D13:
        t = np.array(T[name]); d = t - O; d = d / (np.linalg.norm(d) + 1e-6); p = t + d * np.array([44, 24]) * (1.7 if name in ('floor area', 'speed') else 1.0)   # v2b: long labels clear their own heads
        cap(pc, (min(max(p[0], 60), 1220), min(max(p[1], 24), 700)), name, 22, col=D13[name][0])
    for fname, mem, col in FAMS:
        if fname in SHOWF[n]:
            c = np.mean([T[m] for m in mem], 0); d = c - O; d = d / (np.linalg.norm(d) + 1e-6); p = O + d * (np.max([np.linalg.norm(np.array(T[m]) - O) for m in mem]) + 95)   # beyond the farthest member tip + its name label
            if fname == 'things people do': p = p + np.array([120, -40])   # v3: v2d risk 3 — label sat ~7 px above 'transport'; moved right/up into clear void
            cap(pc, (min(max(p[0], 150), 1130), min(max(p[1], 36), 690)), fname, 28, col=col, font=F_B)
    return pc.finish()
if __name__ == '__main__':
    only = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4, 5, 6, 7, 8, 16, 17, 18, 19, 20]
    for n in only:
        NEWBOX.pop(str(n), None)
        im = homes(n) if n <= 8 else b064(n) if n <= 15 else concept(n)
        im.save(os.path.join(NV, f'p{n:02d}.jpg'), quality=95); im.save(os.path.join(NP, f'p{n:02d}.jpg'), quality=95)
    rb_p = os.path.join(H, 'restore_boxes_v1.json'); rb = json.load(open(rb_p))
    for n in only: rb[str(n)] = NEWBOX.get(str(n), [])
    json.dump(rb, open(rb_p, 'w'), indent=0); print('composed', only)
