#!/usr/bin/env python3
"""Unit 6 v5 panels (row 53008; folds 53609 straight local arrows, 53649 faded XY
grid, 53689 palette_v5.json, 53729 slot camera/device A placeholder).
Fixes CARRY_CHECK_U5 C1-C10: P1 = approved U5 P27/P141 end state (second-photo
pattern, 13 cream tags), ghosted marker + warm-white average/boatness tag carried
P1-P13, cream tags lit at tips (no salmon/lime chips), U5 colour map until B060
regroup, history->age visible relabel on the spoken word (C6, transcript unchanged),
one held framing P2-P5 (C7), wire cruise/houseboat P13 (C8), slight off-axis camera
so heads read as cones (C9), far side shot origin-left P15-P20 (C10).
Two yellow Staying-aboard arrows kept P10-P13+P18 (Hadi 03:07).
Every render via tools/render_slot.sh, one at a time. Writes panels_v5/pNN.jpg."""
import os, json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, 'panels_v5'); os.makedirs(OUT, exist_ok=True)
BLENDER = os.path.expanduser('~/workspace/tools/blender-4.2.23-linux-x64/blender')
SLOT = os.path.expanduser('~/workspace/section-zero/polish/tools/render_slot.sh')
PAL = json.load(open(os.path.join(H, 'palette_v5.json')))
CONCEPT = [tuple(round(c * 255) for c in x['color']) for x in PAL['concepts']]
AXIS = tuple(round(c * 255) for c in PAL['axis']['color'])
GRID = tuple(round(c * 255) for c in PAL['grid']['color'])
CREAM, INK, WARM = (245, 236, 214), (32, 28, 22), (255, 240, 214)
F = '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
FSB = '/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf'

# second-photograph pattern (U5 P141): name, angle deg (XZ), length, depth y
BOATS = [('runabout', 165, 2.30, .20), ('speedboat', 115, 2.00, -.30),
         ('hovercraft', 82, 1.90, .25), ('longship', 62, 1.70, -.15),
         ('trireme', 38, 1.90, .30), ('yacht', 18, 1.30, -.35),
         ('galleon', 2, 2.35, .15), ('carrack', -18, 2.20, -.20),
         ('cutter', -52, 1.85, .30), ('houseboat', -78, 1.95, -.25),
         ('coracle', -105, 1.60, .20), ('canoe', -128, 1.75, -.30),
         ('kayak', -168, 1.45, .10)]
COL = {b[0]: CONCEPT[i] for i, b in enumerate(BOATS)}

def vec(ang, y=0.0, toward=0.0):
    r = math.radians(ang)
    return [math.cos(r), y - toward, math.sin(r)]

def fan(lit=(), dim=0.55, axes=('speed', 'size', 'history'), pulse_axes=False, scale=0.82):
    A = []
    axdir = {'speed': (90, 0.0), 'size': (-28, 0.25), 'history': (-155, -0.2),
             'age': (-155, -0.2), 'price': (90, 0.0), 'carrying': (-28, 0.25),
             'time on board': (-155, -0.2)}
    for n in axes:
        ang, y = axdir[n]
        A.append(dict(name='ax_' + n, dir=vec(ang, y), len=2.55 * scale, col=list(AXIS),
                      w=PAL['axis']['radius'], head=0.13, alpha=1.5 if pulse_axes else 0.85))
    for name, ang, ln, y in BOATS:
        A.append(dict(name=name, dir=vec(ang, y * 0.45), len=ln * scale, col=list(COL[name]),
                      w=PAL['concept_radius'], head=0.19,
                      alpha=1.25 if name in lit else dim))
    # carried average + boatness (C3): warm-white, toward camera-right, never fades out
    A.append(dict(name='boatness', dir=vec(52, 0, toward=0.62), len=1.62 * scale,
                  col=list(WARM), w=0.036, head=0.13, alpha=1.1))
    return A

def spec(arrows, cam_loc=(2.6, -6.4, 1.7), look=(0, 0, 0.1), **kw):
    s = dict(arrows=arrows, cam=dict(loc=list(cam_loc), look=list(look), lens=42),
             samples=2, res=[768, 432], grid=dict(radius=3.4, step=0.5, col=list(GRID),
                                   w=PAL['grid']['radius']), marker=True, view='local')
    s.update(kw); return s

