#!/usr/bin/env python3
"""Unit 7 v1 NEW VISUAL bases (Hadi 2026-12-13 00:23, UNIT.md § 80% GATE = ACTUAL VISUALS). Where the staging film has no picture
for the LOCKED beat (B067 rewrite, B068 third axis, B068.1, B071 pull-back, B076, B073 purpose steps, B075.1, B072, B078, B081,
B082, B079 are black/void/caption-only or old-order on staging) a NEW panel is composed BY CODE from our own film material:
  - the computer void of our film (unit-06 groundtruth nocap_p/p16_film.jpg = staging B063 void frame),
  - our B064 frame (unit-06 nocap_p/p19_film.jpg: house arrow + boat bundle + houseboat step from one origin),
  - our staging B066-B068 frames (groundtruth/v1/nocap) for the homes map look, and the film's own assets
    (b066 timber-cabin ceramic, b068 label PNGs floor area/age/wood/brick/stone, b059 '?' chip, void-house/houseboat/boatness labels),
  - the geometry of ChatGPT's intake home_space.py (12 HOMES + seeded 13th as in staging b066/b068, area_age x[1.55,-1.63], yaw 17 deg,
    pitch 68 deg, material tiers wood +1 / brick 0 / stone -1 x128 px, material inks) and purpose_return.py (purpose groups
    patrol / sport / transport / home),
  - one new ceramic prop: stone cottage (PROMPTS.md A0), same glaze as the film's timber cabin / stone manor.
Thick-arrow style = our B064 frame (cream edge highlight, darker rim, small heads, glowing origin). Every word is placed here and
listed in restore_boxes_v1.json (restored pixel-exact after the comic grade). Sources per panel in desc (make_desc_v1.py).
Writes groundtruth/v1/newvis/pNN.jpg and groundtruth/v1/nocap_p/pNN.jpg (the restyle input for every panel)."""
import os, json, math, glob, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, 'groundtruth/v1')
NV = os.path.join(G, 'newvis'); NP = os.path.join(G, 'nocap_p'); os.makedirs(NV, exist_ok=True); os.makedirs(NP, exist_ok=True)
U6 = os.path.join(H, '..', 'unit-06', 'groundtruth/v1/nocap_p')
A = os.path.expanduser('~/workspace/section-zero/polish/work/u04-staging/system/scenes/assets/computer/')
W, HH, SS = 1280, 720, 2
F_SB = '/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf'; F_B = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
LAB = (232, 230, 238); LEAD = (104, 102, 106)
NEWBOX = {}
def void(): return Image.open(os.path.join(U6, 'p16_film.jpg')).convert('RGB').resize((W, HH))
def b064(): return Image.open(os.path.join(U6, 'p19_film.jpg')).convert('RGB').resize((W, HH))
class Pic:
    """2x supersampled RGBA overlay on a 1x base; finish() composites."""
    def __init__(s, base, n): s.base = base; s.n = n; s.ov = Image.new('RGBA', (W * SS, HH * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.ov); s.post = []
    def P(s, p): return (p[0] * SS, p[1] * SS)
    def line(s, a, b, col, w, alpha=255): s.d.line([s.P(a), s.P(b)], fill=tuple(col) + (alpha,), width=max(1, int(w * SS)))
    def dashed(s, a, b, col, w=3, dash=9, gap=7, alpha=255):
        L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; t = 0
        while t < L:
            e = min(t + dash, L); s.line((a[0] + ux * t, a[1] + uy * t), (a[0] + ux * e, a[1] + uy * e), col, w, alpha); t += dash + gap
    def arrow(s, a, b, col, w=8, head=None, alpha=255, rim=True):
        col = tuple(int(c) for c in col); head = head or max(12, w * 2.4)
        L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; px, py = -uy, ux
        sx, sy = b[0] - ux * head, b[1] - uy * head
        dark = tuple(int(c * .55) for c in col); light = tuple(min(255, int(c + (255 - c) * .6)) for c in col)
        if rim: s.line(a, (sx, sy), dark, w + 2.2, alpha)
        s.line(a, (sx, sy), col, w, alpha)
        if w >= 4: s.line((a[0] - px * w * .22, a[1] - py * w * .22), (sx - px * w * .22, sy - py * w * .22), light, max(1.2, w * .28), alpha)
        hw = head * .48 + (1.1 if rim else 0)
        tri = [s.P(b), s.P((sx + px * hw, sy + py * hw)), s.P((sx - px * hw, sy - py * hw))]
        if rim: s.d.polygon(tri, fill=dark + (alpha,))
        hw2 = head * .42; tri2 = [s.P((b[0] - ux * 1.2, b[1] - uy * 1.2)), s.P((sx + px * hw2, sy + py * hw2)), s.P((sx - px * hw2, sy - py * hw2))]
        s.d.polygon(tri2, fill=col + (alpha,))
    def glow(s, p, r, col, a=150):
        R = r * SS; B = int(R * 3); g = Image.new('RGBA', (2 * B, 2 * B), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse([B - R, B - R, B + R, B + R], fill=tuple(col) + (a,))
        g = g.filter(ImageFilter.GaussianBlur(R * .55)); x0, y0 = int(p[0] * SS - B), int(p[1] * SS - B)
        full = Image.new('RGBA', s.ov.size, (0, 0, 0, 0)); full.paste(g, (x0, y0)); s.ov = Image.alpha_composite(s.ov, full); s.d = ImageDraw.Draw(s.ov)
    def halo(s, pts, col, a=46, r=46):
        g = Image.new('RGBA', s.ov.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for p in pts: gd.ellipse([(p[0] - r) * SS, (p[1] - r) * SS, (p[0] + r) * SS, (p[1] + r) * SS], fill=tuple(col) + (a,))
        if len(pts) > 1: gd.line([s.P(p) for p in pts], fill=tuple(col) + (a,), width=int(r * 2 * SS), joint='curve')
        g = g.filter(ImageFilter.GaussianBlur(r * .6 * SS)); s.ov = Image.alpha_composite(s.ov, g); s.d = ImageDraw.Draw(s.ov)
    def poly(s, pts, col, a): s.d.polygon([s.P(p) for p in pts], fill=tuple(col) + (a,))
    def text(s, xy, t, size, col=LAB, font=F_SB, anchor='mm', alpha=255):
        f = ImageFont.truetype(font, size * SS); X = (xy[0] * SS, xy[1] * SS)
        bb = s.d.textbbox(X, t, font=f, anchor=anchor)
        pad = 24 * SS; x0, y0 = max(0, int(bb[0] - pad)), max(0, int(bb[1] - pad)); x1, y1 = min(s.ov.size[0], int(bb[2] + pad)), min(s.ov.size[1], int(bb[3] + pad))
        sh = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((X[0] - x0, X[1] - y0), t, font=f, anchor=anchor, fill=(0, 0, 0, 170))
        s.ov.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * SS)), (x0, y0)); s.d = ImageDraw.Draw(s.ov)
        s.d.text(X, t, font=f, anchor=anchor, fill=tuple(col) + (alpha,))
        box = [bb[0] / SS, bb[1] / SS, (bb[2] - bb[0]) / SS, (bb[3] - bb[1]) / SS]; NEWBOX.setdefault(str(s.n), []).append([round(v, 1) for v in box])
        return box
    def paste(s, img, box, op=1.0, record=True):
        x, y, w, h = box; im = img.convert('RGBA').resize((int(w * SS), int(h * SS)), Image.LANCZOS)
        if op < 1: a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * op).astype('uint8'); im = Image.fromarray(a)
        s.ov.alpha_composite(im, (int(x * SS), int(y * SS)))
        if record: NEWBOX.setdefault(str(s.n), []).append([x, y, w, h])
    def finish(s, dim=None):
        base = s.base.convert('RGBA')
        if dim is not None: base = Image.blend(base, void().convert('RGBA'), dim)
        out = Image.alpha_composite(base, s.ov.resize((W, HH), Image.LANCZOS)).convert('RGB')
        return out
