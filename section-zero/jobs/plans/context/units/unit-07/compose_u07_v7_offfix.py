#!/usr/bin/env python3
"""Unit 7 v7 OFF-panel fix compose (row 62162 UPDF-U07-V6-OFF-FIX-2113, CTXREV-2143-1214).
fresh_check_v6.md: 13 CONFIRMED / 7 OFF (P1-P4,P6,P7,P11). Pure PIL compose over the
existing render_v3 Blender renders (rNN.png + rtNN.json tip pixels); v6/v3 compose
untouched and reproducible. Fixes, per desc_v6.json panel text:
 P1 cabin+manor props ON their arrow tips (tip touches prop inner edge, glow ring at tip)
 P2 same props on tips + 'house' label restored + 'floor area'/'age' words AT the leaning
    directions (leader line to a strongly-leaning shaft / to a tip on the age turn)
 P3 cabin+cottage props on their side-by-side tips, both tips glow-ringed brighter
 P4 1.5x push-in crop on the pair (was 1.12x), '?' chip beside the two tips
 P6 cabin/cottage pair present together on tips; wood/brick/stone labels beside a
    same-colour tip of each group (ringed), not a top-right legend stack
 P7 props on tips + white double-headed rod between the two tips marking the gap
 P11 wood/brick/stone labels at the material steps off the house tip (origin-copy
    labels from compose_u07_v3.b064 kept)
Writes render_v7off/pNN.jpg (1280x720 unlettered) + pNN_lettered.jpg (1606x903 proof,
balloons from desc_v6 via unit-01 lettering, hand-placed in clear void).
PDF rebuild + producer-excluded recheck are NOT done here (parent)."""
import json, math, os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('U07_R', os.path.join(H, 'render_v3'))
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..', 'unit-01'))
import compose_u07_v3 as C
import lettering as Lt
Lt.SWITCH_MAX = 0
from newvis_u07 import Pic, CABIN, COTT, QCHIP, INK, F_B
MANOR = C.MANOR
OUT = os.path.join(H, 'render_v7off'); os.makedirs(OUT, exist_ok=True)
GOLD = (255, 226, 150); WHITE = (245, 245, 250)

def load(n):
    return Image.open(os.path.join(H, 'render_v3', f'r{n:02d}.png')).convert('RGB'), \
           json.load(open(os.path.join(H, 'render_v3', f'rt{n:02d}.json')))

def ring(pc, tip, r=30, col=GOLD, w=3.5):
    pc.glow(tip, r * 0.9, col, a=110)
    pc.d.ellipse([(tip[0] - r) * 2, (tip[1] - r) * 2, (tip[0] + r) * 2, (tip[1] + r) * 2],
                 outline=tuple(col) + (255,), width=int(w * 2))

def prop_on_tip(pc, img, tip, origin, h, mode='out'):
    """Prop sits ON the tip: the arrowhead touches the prop's inner edge.
    mode 'out': centre beyond tip along origin->tip; 'above'/'below': prop stacked
    vertically with its bottom/top edge at the tip (pair tips are ~57px apart)."""
    w = img.width / img.height * h
    if mode == 'above': cx, cy = tip[0], tip[1] - h / 2 + 6
    elif mode == 'below': cx, cy = tip[0], tip[1] + h / 2 - 6
    else:
        d = np.array(tip, float) - np.array(origin, float); d = d / (np.linalg.norm(d) + 1e-6)
        c = np.array(tip, float) + d * (h * 0.40); cx, cy = c
    x = min(max(6, cx - w / 2), 1274 - w); y = min(max(6, cy - h / 2), 714 - h)
    pc.paste(img, (x, y, w, h)); return (x, y, w, h)

def cap(pc, xy, t, size=21, col=(236, 236, 240), anchor='mm', font=None):
    return C.cap(pc, xy, t, size, col=col, anchor=anchor, font=font or C.NV0.F_SB)

def house_label(pc, T):
    # same spot logic as compose_u07_v3 homes(1): below the incoming bundle
    fb = C.proj(1, [[-4.0, 0, 0]])[0][0]; O = np.array(T['_origin'])
    u = (np.array(fb) - O); u = u / (np.linalg.norm(u) + 1e-6)
    nv = np.array([-u[1], u[0]]); nv = nv if nv[1] > 0 else -nv
    p = O + u * 250 + nv * 78
    cap(pc, (p[0], p[1]), 'house', 30, col=(246, 207, 117), font=F_B)