def wire_boat(cx, cy, cz, s, kind):
    """Wire-diagram boat (C8): hull + deck + cabin/funnel/mast as thin lit lines."""
    P = lambda x, z: [cx + x * s, cy, cz + z * s]
    hull = [(-1.0, .18), (-.82, -.12), (-.35, -.30), (.35, -.30), (.82, -.10), (1.05, .22)]
    lines = [[P(*hull[i]), P(*hull[i + 1])] for i in range(len(hull) - 1)]
    lines.append([P(-1.0, .18), P(1.05, .22)])                       # deck
    lines.append([P(-.82, -.12), P(.82, -.10)])                      # waterline
    if kind == 'houseboat':
        for x0, x1, z in [(-.55, .45, .62), (-.55, -.55, 0), (.45, .45, 0)]:
            lines.append([P(x0, .18 if z == 0 else z), P(x1, .62 if z else .18)] if z else
                         [P(x0, .18), P(x0, .62)])
        lines.append([P(-.65, .62), P(.55, .62)])                    # roof
        lines.append([P(-.2, .18), P(-.2, .62)]); lines.append([P(.15, .18), P(.15, .62)])
    elif kind == 'cruise':
        lines.append([P(-.75, .48), P(.7, .48)]); lines.append([P(-.6, .72), P(.45, .72)])
        lines.append([P(-.75, .22), P(-.75, .48)]); lines.append([P(.7, .22), P(.7, .48)])
        lines.append([P(-.6, .48), P(-.6, .72)]); lines.append([P(.45, .48), P(.45, .72)])
        lines.append([P(.05, .72), P(.12, 1.05)]); lines.append([P(.28, .72), P(.35, 1.05)])
        lines.append([P(.12, 1.05), P(.35, 1.05)])                   # funnel
    else:  # cutter
        lines.append([P(-.1, .2), P(-.1, 1.0)]); lines.append([P(-.1, 1.0), P(.75, .24)])
        lines.append([P(-.1, .85), P(-.7, .2)]); lines.append([P(-.45, .2), P(-.45, .45)])
        lines.append([P(-.45, .45), P(.05, .45)])
    return dict(name='wire_' + kind, lines=lines, col=[150, 220, 235], w=0.009,
                label_at=P(0, -0.55))

def slot_device():
    """Option A placeholder (53729): glass reel machine, right third, never on top."""
    boxes = [dict(name='device', loc=[3.05, 0.25, 0.55], size=[1.85, 0.55, 1.05],
                  col=[98, 105, 115], bevel=0.09, glow=0.05)]
    cyls = [dict(name=f'dial{i}', loc=[3.05 + (i - 1) * 0.58, -0.08, 0.55], r=0.26,
                 len=0.42, col=[52, 57, 65], glow=0.04) for i in range(3)]
    extra = [dict(name='lever', **{'from': [4.08, 0, 0.25], 'to': [4.08, 0, 0.95]},
                  col=[205, 165, 90], w=0.025, head=0.0)]
    sph = [dict(name='knob', loc=[4.08, 0, 1.02], r=0.09, col=[225, 70, 60], glow=0.4)]
    return boxes, cyls, extra, sph

GROUPS = {  # B060 regroup: story-intended recolour into purpose bundles
    'Patrol': (112, [90, 160, 255], ['cutter', 'trireme', 'longship']),
    'Sport': (198, [255, 110, 170], ['speedboat', 'runabout', 'kayak', 'yacht']),
    'Transport': (-48, [110, 235, 170], ['carrack', 'galleon', 'coracle', 'canoe']),
    'Staying aboard': (42, [255, 205, 70], ['houseboat', 'yacht2']),
}
def bundles(pulse=(), cruise=False, dim=0.8):
    A = []; groups = {k: [a, c, list(m)] for k, (a, c, m) in GROUPS.items()}
    if cruise:  # cruise ship swaps in for the runabout (P12), second yellow arrow
        groups['Sport'][2].remove('runabout'); groups['Staying aboard'][2] = ['houseboat', 'cruise ship']
    for gname, (ang, col, members) in groups.items():
        for i, m in enumerate(members):
            a = ang + (i - (len(members) - 1) / 2) * 8
            A.append(dict(name=m, dir=vec(a, (i % 2 - .5) * .35), len=1.78 + 0.15 * (i % 3),
                          col=col, w=PAL['concept_radius'], head=0.19,
                          alpha=1.35 if gname in pulse else dim))
    A.append(dict(name='boatness', dir=vec(-95, 0, toward=0.55), len=1.35, col=list(WARM),
                  w=0.042, head=0.2, alpha=0.95))
    return A