def cutout(path):
    im = Image.open(path).convert('RGBA'); a = np.asarray(im).astype(float)
    wht = (a[..., :3].min(2) > 238); al = np.where(wht, 0, 255).astype('uint8')
    im.putalpha(Image.fromarray(al).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))); return im.crop(im.getbbox())
CABIN = Image.open(A + 'b066/timber-cabin.png').convert('RGBA')
COTT = cutout(sorted(glob.glob(os.path.join(H, 'comic_v1', 'media-generation-u07-a0-stone-cottage-*.png')))[-1])
QCHIP = Image.open(A + 'b059/slot-question.png').convert('RGBA')
LBL = {k: Image.open(A + f'b068/label-{k}.png').convert('RGBA') for k in ('floor-area', 'age', 'wood', 'brick', 'stone')}
# ---------------- homes local map (home_space.py geometry; staging b066/b068 centre (640,358)) ----------------
HOMES = [('timber cabin', 48, 75, 'wood'), ('wood bungalow', 92, 32, 'wood'), ('frame farmhouse', 185, 115, 'wood'), ('timber lodge', 260, 22, 'wood'),
         ('brick terrace', 78, 110, 'brick'), ('brick duplex', 152, 45, 'brick'), ('brick villa', 227, 84, 'brick'), ('brick townhouse', 101, 12, 'brick'),
         ('stone cottage', 65, 143, 'stone'), ('stone farmhouse', 174, 94, 'stone'), ('stone manor', 284, 135, 'stone'), ('stone courtyard house', 135, 56, 'stone'),
         ('brick home 13 (seeded)', 248, 100, 'brick')]