def pair(pc, T, h=68, names=True, both=False):
    """Cabin (upper tip) + cottage (lower tip) props on tips, glow-ringed."""
    a, b = T['timber cabin'], T['stone cottage']
    p1 = prop_on_tip(pc, CABIN, a, T['_origin'], h, 'above')
    p2 = prop_on_tip(pc, COTT, b, T['_origin'], h, 'below')
    ring(pc, a, 30); ring(pc, b, 30)   # over prop edges: highlight reads at page size
    if names:
        cap(pc, (p1[0] + p1[2] / 2, p1[1] - 16), 'timber cabin', 20)
        cap(pc, (p2[0] + p2[2] / 2, p2[1] + p2[3] + 16), 'stone cottage', 20)
    if both:
        cap(pc, (max(p1[0] + p1[2], p2[0] + p2[2]) + 18, (a[1] + b[1]) / 2),
            'both: 48 sq m, 75 yr', 20, col=(255, 232, 186), anchor='lm')
    return p1, p2

def p1():
    base, T = load(1); pc = Pic(base, 1)
    cb = prop_on_tip(pc, CABIN, T['timber cabin'], T['_origin'], 84)
    mn = prop_on_tip(pc, MANOR, T['stone manor'], T['_origin'], 84)
    ring(pc, T['timber cabin'], 28); ring(pc, T['stone manor'], 28)
    cap(pc, (cb[0] + cb[2] + 12, cb[1] + cb[3] / 2 - 13), 'timber cabin', 21, anchor='lm')
    cap(pc, (cb[0] + cb[2] + 12, cb[1] + cb[3] / 2 + 14), '48 sq m, 75 yr', 19, anchor='lm')
    cap(pc, (mn[0] - 12, mn[1] + mn[3] / 2 - 13), 'stone manor', 21, anchor='rm')
    cap(pc, (mn[0] - 12, mn[1] + mn[3] / 2 + 14), '284 sq m, 135 yr', 19, anchor='rm')
    house_label(pc, T)
    return pc.finish()

def p2():
    base, T = load(2); pc = Pic(base, 2); O = np.array(T['_origin'])
    cb = prop_on_tip(pc, CABIN, T['timber cabin'], T['_origin'], 88)
    mn = prop_on_tip(pc, MANOR, T['stone manor'], T['_origin'], 88)
    ring(pc, T['timber cabin'], 28); ring(pc, T['stone manor'], 28)
    cap(pc, (cb[0] + cb[2] + 12, cb[1] + cb[3] / 2 - 13), 'timber cabin', 21, anchor='lm')
    cap(pc, (cb[0] + cb[2] + 12, cb[1] + cb[3] / 2 + 14), '48 sq m, 75 yr', 19, anchor='lm')
    cap(pc, (mn[0] - 12, mn[1] + mn[3] / 2 - 13), 'stone manor', 21, anchor='rm')
    cap(pc, (mn[0] - 12, mn[1] + mn[3] / 2 + 14), '284 sq m, 135 yr', 19, anchor='rm')
    house_label(pc, T)
    # 'floor area' where the numbers lean: leader to the manor shaft (biggest home,
    # leans farthest from 'house'); word in the clear void left of that shaft.
    man = np.array(T['stone manor']); shaft = O + (man - O) * 0.55
    pc.line((262, 170), tuple(shaft), (200, 205, 220), 2.2, alpha=200)
    pc.glow(tuple(shaft), 7, WHITE, a=160)
    cap(pc, (254, 170), 'floor area', 26, col=(255, 232, 186), anchor='rm', font=F_B)
    cap(pc, (254, 200), 'how far it leans', 19, col=(210, 212, 222), anchor='rm')
    # 'age' where the turn is read: leader to a tip on the round-the-origin turn
    # (stone courtyard house, right side); word in the right void.
    tip = np.array(T['stone courtyard house'])
    pc.line((952, 372), tuple(tip + np.array([26, -6])), (200, 205, 220), 2.2, alpha=200)
    pc.glow(tuple(tip), 7, WHITE, a=160)
    cap(pc, (960, 360), 'age', 26, col=(255, 232, 186), anchor='lm', font=F_B)
    cap(pc, (960, 392), 'which way round', 19, col=(210, 212, 222), anchor='lm')
    return pc.finish()

def p3():
    base, T = load(3); pc = Pic(base, 3)
    pair(pc, T, h=68, both=True)
    return pc.finish()

def p4():
    base, T = load(3)
    a, b = np.array(T['timber cabin']), np.array(T['stone cottage'])
    mid = (a + b) / 2; k = 1.5; w, h = 1280 / k, 720 / k   # pushed in on the pair
    x0 = min(max(0, mid[0] - w * 0.62), 1280 - w); y0 = min(max(0, mid[1] - h * 0.52), 720 - h)
    base = base.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((1280, 720), Image.LANCZOS)
    T = {kk: [(v[0] - x0) * k, (v[1] - y0) * k] for kk, v in T.items()}
    pc = Pic(base, 4)
    p1, p2 = pair(pc, T, h=92)
    a2, b2 = np.array(T['timber cabin']), np.array(T['stone cottage']); m2 = (a2 + b2) / 2
    q = 56  # '?' chip beside the two tips, just right of the pair
    pc.paste(QCHIP, (m2[0] + 78, m2[1] - q / 2, q, q))
    return pc.finish()