PANELS = {}
PANELS[1] = spec(fan(dim=0.95))                                   # U5 end state (C1)
PANELS[2] = spec(fan(lit=('houseboat', 'cutter'), dim=0.5))       # tags lit (C4), relabel (C6)
PANELS[3] = spec(fan(lit=('houseboat',), dim=0.45, axes=('speed', 'size', 'age')),
                 wire=[wire_boat(-1.50, -0.4, -0.68, 0.70, 'houseboat')])
PANELS[4] = spec(fan(lit=('cutter',), dim=0.45, axes=('speed', 'size', 'age')),
                 wire=[wire_boat(1.50, -0.4, -0.68, 0.70, 'cutter')])
PANELS[5] = spec(fan(lit=('houseboat', 'cutter'), dim=0.5, axes=('speed', 'size', 'age')))
PANELS[6] = spec(fan(dim=0.55, axes=('speed', 'size', 'age')),
                 boxes=[dict(name=f'q{i}', loc=[x, 0, 1.18], size=[0.38, 0.16, 0.38],
                             col=[30, 38, 46], bevel=0.07, glow=0.05)
                        for i, x in enumerate((-1.05, -0.35, 0.35, 1.05))])
PANELS[7] = spec(fan(dim=0.4, axes=('speed', 'size', 'age'), pulse_axes=True))
for n, axes in ((8, ('speed', 'size', 'age')),
                (9, ('price', 'carrying', 'time on board'))):
    b, c, e, sp = slot_device()
    PANELS[n] = spec(fan(lit=('houseboat', 'cutter'), dim=0.55, axes=axes, scale=0.64),
                     cam_loc=(0.1, -8.4, 1.5), look=(0.45, 0, 0.15),
                     boxes=b, cylinders=c, extra=e, spheres=sp)
PANELS[10] = spec(bundles(), cam_loc=(2.2, -9.6, 1.7), look=(0,0,-0.1))
PANELS[11] = spec(bundles(pulse=('Transport',)), cam_loc=(2.2, -9.6, 1.7), look=(0,0,-0.1))
PANELS[12] = spec(bundles(pulse=('Sport', 'Patrol'), cruise=True), cam_loc=(2.2, -9.6, 1.7), look=(0,0,-0.1))
PANELS[13] = spec(bundles(pulse=('Staying aboard',), cruise=True), cam_loc=(2.2, -9.6, 1.7), look=(0,0,-0.1),
                  wire=[wire_boat(1.15, -0.5, 1.05, 0.48, 'cruise'),
                        wire_boat(2.25, -0.5, 1.05, 0.43, 'houseboat')])
# P14 B062: bundle + boatness average + dashed step to houseboat tip (two yellows)
A = bundles(cruise=True, dim=0.55)
A = [a for a in A if a['name'] != 'boatness']
bt = Vector = None
bdir = vec(16, 0, toward=0.25); blen = 2.35
import math as _m
bn = _m.sqrt(sum(v * v for v in bdir)); btip = [v / bn * blen for v in bdir]
hdir = vec(42, -0.17); hn = _m.sqrt(sum(v * v for v in hdir)); htip = [v / hn * 2.5 for v in hdir]
A.append(dict(name='boatness', dir=bdir, len=blen, col=list(WARM), w=0.045, head=0.22, alpha=1.2))
PANELS[14] = spec(A, cam_loc=(1.8, -8.6, 1.4), look=(0.2, 0, 0.1))
# P15-P18 far side shot (C10, U5 B053/B054 motif): origin left, shafts run long
ORG = [-2.7, 0, -0.55]
def far_arrows(house_len=0.0, step_at=None, dim=0.6):
    A = []
    for i, (name, ang, ln, y) in enumerate(BOATS):
        a = 6 + (ang / 180.0) * 26          # compressed spread: one bundle from the side
        A.append(dict(name=name, dir=vec(a, y * 0.3), len=4.55, col=list(COL[name]),
                      w=0.024, head=0.17, alpha=dim, **{'from': ORG}))
    A.append(dict(name='boatness', dir=vec(10, 0, toward=0.18), len=4.75, col=list(WARM),
                  w=0.042, head=0.22, alpha=1.05, **{'from': ORG}))
    if house_len:
        A.append(dict(name='house', dir=vec(34, -0.1), len=house_len, col=[255, 205, 70],
                      w=0.045, head=0.24, alpha=1.25, **{'from': ORG}))
    # two yellow Staying-aboard arrows, heads separated (03:07, P18)
    A.append(dict(name='houseboat_y', dir=vec(24, 0.12), len=4.35, col=[255, 205, 70],
                  w=0.034, head=0.2, alpha=1.15, **{'from': ORG}))
    A.append(dict(name='cruise_y', dir=vec(17, -0.12), len=4.15, col=[255, 190, 60],
                  w=0.034, head=0.2, alpha=1.15, **{'from': ORG}))
    return A