INK = {'wood': (237, 197, 136), 'brick': (227, 146, 170), 'stone': (148, 199, 204)}   # home_space.py INK (BGR) as RGB
CREAM = (216, 185, 134); C = (640, 358)
def homes(cottage_near=False, rot=0.0, h=0.0):
    aa = np.array([(a, b) for _, a, b, _ in HOMES], float)
    if cottage_near: aa[8] = (55, 82)   # PROPOSED data change for the locked line "Same size, same age." (intake: 65 m2, 143 yr)
    aa = (aa - aa[:12].mean(0)) * [1.55, -1.63]
    z = np.array([{'wood': 1, 'brick': 0, 'stone': -1}[m] for *_, m in HOMES], float); lv = z * 128 * h; lv -= lv.mean()
    yaw, pitch = math.radians(17) * rot, math.radians(68) * rot
    x, y = aa.T; hor = x * math.cos(yaw) - y * math.sin(yaw); dep = x * math.sin(yaw) + y * math.cos(yaw)
    pts = np.stack([hor, dep * math.cos(pitch) - lv * math.sin(pitch)], -1)
    proj = lambda xy, lvl: (C[0] + xy[0] * math.cos(yaw) - xy[1] * math.sin(yaw), C[1] + (xy[0] * math.sin(yaw) + xy[1] * math.cos(yaw)) * math.cos(pitch) - lvl * math.sin(pitch))
    return [(C[0] + p[0], C[1] + p[1]) for p in pts], proj, {m: lv[[i for i, hh in enumerate(HOMES) if hh[3] == m][0]] for m in INK}
def map2d(n, glow2=False, chip=False):
    pc = Pic(void(), n); pts, proj, _ = homes(cottage_near=True)
    pc.line(C, (C[0] + 240, C[1]), (102, 120, 116), 1.6); pc.line(C, (C[0], C[1] - 155), (102, 120, 116), 1.6)
    pc.paste(LBL['floor-area'], [895.0, 342.5, 131, 31]); pc.paste(LBL['age'], [611.5, 172.0, 57, 32])
    for i, p in enumerate(pts):
        hi = i in (0, 8)
        pc.arrow(C, p, CREAM, 4.2 if hi else 3.6, alpha=255 if (hi or not glow2) else 80, rim=False)
    if glow2:
        for i in (0, 8): pc.glow(pts[i], 15, (255, 226, 160), 120)
        for i in (0, 8): pc.arrow(C, pts[i], (246, 222, 170), 4.6, rim=False)
    pc.glow(C, 9, (249, 210, 116), 200)
    pc.paste(CABIN, [191.5, 295.4, 145, 101.2], record=False)
    pc.paste(COTT, [190.0, 150.0, 150, 104], record=False)
    pc.line((337, 350), (pts[0][0] - 8, pts[0][1] + 2), LEAD, 1.4); pc.line((340, 205), (pts[8][0] - 8, pts[8][1] - 2), LEAD, 1.4)
    pc.text((262, 418), 'timber cabin', 26); pc.text((262, 272), 'stone cottage', 26)
    if chip: pc.paste(QCHIP, [540, 156, 52, 52])
    return pc.finish()