def p6():
    base, T = load(6); pc = Pic(base, 6)
    pair(pc, T, h=58, names=True)   # cabin/cottage pair still together
    # group labels beside a ringed same-colour tip of each group
    spots = [('wood', 'wood bungalow', (952, 128), 'lm'),
             ('brick', 'brick villa', (452, 656), 'rm'),
             ('stone', 'stone manor', (330, 78), 'rm')]
    for m, home, xy, anch in spots:
        tip = T[home]; ring(pc, tip, 24, col=INK[m], w=3)
        edge = (xy[0] + (6 if anch == 'rm' else -6), xy[1])
        pc.line(edge, tuple(np.array(tip) + (np.array(edge) - np.array(tip)) * 0.18),
                INK[m], 2.2, alpha=200)
        cap(pc, xy, m, 29, col=INK[m], anchor=anch, font=F_B)
    return pc.finish()

def p7():
    base, T = load(7); pc = Pic(base, 7)
    a, b = np.array(T['timber cabin'], float), np.array(T['stone cottage'], float)
    # white double-headed rod between the tips, marking the opening gap
    d = b - a; d = d / np.linalg.norm(d); A, B = a + d * 26, b - d * 26
    pc.line(tuple(A), tuple(B), (30, 34, 44), 11)          # dark rim so it reads over shafts
    pc.line(tuple(A), tuple(B), WHITE, 6.5)
    pc.arrow(tuple(A + d * 34), tuple(A), WHITE, w=6.5, head=30)
    pc.arrow(tuple(B - d * 34), tuple(B), WHITE, w=6.5, head=30)
    p1 = prop_on_tip(pc, CABIN, tuple(a), T['_origin'], 72, 'above')
    p2 = prop_on_tip(pc, COTT, tuple(b), T['_origin'], 72, 'below')
    ring(pc, tuple(a), 28); ring(pc, tuple(b), 28)
    cap(pc, (p1[0] + p1[2] + 12, p1[1] + p1[3] / 2), 'timber cabin', 21, anchor='lm')
    cap(pc, (p2[0] + p2[2] + 12, p2[1] + p2[3] / 2), 'stone cottage', 21, anchor='lm')
    return pc.finish()

def p11():
    base = C.b064(11)               # origin-copy labels etc., as v6
    _, T = load(11); pc = Pic(base, 11)
    spots = [('wood', (T['wood'][0] - 20, T['wood'][1]), 'rm'),
             ('brick', (T['brick'][0] + 18, T['brick'][1] - 4), 'lm'),
             ('stone', (T['stone'][0] + 20, T['stone'][1] + 6), 'lm')]
    for m, xy, anch in spots:       # labels at the steps off the house tip
        ring(pc, T[m], 15, col=INK[m], w=2.6)
        cap(pc, xy, m, 25, col=INK[m], anchor=anch, font=F_B)
    return pc.finish()

BUILD = {1: p1, 2: p2, 3: p3, 4: p4, 6: p6, 7: p7, 11: p11}
# balloon proof placement (1606x903 coords): clear void per panel, top-right default
BALLOON_XY = {1: ('bl', 28), 2: ('tr', 28), 3: ('bl', 28), 4: ('tr', 28),
              6: ('bl', 28), 7: ('tr', 28), 11: ('tr', 28)}

if __name__ == '__main__':
    desc = json.load(open(os.path.join(H, 'desc_v6.json')))
    only = [int(x) for x in sys.argv[1:]] or sorted(BUILD)
    for n in only:
        im = BUILD[n](); im.save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=95)
        panel = [p for p in desc['panels'] if p['panel'] == n][0]
        big = im.resize((1606, 903), Image.LANCZOS)
        side, y = BALLOON_XY[n]
        Ls = [Lt.layout(t, 0.40 * 1606, Lt.B_MAIN) for t in panel['balloons']]
        yy = 903 - 28 - sum(int(L['h']) + 18 for L in Ls) if side == 'bl' else y
        for L in Ls:
            x = int(1606 - L['w'] - 24) if side == 'tr' else 24
            Lt.draw(big, L, x, yy); yy += int(L['h']) + 18
        big.save(os.path.join(OUT, f'p{n:02d}_lettered.jpg'), quality=90)
        print(f'p{n:02d} written render_v7off/p{n:02d}.jpg + _lettered')