far_cam = dict(cam_loc=(0.4, -8.6, 1.1), look=(0.1, 0, 0.15))
far_grid = dict(grid=dict(radius=3.4, step=0.5, col=list(GRID), w=PAL['grid']['radius'],
                          centre=ORG), marker_at=ORG)
# dashed step copy sliding back (P15) / grown copy (P16): step direction up-right
step_dir = vec(38, 0); sn = math.sqrt(sum(v * v for v in step_dir))
step_dir = [v / sn for v in step_dir]
btip_far = [ORG[i] + vec(10, 0, toward=0.18)[i] / math.sqrt(sum(v * v for v in vec(10, 0, toward=0.18))) * 4.75 for i in range(3)]
PANELS[15] = spec(far_arrows(), **far_cam, **far_grid,
                  extra=[dict(name=f'copy{k}', **{'from': [btip_far[i] - step_dir[i] * k * 1.15 for i in range(3)],
                              'to': [btip_far[i] - step_dir[i] * k * 1.15 + step_dir[i] * 0.85 for i in range(3)]},
                              col=[245, 245, 245], w=0.010, dashed=True, head=0.12) for k in (0, 1, 2)])
PANELS[16] = spec(far_arrows(house_len=1.9), **far_cam, **far_grid,
                  extra=[dict(name='step', **{'from': btip_far,
                              'to': [btip_far[i] + step_dir[i] * 0.85 for i in range(3)]},
                              col=[245, 245, 245], w=0.010, dashed=True, head=0.12)])
PANELS[17] = spec(far_arrows(house_len=3.1), **far_cam, **far_grid)
PANELS[18] = spec(far_arrows(house_len=3.1, dim=0.45), **far_cam, **far_grid)
# P19/P20 cluster around the house average, far origin lower-left, push-in
for n, spread, camd in ((19, 0.14, -9.6), (20, 0.26, -8.8)):
    import random; rng = random.Random(13); A = []
    org = [-2.3, 0, -1.5]
    for i in range(13):
        A.append(dict(name=f'c{i}', dir=[0.55 + rng.gauss(0, spread), rng.gauss(0, .2),
                                         1.0 + rng.gauss(0, spread * .7)],
                      len=rng.uniform(3.7, 4.3), col=[246, 207, 117], w=0.026, head=0.18,
                      alpha=0.95, **{'from': org}))
    A.append(dict(name='house', dir=[0.55, 0, 1.0], len=4.5, col=list(WARM), w=0.055,
                  head=0.28, alpha=1.25, **{'from': org}))
    PANELS[n] = spec(A, cam_loc=(0.55, camd, 0.9), look=(0.35, 0, 0.25),
                     grid=dict(radius=3.4, step=0.5, col=list(GRID),
                               w=PAL['grid']['radius'], centre=org), marker_at=org)

def tag(d, cx, cy, text, lit=True, size=21):
    f = ImageFont.truetype(FSB if lit else F, size)
    bb = d.textbbox((0, 0), text, font=f); w, h = bb[2] - bb[0] + 26, bb[3] - bb[1] + 16
    cx = min(max(cx, w / 2 + 4), 1276 - w / 2); cy = min(max(cy, h / 2 + 4), 716 - h / 2)
    fill = CREAM if lit else (168, 158, 138)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 8,
                        fill=fill, outline=(120, 105, 80), width=2)
    d.text((cx, cy - 1), text, font=f, fill=INK, anchor='mm')
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