def p03(): return map2d(3, glow2=True)
def p04(): return map2d(4, glow2=True, chip=True)
def map3d(n, h, mat, hilite=False, axis_rise=None, tiers=False, labels=True):
    pc = Pic(void(), n); pts, proj, lv = homes(cottage_near=True, rot=1.0, h=h)
    fl = [proj(c, 0) for c in [(-230, -120), (230, -120), (230, 120), (-230, 120)]]
    pc.poly(fl, (90, 120, 130), 22); [pc.line(fl[i], fl[(i + 1) % 4], (70, 92, 98), 1.2) for i in range(4)]
    fa = proj((240, 0), 0); ag = proj((0, -155), 0)
    pc.line(C, fa, (102, 120, 116), 1.6); pc.line(C, ag, (102, 120, 116), 1.6)
    pc.text((fa[0] + 44, fa[1] + 16), 'floor area', 24, col=(203, 215, 207))
    if not tiers: pc.text((ag[0] - 4, ag[1] - 22), 'age', 24, col=(203, 215, 207))   # fresh check v1 P8: 'age' half-hidden under the wood plane -> not drawn with tiers
    if tiers:
        for k, m in enumerate(INK):
            q = [proj(c, lv[m]) for c in [(-220, -110), (220, -110), (220, 110), (-220, 110)]]
            pc.poly(q, INK[m], 16); [pc.line(q[i], q[(i + 1) % 4], tuple(int(c * .5) for c in INK[m]), 1.2) for i in range(4)]
    if axis_rise is not None:   # third axis rising perpendicular to the floor (mirrors the speed rise, B038)
        top = (C[0], C[1] - 230); mid = (C[0], C[1] - 230 * axis_rise)
        pc.arrow(C, mid, (203, 215, 207), 3.0, head=12, rim=False); pc.dashed(mid, top, (203, 215, 207), 2, alpha=120)
        pc.text((C[0] + 70, C[1] - 236), 'material', 26, col=(203, 215, 207))
    for i, p in enumerate(pts):
        m = HOMES[i][3]; col = INK[m] if mat else CREAM
        a = 255 if (not hilite or i in (0, 8)) else 95
        pc.arrow(C, p, col, 4.4 if (hilite and i in (0, 8)) else 3.6, alpha=a, rim=False)
    if hilite:
        for i in (0, 8): pc.glow(pts[i], 13, (255, 230, 170), 110)
        a, b = pts[0], pts[8]; x = max(a[0], b[0]) + 30
        pc.dashed((x, a[1]), (x, b[1]), (232, 230, 238), 2, alpha=200)
        pc.arrow((x, (a[1] + b[1]) / 2), (x, a[1] + 4), (232, 230, 238), 2, head=10, rim=False); pc.arrow((x, (a[1] + b[1]) / 2), (x, b[1] - 4), (232, 230, 238), 2, head=10, rim=False)
        pc.paste(CABIN, [150, 210, 145, 101.2], record=False); pc.paste(COTT, [150, 420, 150, 104], record=False)
        pc.line((300, 262), (a[0] - 8, a[1]), LEAD, 1.4); pc.line((305, 470), (b[0] - 8, b[1]), LEAD, 1.4)
        pc.text((222, 330), 'timber cabin', 26); pc.text((225, 545), 'stone cottage', 26)
    if labels and mat and not hilite:
        for k, m in enumerate(INK):
            ip = [i for i, hh in enumerate(HOMES) if hh[3] == m]; far = max(ip, key=lambda i: pts[i][0])
            pc.line(pts[far], (1000, 214 + k * 126), LEAD, 1.2)
            pc.paste(LBL[m], [1004, 198 + k * 126] + list(LBL[m].size))
    pc.glow(C, 9, (249, 210, 116), 200)
    return pc.finish()
def p05(): return map3d(5, h=0.0, mat=False, axis_rise=0.6)
def p07(): return map3d(7, h=1.0, mat=True, hilite=True)
def p08(): return map3d(8, h=1.0, mat=True, tiers=True)
# ---------------- origin view (our B064 frame geometry) ----------------
O = (278.0, 510.1); HT = (421.3, 208.5); HCOL = (246, 207, 117)
BT = {'patrol': (872, 397), 'home': (962, 386), 'sport': (884, 484), 'transport': (1004, 504)}
PCOL = {'patrol': (96, 176, 230), 'home': (244, 160, 112), 'sport': (232, 124, 170), 'transport': (104, 210, 150)}
def house_cluster(pc, spread, alpha=200, mats=False):
    rng = np.random.default_rng(13); off = rng.normal(0, 1, (13, 2)); off -= off.mean(0); off *= spread
    m_of = [HOMES[i][3] for i in range(13)]
    for i, (dx, dy) in enumerate(off):
        col = INK[m_of[i]] if mats else HCOL
        pc.arrow(O, (HT[0] + dx, HT[1] + dy), col, 1.6, head=9, alpha=alpha, rim=False)
def p09():   # B071 pull back: the 13 home shafts draw together into the house arrow
    pc = Pic(b064(), 9)
    rng = np.random.default_rng(13); off = rng.normal(0, 1, (13, 2)); off -= off.mean(0)
    # fresh check v1 P9: radiating dashes read as a burst -> the 13 home tips (where they were up close, faint) each send a small arrow INTO the house tip
    for dx, dy in np.clip(off, -1.6, 1.6) * 48:
        a = (HT[0] + dx, HT[1] + dy); pc.glow(a, 4, (246, 207, 117), 120)
        pc.arrow(a, (HT[0] + dx * .32, HT[1] + dy * .32), (246, 207, 117), 1.4, head=8, alpha=150, rim=False)
    house_cluster(pc, 6, 230)
    pc.glow(HT, 22, (255, 230, 160), 90)
    return pc.finish()
MSTEP = {'wood': (-0.86, -0.51), 'brick': (-0.42, -0.91), 'stone': (-0.99, 0.12)}
def p10():   # B076 s1 close view at the house tip: the cluster keeps three material sub-bundles
    pc = Pic(void(), 10); cx, cy = 700, 330
    far = (cx - 0.43 * 900, cy + 0.9 * 900)
    rng = np.random.default_rng(7)
    cen = {'wood': (-95, -40), 'brick': (10, -80), 'stone': (95, 30)}
    for i in range(13):
        m = HOMES[i][3]; c = cen[m]; t = (cx + c[0] + rng.normal(0, 22), cy + c[1] + rng.normal(0, 18))
        pc.arrow(far, t, INK[m], 2.6, head=13, alpha=230, rim=False)
    pc.arrow(far, (cx, cy), HCOL, 6.5, head=26)
    pc.glow((cx, cy), 8, (255, 244, 214), 220)
    for k, m in enumerate(INK):
        c = cen[m]; pc.halo([(cx + c[0], cy + c[1])], INK[m], 40, 50)
    pc.paste(Image.open(A + 'labels/void-house.png'), [790, 150, 170, 86])
    pc.line((805, 240), (cx + 8, cy - 8), LEAD, 1.4)
    return pc.finish()
def p11():   # B076 s2 each material leaves a small step; copies carried back to the origin (like B063)
    pc = Pic(b064(), 11); house_cluster(pc, 10, 160, mats=True)
    for m, (ux, uy) in MSTEP.items():
        a = HT; b = (HT[0] + ux * 42, HT[1] + uy * 42); pc.arrow(a, b, INK[m], 3.2, head=11, rim=False)
        oc = (O[0] + ux * 120, O[1] + uy * 120)
        for t in (.35, .7): s0 = (b[0] + (O[0] - HT[0]) * t, b[1] + (O[1] - HT[1]) * t); pc.dashed((s0[0] - ux * 42, s0[1] - uy * 42), s0, INK[m], 1.6, alpha=70)
        pc.dashed(O, oc, INK[m], 3.2)
        pc.arrow((oc[0] - ux * 14, oc[1] - uy * 14), oc, INK[m], 3.2, head=12, rim=False)
        pc.text((oc[0] + ux * 40, oc[1] + uy * 26), m, 26, col=INK[m])
    return pc.finish()