def label(d, xy, text, size=30, col=(232, 238, 240)):
    f = ImageFont.truetype(FSB, size)
    d.text((xy[0] + 2, xy[1] + 2), text, font=f, fill=(0, 0, 0), anchor='mm')
    d.text(xy, text, font=f, fill=col, anchor='mm')

def boat_tags(d, tips, lit=(), dim_tags=True):
    ox, oy = tips['_origin']
    for name, *_ in BOATS:
        x, y = tips[name]; dx, dy = x - ox, y - oy; L = max(1.0, math.hypot(dx, dy))
        tag(d, x + dx / L * 46, y + dy / L * 30, name, lit=name in lit,
            size=24 if name in lit else 20)

def axis_labels(d, tips, names, relabel=False):
    for n in names:
        x, y = tips['ax_' + n]
        if n == 'history' and relabel:  # C6: visible relabel on the spoken word
            tag(d, x - 58, y + 6, 'history', lit=False, size=21)
            label(d, (x + 2, y + 6), '>', size=30, col=(255, 220, 130))
            tag(d, x + 52, y + 6, 'age', lit=True, size=24)
        else:
            tag(d, x + (30 if n in ('size', 'carrying') else -58),
                y + (38 if n in ('size', 'carrying') else 30 if n in ('speed', 'price') else 0), n, lit=True, size=22)

def composite(n, img, tips):
    d = ImageDraw.Draw(img)
    if n == 1:
        boat_tags(d, tips)
        tag(d, tips['boatness'][0] + 62, tips['boatness'][1] - 26, 'boatness', size=24)
    elif n in (2, 5, 6, 7):
        boat_tags(d, tips, lit=('houseboat', 'cutter') if n in (2, 5) else ())
        axis_labels(d, tips, ['speed', 'size', 'history' if n == 2 else 'age'],
                    relabel=(n == 2))
        tag(d, tips['boatness'][0] + 62, tips['boatness'][1] - 26, 'boatness', size=23)
        if n == 6:
            for i in range(4):
                label(d, tuple(tips[f'q{i}']), '?', size=38)
    elif n in (3, 4):
        boat_tags(d, tips, lit=('houseboat',) if n == 3 else ('cutter',))
        axis_labels(d, tips, ['speed', 'size', 'age'])
        tag(d, tips['boatness'][0] + 62, tips['boatness'][1] - 26, 'boatness', size=23)
        w = 'wire_houseboat' if n == 3 else 'wire_cutter'
        tag(d, tips[w][0], tips[w][1] + 34, 'home' if n == 3 else 'patrol', size=26)
    elif n in (8, 9):
        boat_tags(d, tips, lit=('houseboat', 'cutter'))
        axis_labels(d, tips, ['speed', 'size', 'age'] if n == 8 else
                    ['price', 'carrying', 'time on board'])
        tag(d, tips['boatness'][0] + 58, tips['boatness'][1] - 24, 'boatness', size=22)
        # premium slot_v2 machine (classic grey reel, facing camera) composited right third
        src = 'slot_v2/frame_2_spin.png' if n == 8 else 'slot_v2/frame_3_landed.png'
        _im = Image.open(os.path.join(H, src)).convert('RGB'); _k = _im.size[0] / 1920
        mac = _im.crop((int(1040*_k), int(30*_k), int(1920*_k), int(1040*_k)))
        mac = mac.resize((364, 418), Image.LANCZOS)
        d.rectangle([795, 70, 1280, 640], fill=(16, 22, 30))  # erase placeholder device/lever + clipped tags
        img.paste(mac, (898, 112)); d = ImageDraw.Draw(img)
        tag(d, 712, 548, 'size' if n == 8 else 'carrying', size=22)
    elif n in (10, 11, 12, 13):
        for gname, (ang, col, members) in GROUPS.items():
            pts = [tips[m] for m in members if m in tips] or [tips['houseboat']]
            gx = sum(p[0] for p in pts) / len(pts); gy = sum(p[1] for p in pts) / len(pts)
            ox, oy = tips['_origin']; dx, dy = gx - ox, gy - oy; L = max(1, math.hypot(dx, dy))
            _off = {'Patrol': (-95, -6), 'Staying aboard': (-70, 145 if n == 13 else 0)}.get(gname, (0, 0))
            label(d, (min(max(gx + dx / L * 92 + _off[0], 90), 1190), min(max(gy + dy / L * 54 + _off[1], 34), 686)), gname, size=29, col=tuple(col))
        if n in (10, 11):
            tag(d, tips['houseboat'][0] + 40, tips['houseboat'][1] - 34, 'houseboat', size=23)
            tag(d, tips['cutter'][0] + 62, tips['cutter'][1] - 12, 'cutter', size=23)
        tag(d, tips['boatness'][0] + 60, tips['boatness'][1] + 30, 'boatness', size=23)
        if n == 13:
            tag(d, tips['wire_cruise'][0], tips['wire_cruise'][1] + 30, 'cruise ship', size=21)
            tag(d, tips['wire_houseboat'][0], tips['wire_houseboat'][1] + 30, 'houseboat', size=21)
    elif n == 14:
        tag(d, tips['houseboat'][0] + 46, tips['houseboat'][1] - 30, 'houseboat', size=24)
        tag(d, tips['boatness'][0] + 30, tips['boatness'][1] + 52, 'boatness', size=24)
        _a, _b = tips['boatness'], tips['houseboat']
        for _i in range(14):
            _t0, _t1 = _i / 14, (_i + 0.55) / 14
            d.line([_a[0] + (_b[0] - _a[0]) * _t0, _a[1] + (_b[1] - _a[1]) * _t0,
                    _a[0] + (_b[0] - _a[0]) * _t1, _a[1] + (_b[1] - _a[1]) * _t1],
                   fill=(245, 245, 245), width=4)
        label(d, ((_a[0] + _b[0]) / 2 + 86, (_a[1] + _b[1]) / 2),
              'little step', size=24, col=(245, 245, 245))
    elif n in (15, 16, 17, 18):
        tag(d, tips['boatness'][0] + 20, tips['boatness'][1] + 56, 'boatness', size=23)
        tag(d, tips['houseboat_y'][0] + 74, tips['houseboat_y'][1] - 8, 'houseboat', size=23)
        if n in (17, 18):
            tag(d, tips['house'][0] + 6, tips['house'][1] - 48, 'house', size=25)
        if n == 15:
            label(d, (tips['copy1'][0] - 60, tips['copy1'][1] - 72), 'copy slides back',
                  size=24, col=(245, 245, 245))
    elif n in (19, 20):
        tag(d, tips['house'][0] + 52, tips['house'][1] - 18, 'house', size=25)
        label(d, (tips['_origin'][0] + 400, min(tips['_origin'][1] - 30, 668)),
              '13 house arrows · average in the middle', size=23, col=(246, 220, 160))
    return img

if __name__ == '__main__':
    only = [int(x[1:]) if x.startswith('c') else int(x) for x in sys.argv[1:]] or sorted(PANELS)
    comp_only = {int(x[1:]) for x in sys.argv[1:] if x.startswith('c')}
    for n in only:
        if n in comp_only:
            png = os.path.join(OUT, f'raw_p{n:02d}.png'); tp = os.path.join(OUT, f'tips_p{n:02d}.json')
            img = Image.open(png).convert('RGB').resize((1280, 720), Image.LANCZOS)
            tips = {k: [v[0] * 1280/768, v[1] * 720/432] for k, v in json.load(open(tp)).items()}
            composite(n, img, tips).save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=92)
            print('RECOMPOSITE', n, flush=True); continue
        sp = os.path.join(OUT, f'spec_p{n:02d}.json'); png = os.path.join(OUT, f'raw_p{n:02d}.png')
        tp = os.path.join(OUT, f'tips_p{n:02d}.json')
        json.dump(PANELS[n], open(sp, 'w'), indent=1)
        cmd = ['bash', SLOT, BLENDER, '-b', '--disable-autoexec', '--factory-startup',
               '-P', os.path.join(H, 'blender_u06_v5.py'), '--', sp, png, tp]
        print('RENDER', n, flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(r.stdout[-300:], r.stderr[-300:])
        assert r.returncode == 0 and os.path.exists(png), f'panel {n} failed rc={r.returncode}'
        img = Image.open(png).convert('RGB').resize((1280, 720), Image.LANCZOS); tips = {k: [v[0] * 1280/768, v[1] * 720/432] for k, v in json.load(open(tp)).items()}
        img = composite(n, img, tips)
        img.save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=92)
        print('DONE', n, img.size, flush=True)