def purpose_steps(pc, labels=True, copies=False):
    S = {'patrol': (30, -62), 'sport': (40, 58), 'transport': (52, 52)}
    for k, (dx, dy) in S.items():
        a = BT[k]; b = (a[0] + dx, a[1] + dy); pc.dashed(a, b, PCOL[k], 3); pc.arrow((b[0] - dx * .2, b[1] - dy * .2), b, PCOL[k], 3, head=11, rim=False)
        LP = {'patrol': (b[0] + 4, b[1] - 22), 'sport': (b[0] - 52, b[1] + 6), 'transport': (b[0] + 70, b[1] + 8)}
        if labels: pc.text(LP[k], k, 26, col=PCOL[k])
    return S
def p12():   # B073 s1-2 the boat map in view (no re-zoom); the houseboat's existing small step brightens, pointing toward house
    pc = Pic(b064(), 12); a, b = (936, 452), (963, 393)
    pc.glow(a, 14, (255, 240, 220), 150); pc.dashed(a, b, (255, 246, 230), 3.2); pc.arrow((a[0] + (b[0] - a[0]) * .7, a[1] + (b[1] - a[1]) * .7), b, (255, 246, 230), 3.2, head=12, rim=False)
    pc.glow(b, 16, HCOL, 150)
    return pc.finish()
def p13():   # B073 s3 cutter's step toward patrol, the others toward sport and transport (no re-zoom into boat space)
    pc = Pic(b064(), 13); purpose_steps(pc); return pc.finish()
def p14():   # B075.1 inside the boat category, the small steps sort boats into kinds
    pc = Pic(b064(), 14)
    for k, c in BT.items(): pc.halo([c], PCOL[k], 54, 30)
    purpose_steps(pc)
    pc.text((1004, 352), 'home', 26, col=PCOL['home'])
    return pc.finish()
def p15():   # B072 boats and houses trace back to one origin
    pc = Pic(b064(), 15); house_cluster(pc, 10, 170, mats=True)
    for m, (ux, uy) in MSTEP.items(): pc.arrow(HT, (HT[0] + ux * 34, HT[1] + uy * 34), INK[m], 2.6, head=10, rim=False)
    purpose_steps(pc, labels=False)
    pc.dashed(HT, O, (255, 240, 200), 2.2, alpha=150); pc.dashed((935, 455), O, (255, 240, 220), 2.2, alpha=150)
    pc.glow(O, 30, (255, 236, 170), 170); pc.glow(O, 10, (255, 250, 230), 240)
    return pc.finish()
# ---------------- concept space: 13 directions (B078, B081, B082, B079) ----------------
OC0 = (640, 392); OC = (640, 452); KS = 0.80   # PDF v1 fix: star scaled 0.80 and moved down 60 px so the balloons get a clear top band (never over the picture)
D13 = {  # name: (colour, angle L0 deg, angle L1 deg, length)
 'boat': ((244, 214, 236), 12, 18, 245), 'house': (HCOL, 64, 40, 215), 'brick': (INK['brick'], 88, 62, 175),
 'wood': (INK['wood'], 114, 142, 190), 'stone': (INK['stone'], 158, 164, 200),
 'patrol': (PCOL['patrol'], -2, -18, 200), 'sport': (PCOL['sport'], -22, -38, 185), 'transport': (PCOL['transport'], -48, -58, 210),
 'home': (PCOL['home'], 48, 96, 165),
 'floor area': ((190, 204, 170), 196, 196, 180), 'size': ((200, 188, 242), 222, 222, 200), 'age': ((140, 214, 204), 244, 242, 185), 'speed': ((222, 224, 230), 268, 262, 175)}
FAM = [('nature', ['wood', 'stone'], (150, 200, 120), (262, 262)), ('things people make', ['boat', 'house', 'brick'], (240, 200, 120), (930, 178)),
       ('how we describe', ['size', 'age', 'speed'], (180, 170, 240), (400, 640)), ('things people do', ['patrol', 'sport', 'transport'], (110, 190, 230), (930, 640))]
def tip(name, lay, k=1.0):
    c, a0, a1, L = D13[name]; a = math.radians(a1 if lay else a0); return (OC[0] + math.cos(a) * L * k * KS, OC[1] - math.sin(a) * L * k * KS)
def concept(n, moved=(), fams=(), new=(), ghosts=False, labels=True):
    pc = Pic(void(), n)
    if ghosts:
        rng = np.random.default_rng(79)
        for i in range(46):
            a = rng.uniform(0, 2 * math.pi); L = rng.uniform(90, 230) * KS; t = (OC[0] + math.cos(a) * L, OC[1] - math.sin(a) * L * .8)
            pc.arrow(OC, t, (120, 140, 160), 1.3, head=7, alpha=70, rim=False)
    for fname, mem, col, _ in FAM:
        if fname in fams: pc.halo([tip(m, True, .8) for m in mem], col, 34, 34)
    for name, (c, a0, a1, L) in D13.items():
        lay = name in moved
        if lay and a0 != a1:   # motion trail: dashed ghost of where it came from
            pc.dashed(OC, tip(name, False, .92), c, 1.6, alpha=70)
        pc.arrow(OC, tip(name, lay), c, 5.2 if name in new else 4.4)
        if name in new: pc.glow(tip(name, lay), 12, c, 120)
    pc.glow(OC, 12, (255, 236, 170), 210)
    if labels:
        for name in D13:
            t = tip(name, name in moved); a = math.atan2(-(t[1] - OC[1]), t[0] - OC[0])
            pc.text((t[0] + math.cos(a) * 46, t[1] - math.sin(a) * 26), name, 24, col=D13[name][0])
    for fname, mem, col, at in FAM:
        if fname in fams: pc.text((OC[0] + (at[0] - OC0[0]) * KS, OC[1] + (at[1] - OC0[1]) * KS), fname, 30, col=col, font=F_B)
    return pc.finish()
ALL = list(D13)
def p16(): return concept(16, new=('size', 'age', 'speed'))
def p17(): return concept(17, moved=('wood', 'stone'), fams=('nature',))
def p18(): return concept(18, moved=('wood', 'stone', 'boat', 'house', 'brick', 'size', 'age', 'speed', 'home'), fams=('nature', 'things people make', 'how we describe'))
def p19(): return concept(19, moved=ALL, fams=tuple(f[0] for f in FAM))
def p20(): return concept(20, moved=ALL, ghosts=True)
MAKE = {12: p12, 3: p03, 4: p04, 5: p05, 7: p07, 8: p08, 9: p09, 10: p10, 11: p11, 13: p13, 14: p14, 15: p15, 16: p16, 17: p17, 18: p18, 19: p19, 20: p20}
if __name__ == '__main__':
    import sys
    only = {int(x) for x in sys.argv[1:]}
    for n, f in MAKE.items():
        if only and n not in only: continue
        im = f(); im.save(os.path.join(NV, f'p{n:02d}.jpg'), quality=95); im.save(os.path.join(NP, f'p{n:02d}.jpg'), quality=95)
    rb_p = os.path.join(H, 'restore_boxes_v1.json'); rb = json.load(open(rb_p)) if os.path.exists(rb_p) else {}
    B064L = [[858.5, 557.5, 253, 95], [954.0, 167.5, 292, 95], [179.5, 52.5, 177, 95]]   # house/houseboat/boatness label boxes of our B064 frame (unit-06 restore_boxes_v1.json)
    for k, v in NEWBOX.items(): rb[k] = v
    for k in ('9', '11', '12', '13', '14', '15'):
        if not only or int(k) in only: rb[k] = rb.get(k, []) + [b for b in B064L if b not in rb.get(k, [])]
    json.dump(rb, open(rb_p, 'w'), indent=0)
    json.dump(sorted(MAKE), open(os.path.join(H, 'newvis_panels_v1.json'), 'w'))
    print('new visual bases', sorted(n for n in MAKE if not only or n in only), {k: len(v) for k, v in NEWBOX.items()})
