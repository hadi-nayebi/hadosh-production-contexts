"""[05-keyframes copy of 04-style/bible/scripts/bgeo.py, round 3: building() takes open_set, a set of
(face, floor, bay) openings built as open French casements (frame and sill, leaves swung in, no glass, sill 0.45 m)
so a room and its people show through; every other line is the bible's.]
Quadrillion visual development: the city kit (buildings, windows, roofs, street, lamps, trees).

Shape language (style bible section 2): soft, hand-made solids. Every building corner is rounded (r 0.22-0.35 m),
every band (cornice, string course, sill) has a soft profile, roofs overhang, and verticals carry a fixed hand-made
lean (at most 0.25 deg, from a hash of the building id: never an unseeded random number). Windows are real openings
with reveals, frames, glazing bars, sills and glass, lit by rooms behind them (about 45 % lit, grouped).
"""
import math
import numpy as np
import bpy
import blib
from blib import BP, L, hsh, mesh_from
from sflib import NB, new_material


# ------------------------------------------------------------------ primitive accumulators
class Acc:
    """accumulates vertices/faces (and optional per-face attributes) for one merged mesh"""

    def __init__(self):
        self.V, self.F, self.fa = [], [], {}

    def face(self, idx, **attrs):
        self.F.append(idx)
        for k, v in attrs.items():
            self.fa.setdefault(k, [])
            self.fa[k].append(v)

    def box(self, c, s, R=None, **attrs):
        """axis box centre c, size s (optionally rotated by 3x3 R)"""
        c = np.asarray(c, float); s = np.asarray(s, float)/2
        o = len(self.V)
        for dz in (-1, 1):
            for dy in (-1, 1):
                for dx in (-1, 1):
                    p = np.array([dx*s[0], dy*s[1], dz*s[2]])
                    if R is not None:
                        p = R @ p
                    self.V.append(c+p)
        for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            self.face([o+i for i in f], **attrs)

    def quad(self, a, b_, c, d, **attrs):
        o = len(self.V)
        self.V += [np.asarray(p, float) for p in (a, b_, c, d)]
        self.face([o, o+1, o+2, o+3], **attrs)

    def tri(self, a, b_, c, **attrs):
        o = len(self.V)
        self.V += [np.asarray(p, float) for p in (a, b_, c)]
        self.face([o, o+1, o+2], **attrs)

    def build(self, name, mat=None, smooth=False, coll=None, mats=None):
        if not self.F:
            return None
        ob = mesh_from(name, self.V, self.F, mat=mat, smooth=smooth, coll=coll)
        me = ob.data
        for k, vals in self.fa.items():
            if k == 'mi':
                me.polygons.foreach_set('material_index', np.asarray(vals, np.int32))
                continue
            a = me.attributes.new(k, 'FLOAT', 'FACE')
            a.data.foreach_set('value', np.asarray(vals, np.float32))
        if mats:
            me.materials.clear()
            for m in mats:
                me.materials.append(m)
        return ob


def rrect(x0, y0, x1, y1, r, n=5):
    """rounded-rectangle outline (counter-clockwise), corner radius r, n segments per corner"""
    pts = []
    for (cx, cy, a0) in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)):
        for i in range(n+1):
            a = math.radians(a0+90*i/n)
            pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
    return pts


def prism(acc, outline, z0, z1, top=True, bottom=False, lean=(0.0, 0.0), **attrs):
    """vertical prism on an outline; lean: top offset (dx, dy) for the hand-made verticals"""
    n = len(outline)
    o = len(acc.V)
    for (x, y) in outline:
        acc.V.append(np.array([x, y, z0]))
    for (x, y) in outline:
        acc.V.append(np.array([x+lean[0], y+lean[1], z1]))
    for i in range(n):
        j = (i+1) % n
        acc.face([o+i, o+j, o+n+j, o+n+i], **attrs)
    if top:
        acc.face([o+n+i for i in range(n)], **attrs)
    if bottom:
        acc.face([o+i for i in reversed(range(n))], **attrs)


# ------------------------------------------------------------------ facade with openings
def facade(acc, origin, u, n, width, height, openings, depth=0.28, lean=(0.0, 0.0), **attrs):
    """a wall plane from origin along u (width) and up (height), outward normal n, with rectangular openings
    [(u0, u1, v0, v1)], each with a reveal 'depth' deep. lean: (du, dn) offset of the top edge."""
    origin = np.asarray(origin, float); u = np.asarray(u, float); n = np.asarray(n, float)
    up = np.array([0, 0, 1.0])
    us = sorted(set([0.0, width] + [o[0] for o in openings] + [o[1] for o in openings]))
    vs = sorted(set([0.0, height] + [o[2] for o in openings] + [o[3] for o in openings] + [float(k) for k in np.arange(1.0, height, 1.0)]))
    us = sorted(set(us + [float(k) for k in np.arange(1.5, width, 1.5)]))

    def P(uu, vv, d=0.0):
        t = vv/height
        return origin + u*(uu + lean[0]*t) + up*vv + n*(lean[1]*t - d)
    idx = {}

    def vi(i, j):
        if (i, j) not in idx:
            idx[(i, j)] = len(acc.V)
            acc.V.append(P(us[i], vs[j]))
        return idx[(i, j)]
    for i in range(len(us)-1):
        for j in range(len(vs)-1):
            cu, cv = (us[i]+us[i+1])/2, (vs[j]+vs[j+1])/2
            if any(o[0] < cu < o[1] and o[2] < cv < o[3] for o in openings):
                continue
            acc.face([vi(i, j), vi(i+1, j), vi(i+1, j+1), vi(i, j+1)], **attrs)
    for (u0, u1, v0, v1) in openings:
        a, b_, c, d = P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)
        a2, b2, c2, d2 = P(u0, v0, depth), P(u1, v0, depth), P(u1, v1, depth), P(u0, v1, depth)
        acc.quad(a, a2, b2, b_, **attrs)       # bottom (sill side)
        acc.quad(b_, b2, c2, c, **attrs)
        acc.quad(c, c2, d2, d, **attrs)
        acc.quad(d, d2, a2, a, **attrs)
    return P


# ------------------------------------------------------------------ window and room materials
def mat_glass(name, mode, look=blib.LOOK_DUSK):
    """window glass: lit rooms (attribute 'lit' 0..1) show a warm interior with a lamp pool low and curtains at the
    sides (attribute 'curt'); dark windows reflect the dusk sky (lighter at the top, a soft diagonal sheen)."""
    m, b = new_material(name)
    tc = b.node('ShaderNodeTexCoord')
    lit = b.attr('lit', 'GEOMETRY').outputs['Fac']
    curt = b.attr('curt', 'GEOMETRY').outputs['Fac']
    gu = b.attr('gu', 'GEOMETRY').outputs['Fac']       # 0..1 across the window
    gv = b.attr('gv', 'GEOMETRY').outputs['Fac']       # 0..1 up the window
    seed = b.attr('wseed', 'GEOMETRY').outputs['Fac']
    # dark: sky reflection
    sky = b.mix(b.smooth(0.0, 1.0, gv), b.rgb(BP['glass_dark']), b.rgb(BP['glass_sky']))
    sheen = b.smooth(0.42, 0.5, b.math('FRACT', b.add(b.mul(gu, 0.6), b.mul(gv, 0.9))))
    sky = b.mix(b.mul(b.sub(1.0, sheen), 0.18), sky, b.rgb('#B9AFCB'))
    # lit: a warm room: brighter low and centre (the lamp), deeper toward the top corners
    cx = b.math('ABSOLUTE', b.sub(gu, b.add(0.35, b.mul(seed, 0.3))))
    pool = b.clamp01(b.sub(1.0, b.add(b.mul(cx, 1.5), b.mul(gv, 0.9))))
    room = b.mix(pool, b.rgb(BP['room_deep']), b.rgb(BP['room_warm']))
    room = b.cscale(room, b.add(0.62, b.mul(seed, 0.30)))
    # curtains: a soft fabric panel on one or both sides (folds as soft bands)
    side = b.math('MINIMUM', gu, b.sub(1.0, gu))
    cw = b.mul(curt, 0.28)
    cmask = b.sub(1.0, b.smooth(b.sub(cw, 0.03), b.add(cw, 0.02), side))
    cmask = b.mul(cmask, b.math('GREATER_THAN', curt, 0.01))
    fold = b.add(0.82, b.mul(0.18, b.math('SINE', b.mul(gu, 70.0))))
    ccol = b.cscale(b.rgb(BP['curtain']), b.mul(fold, b.add(0.55, b.mul(pool, 0.4))))
    room = b.mix(cmask, room, ccol)
    col = b.mix(lit, sky, room)
    col = blib.haze(b, col, look)
    b.out_emission(col)
    return m


def window_set(acc_frame, acc_sill, acc_glass, P, n, opening, kind, depth, wid, lit, curt, mi_frame=0):
    """frames, glazing bars, sill (and lintel) for one opening (P maps facade (u, v, depth) -> world)"""
    u0, u1, v0, v1 = opening
    n = np.asarray(n, float)
    fd = depth*0.55                         # frame plane depth
    t = 0.07                                # frame width
    w, h = u1-u0, v1-v0
    # glass (one quad at the frame plane, with per-face attributes)
    o = len(acc_glass.V)
    for (uu, vv) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
        acc_glass.V.append(P(uu, vv, fd+0.01))
    acc_glass.face([o, o+1, o+2, o+3], lit=lit, curt=curt, wseed=hsh(wid, 7.0))

    def bar(ua, ub, va, vb, d0=fd-0.035, d1=fd+0.035):
        c = (P((ua+ub)/2, (va+vb)/2, (d0+d1)/2))
        # build an axis-aligned box in facade frame: corners
        pts = [P(ua, va, d0), P(ub, va, d0), P(ub, vb, d0), P(ua, vb, d0), P(ua, va, d1), P(ub, va, d1), P(ub, vb, d1), P(ua, vb, d1)]
        o = len(acc_frame.V)
        acc_frame.V += pts
        for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            acc_frame.face([o+i for i in f], mi=mi_frame)
    # outer frame
    bar(u0, u1, v0, v0+t); bar(u0, u1, v1-t, v1); bar(u0, u0+t, v0, v1); bar(u1-t, u1, v0, v1)
    if kind == 'sash':          # old town: two sashes, meeting rail, one vertical bar each sash
        vm = v0+h*0.5
        bar(u0, u1, vm-0.035, vm+0.035)
        bar(u0+w/2-0.02, u0+w/2+0.02, v0, v1)
        bar(u0, u1, v0+h*0.25-0.015, v0+h*0.25+0.015); bar(u0, u1, v0+h*0.75-0.015, v0+h*0.75+0.015)
    elif kind == 'casement':    # mid city / her block: two leaves with a transom
        vt = v1-h*0.24
        bar(u0, u1, vt-0.03, vt+0.03)
        bar(u0+w/2-0.035, u0+w/2+0.035, v0, vt)
    elif kind == 'modern':      # new town: slim frame, one mullion
        bar(u0+w/2-0.02, u0+w/2+0.02, v0, v1)
    # sill: protrudes 0.09 m, 0.07 m tall, 0.08 m wider each side
    sp = [P(u0-0.08, v0-0.07, -0.09), P(u1+0.08, v0-0.07, -0.09), P(u1+0.08, v0, -0.09), P(u0-0.08, v0, -0.09),
          P(u0-0.08, v0-0.07, 0.05), P(u1+0.08, v0-0.07, 0.05), P(u1+0.08, v0, 0.05), P(u0-0.08, v0, 0.05)]
    o = len(acc_sill.V)
    acc_sill.V += sp
    for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        acc_sill.face([o+i for i in f])


def open_set_frame(acc_frame, acc_sill, P, opening, depth):
    """an open French casement: the outer frame and sill only, the two leaves swung in flat against the reveals"""
    u0, u1, v0, v1 = opening
    fd = depth*0.55; t = 0.08

    def bar(ua, ub, va, vb, d0, d1):
        pts = [P(ua, va, d0), P(ub, va, d0), P(ub, vb, d0), P(ua, vb, d0), P(ua, va, d1), P(ub, va, d1), P(ub, vb, d1), P(ua, vb, d1)]
        o = len(acc_frame.V)
        acc_frame.V += pts
        for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            acc_frame.face([o+i for i in f], mi=0)
    bar(u0, u1, v1-t, v1, fd-0.04, fd+0.04); bar(u0, u0+t, v0, v1, fd-0.04, fd+0.04); bar(u1-t, u1, v0, v1, fd-0.04, fd+0.04)
    # the leaves, folded in against the reveals (seen edge-on from outside: a slim frame line inside each jamb)
    for (ua, ub) in ((u0+0.02, u0+0.09), (u1-0.09, u1-0.02)):
        bar(ua, ub, v0+0.04, v1-0.06, depth+0.05, depth+0.75)
    sp = [P(u0-0.08, v0-0.07, -0.12), P(u1+0.08, v0-0.07, -0.12), P(u1+0.08, v0, -0.12), P(u0-0.08, v0, -0.12),
          P(u0-0.08, v0-0.07, depth), P(u1+0.08, v0-0.07, depth), P(u1+0.08, v0, depth), P(u0-0.08, v0, depth)]
    o = len(acc_sill.V)
    acc_sill.V += sp
    for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        acc_sill.face([o+i for i in f])


def set_corner_uv(ob):
    """gu/gv per face corner for the glass quads (0..1 across and up)"""
    me = ob.data
    gu = me.attributes.new('gu', 'FLOAT', 'CORNER')
    gv = me.attributes.new('gv', 'FLOAT', 'CORNER')
    U, V = [], []
    for p in me.polygons:
        for k in range(p.loop_total):
            U.append((0, 1, 1, 0)[k % 4]); V.append((0, 0, 1, 1)[k % 4])
    gu.data.foreach_set('value', np.asarray(U, np.float32))
    gv.data.foreach_set('value', np.asarray(V, np.float32))


# ------------------------------------------------------------------ building
STYLE = dict(
    brick=dict(wall=('brick', dict(c1=BP['brick'], c2=BP['brick_b'])), win='sash', frame=BP['sash'], roof='mansard',
               roof_mat=('tile', dict(c1=BP['slate'], c2=BP['slate_b'], m='#45434E', bw=0.30, rh=0.20)), band=BP['stone'],
               fh=3.3, win_w=1.15, win_h=1.9, pitch=2.6, sill=0.85),
    plaster=dict(wall=('plaster', dict(c=BP['plaster_ochre'])), win='casement', frame=BP['sash'], roof='pitched',
                 roof_mat=('tile', dict()), band='#E2D2B4', fh=3.2, win_w=1.2, win_h=1.75, pitch=2.8, sill=0.9),
    stone=dict(wall=('stone', dict()), win='modern', frame=BP['frame_dark'], roof='flat',
               roof_mat=('plain', dict(c='#8E8790')), band='#D9CFBE', fh=3.1, win_w=1.6, win_h=1.9, pitch=3.2, sill=0.8),
)


def building(bid, x0, y0, w, d, floors, style, mode, mats, faces=('s', 'e', 'n', 'w'), wall_col=None, coll=None,
             lit_frac=0.45, shop_faces=(), r=0.28, roof=None, look=blib.LOOK_DUSK, fh=None, seed_off=0.0, shutters=None,
             base_z=0.0, top_casement=False, skylights=False, office2017=False, hall=False, open_set=(), open_w=3.0, open_rec=None):
    """one building: rounded corners, real window openings on the listed faces, bands, roof.
    mats: a dict cache of shared materials (keyed by name)."""
    S = dict(STYLE[style])
    if top_casement:
        S.update(win='casement', pitch=4.5, win_w=1.5, win_h=1.8, sill=0.95)
    if hall:
        S.update(win='modern', pitch=7.5, win_w=3.4, win_h=13.0, sill=3.0, roof='pitched')
    if office2017:
        S.update(pitch=2.9, win_w=1.2, win_h=2.0)
    fh = fh or S['fh']
    H = floors*fh
    x1, y1 = x0+w, y0+d
    lean = ((hsh(bid, 1.0)-0.5)*0.03, (hsh(bid, 2.0)-0.5)*0.03)       # <= 0.25 deg hand-made lean, fixed per building
    kind, p = S['wall']
    p = dict(p)
    if wall_col:
        if kind == 'plaster':
            p['c'] = wall_col
        else:
            p['c1'] = wall_col
    p['seed'] = hsh(bid, 3.0)*10
    key = f'wall_{style}_{wall_col}'
    if key not in mats:
        mats[key] = blib.painted(key, kind, p, mode, look)
    m_wall = mats[key]
    if 'frame_'+S['frame'] not in mats:
        mats['frame_'+S['frame']] = blib.painted('frame_'+S['frame'], 'plain', dict(c=S['frame'], bscale=6.0, dab=0.05), mode, look)
    if 'band_'+S['band'] not in mats:
        mats['band_'+S['band']] = blib.painted('band_'+S['band'], 'plain', dict(c=S['band'], bscale=3.0, dab=0.07), mode, look)
    if 'glass' not in mats:
        mats['glass'] = mat_glass('glass', mode, look)
    rk, rp = S['roof_mat']
    rkey = f'roof_{style}'
    if rkey not in mats:
        mats[rkey] = blib.painted(rkey, rk, rp, mode, look)

    wall, frames, sills, glass, bands, roofacc = Acc(), Acc(), Acc(), Acc(), Acc(), Acc()
    shut, timber = Acc(), Acc()
    # corner columns (quarter cylinders) + facade panels between them
    outline = rrect(x0, y0, x1, y1, r, n=5)
    fdefs = dict(s=((x0+r, y0, 0), (1, 0, 0), (0, -1, 0), w-2*r), e=((x1, y0+r, 0), (0, 1, 0), (1, 0, 0), d-2*r),
                 n=((x1-r, y1, 0), (-1, 0, 0), (0, 1, 0), w-2*r), w=((x0, y1-r, 0), (0, -1, 0), (-1, 0, 0), d-2*r))
    # corners: the rounded columns
    for (cx, cy, a0) in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)):
        pts = [(cx+r*math.cos(math.radians(a0+90*i/5)), cy+r*math.sin(math.radians(a0+90*i/5))) for i in range(6)]
        o = len(wall.V)
        for (x, y) in pts:
            wall.V.append(np.array([x, y, 0.0]))
        for (x, y) in pts:
            wall.V.append(np.array([x, y, H]))
        for i in range(5):
            wall.face([o+i, o+i+1, o+6+i+1, o+6+i])
    wid = 0
    for f, (org, u, n, width) in fdefs.items():
        openings = []
        win = []
        if f in faces:
            bays = max(1, int(width // S['pitch']))
            pitch = width/bays
            for fl in range(floors):
                for bx in range(bays):
                    uc = pitch*(bx+0.5)
                    if fl == 0 and f in shop_faces:
                        if bx % 2 == 0:
                            o_ = (uc-pitch*0.42, uc+pitch*0.42, 0.35, 2.75)
                            openings.append(o_); win.append((o_, 'modern', 1.0 if hsh(bid, bx) > 0.2 else 0.0, 0.0))
                        continue
                    ww, wh = S['win_w'], S['win_h']
                    if fl == 0:
                        wh *= 0.92
                    if top_casement and fl == floors-1:
                        ww, wh = 2.8, 2.2
                    if office2017 and fl == 2 and f == 'e':
                        ww, wh = 1.5, 2.45
                    v0 = fl*fh+S['sill']
                    if office2017 and fl == 0:
                        continue
                    o_ = (uc-ww/2, uc+ww/2, v0, v0+wh)
                    if (f, fl, bx) in open_set:
                        o_ = (uc-open_w/2, uc+open_w/2, fl*fh+0.45, fl*fh+min(2.95, fh-0.3))
                        openings.append(o_)
                        win.append((o_, 'open', 0.0, 0.0))
                        if open_rec is not None:
                            open_rec[(f, fl, bx)] = o_
                        continue
                    openings.append(o_)
                    # lit pattern: grouped (whole flats lit together): a hash of (floor, pair of bays)
                    g = hsh(bid*7+seed_off, fl, bx//2, 11.0)
                    lit = 1.0 if g < lit_frac else 0.0
                    curt = (0.0, 0.6, 1.0)[int(hsh(bid, fl, bx, 5.0)*3)]
                    if office2017:
                        lit = 1.0 if (fl == 2 and f == 'e') else (1.0 if hsh(bid, fl, bx) < 0.3 else 0.0)
                        curt = 0.0 if (fl == 2 and f == 'e') else curt
                    if top_casement and fl == floors-1:
                        lit = 1.0 if bx != 1 else 0.0
                    win.append((o_, 'casement' if (office2017 and fl == 2 and f == 'e') else S['win'], lit, curt))
        P = facade(wall, org, u, n, width, H, openings, depth=0.26, lean=(0.0, 0.0))
        for (o_, k, lit, curt) in win:
            wid += 1
            if k == 'open':
                open_set_frame(frames, sills, P, o_, 0.26)
                if open_rec is not None:
                    open_rec[('P', o_)] = P
                continue
            window_set(frames, sills, glass, P, n, o_, k, 0.26, bid*1000+wid, lit, curt)
            u0, u1, v0, v1 = o_
            if shutters and v0 > 0.6:
                for (a0, a1) in ((u0-(u1-u0)/2-0.04, u0-0.04), (u1+0.04, u1+(u1-u0)/2+0.04)):
                    pts = [P(a0, v0, -0.06), P(a1, v0, -0.06), P(a1, v1, -0.06), P(a0, v1, -0.06)]
                    shut.quad(*pts)
            if office2017 and v0 > 0.6:     # cream stone surrounds
                for (ua, ub, va, vb) in ((u0-0.18, u0, v0, v1), (u1, u1+0.18, v0, v1), (u0-0.18, u1+0.18, v1, v1+0.22)):
                    sills.quad(P(ua, va, -0.03), P(ub, va, -0.03), P(ub, vb, -0.03), P(ua, vb, -0.03))
            if style == 'brick':      # stone lintel above each opening
                u0, u1, v0, v1 = o_
                pts = [P(u0-0.1, v1, -0.02), P(u1+0.1, v1, -0.02), P(u1+0.1, v1+0.2, -0.02), P(u0-0.1, v1+0.2, -0.02)]
                sills.quad(*pts)
    # bands: plinth, string courses, cornice (rounded-rect prisms slightly proud of the wall)
    prism(bands, rrect(x0-0.06, y0-0.06, x1+0.06, y1+0.06, r+0.06), 0.0, 0.55, top=True)
    if style in ('plaster', 'stone'):
        for fl in range(1, floors):
            prism(bands, rrect(x0-0.05, y0-0.05, x1+0.05, y1+0.05, r+0.05), fl*fh-0.05, fl*fh+0.10)
    prism(bands, rrect(x0-0.12, y0-0.12, x1+0.12, y1+0.12, r+0.12), H-0.45, H-0.25)
    prism(bands, rrect(x0-0.30, y0-0.30, x1+0.30, y1+0.30, r+0.30), H-0.25, H+0.12, top=True, bottom=True)
    # roof
    rtype = roof or S['roof']
    roof_obj(roofacc, wall, x0, y0, x1, y1, H+0.12, rtype, bid, frames, glass, sills)
    if skylights:
        for k in range(max(1, int((w-2*r) // 4.5))):
            cx = x0+r+4.5*(k+0.5)
            roofacc.box((cx, (y0+y1)/2, H+0.45), (1.5, 2.2, 0.5))
            o2 = len(glass.V)
            glass.V += [np.array(p_, float) for p_ in ((cx-0.6, (y0+y1)/2-0.95, H+0.72), (cx+0.6, (y0+y1)/2-0.95, H+0.72),
                                                      (cx+0.6, (y0+y1)/2+0.95, H+0.72), (cx-0.6, (y0+y1)/2+0.95, H+0.72))]
            glass.face([o2, o2+1, o2+2, o2+3], lit=1.0, curt=0.0, wseed=hsh(bid, k, 4.0))
    if office2017:      # green timber ground floor (a former shopfront) on the street faces, with a door and two lit panes
        for f in ('e', 's'):
            org, u, n, width = fdefs[f]
            org = np.asarray(org, float); u = np.asarray(u, float); n = np.asarray(n, float)
            o = org + n*0.10
            timber.quad(o, o+u*width, o+u*width+np.array([0, 0, 3.4]), o+np.array([0, 0, 3.4]))
            timber.box(org + u*width/2 + n*0.2 + np.array([0, 0, 3.5]), np.abs(u)*width + np.abs(n)*0.45 + np.array([0, 0, 0.3]))
            for k_, uc in enumerate((width*0.25, width*0.75)):
                o3 = len(glass.V)
                pc = org + u*uc + n*0.115
                glass.V += [pc-u*0.9+np.array([0, 0, 0.9]), pc+u*0.9+np.array([0, 0, 0.9]), pc+u*0.9+np.array([0, 0, 2.9]), pc-u*0.9+np.array([0, 0, 2.9])]
                glass.face([o3, o3+1, o3+2, o3+3], lit=0.0 if k_ else 1.0, curt=0.0, wseed=hsh(bid, k_, f == 'e'))
    out = []
    o = wall.build(f'b{bid}_wall', m_wall, smooth=True, coll=coll); out.append(o)
    out.append(frames.build(f'b{bid}_frames', mats['frame_'+S['frame']], coll=coll))
    out.append(sills.build(f'b{bid}_sills', mats['band_'+S['band']], coll=coll))
    g = glass.build(f'b{bid}_glass', mats['glass'], coll=coll)
    if g:
        set_corner_uv(g)
    out.append(g)
    bo = bands.build(f'b{bid}_bands', mats['band_'+S['band']], smooth=True, coll=coll); out.append(bo)
    out.append(roofacc.build(f'b{bid}_roof', mats[rkey], coll=coll))
    if shut.F:
        sk = 'shut_'+shutters
        if sk not in mats:
            mats[sk] = blib.painted(sk, 'plain', dict(c=shutters, bscale=5.0, dab=0.06, aniso=(1, 1, 9)), mode, look)
        out.append(shut.build(f'b{bid}_shutters', mats[sk], coll=coll))
    if timber.F:
        if 'timber_green' not in mats:
            mats['timber_green'] = blib.painted('timber_green', 'plain', dict(c='#3F6A58', bscale=4.0, dab=0.08, aniso=(1, 1, 6)), mode, look)
        out.append(timber.build(f'b{bid}_timber', mats['timber_green'], coll=coll))
    out = [x for x in out if x is not None]
    if base_z:
        for ob in out:
            ob.location.z += base_z
    return out, H


def roof_obj(acc, wall, x0, y0, x1, y1, z, rtype, bid, frames, glass, sills):
    w, d = x1-x0, y1-y0
    if rtype == 'pitched':
        ov = 0.35
        rise = min(w, d)*0.38
        if w >= d:
            ym = (y0+y1)/2
            a, b_, c, dd = (x0-ov, y0-ov, z), (x1+ov, y0-ov, z), (x1+ov, ym, z+rise), (x0-ov, ym, z+rise)
            acc.quad(a, b_, c, dd)
            acc.quad((x1+ov, y1+ov, z), (x0-ov, y1+ov, z), (x0-ov, ym, z+rise), (x1+ov, ym, z+rise))
            wall.tri((x0, y0, z), (x0, ym, z+rise-0.1), (x0, y1, z)); wall.tri((x1, y1, z), (x1, ym, z+rise-0.1), (x1, y0, z))
        else:
            xm = (x0+x1)/2
            acc.quad((x1+ov, y0-ov, z), (x1+ov, y1+ov, z), (xm, y1+ov, z+rise), (xm, y0-ov, z+rise))
            acc.quad((x0-ov, y1+ov, z), (x0-ov, y0-ov, z), (xm, y0-ov, z+rise), (xm, y1+ov, z+rise))
            wall.tri((x1, y0, z), (xm, y0, z+rise-0.1), (x0, y0, z)); wall.tri((x0, y1, z), (xm, y1, z+rise-0.1), (x1, y1, z))
        # chimneys
        for i in range(2):
            cx = x0+w*(0.25+0.5*i); cy = y0+d*0.5
            wall.box((cx, cy, z+rise+0.4), (0.7, 0.9, 1.8))
    elif rtype == 'mansard':
        ins, mh = 0.9, 2.8
        o = len(acc.V)
        lo = rrect(x0-0.2, y0-0.2, x1+0.2, y1+0.2, 0.4, n=3)
        hi = rrect(x0+ins, y0+ins, x1-ins, y1-ins, 0.3, n=3)
        for (x, y) in lo:
            acc.V.append(np.array([x, y, z]))
        for (x, y) in hi:
            acc.V.append(np.array([x, y, z+mh]))
        n = len(lo)
        for i in range(n):
            j = (i+1) % n
            acc.face([o+i, o+j, o+n+j, o+n+i])
        # low hip on top
        cxm, cym = (x0+x1)/2, (y0+y1)/2
        top = len(acc.V)
        acc.V.append(np.array([cxm, cym, z+mh+1.1]))
        for i in range(n):
            j = (i+1) % n
            acc.face([o+n+i, o+n+j, top])
        # dormers on the long faces (south and north)
        for (yy, s) in ((y0, -1), (y1, 1)):
            nd = max(1, int((w-2) // 2.6))
            for k in range(nd):
                cx = x0+1.3+(w-2.6)*(k+0.5)/nd
                cy = yy - s*0.2
                wall.box((cx, cy - s*(-0.25), z+1.35), (1.2, 0.9, 1.9))
                acc.box((cx, cy - s*(-0.25), z+2.45), (1.45, 1.15, 0.22))
                # dormer window
                p0 = np.array([cx-0.35, cy + s*0.21, z+0.75]);
                gv = [p0, p0+[0.7, 0, 0], p0+[0.7, 0, 1.05], p0+[0, 0, 1.05]]
                if s < 0:
                    gv = [gv[1], gv[0], gv[3], gv[2]]
                o2 = len(glass.V)
                glass.V += gv
                glass.face([o2, o2+1, o2+2, o2+3], lit=1.0 if hsh(bid, k, s) < 0.45 else 0.0, curt=0.6, wseed=hsh(bid, k, 9.0))
        # chimney stacks with pots
        for i in range(2):
            cx = x0+w*(0.22+0.56*i); cy = (y0+y1)/2
            wall.box((cx, cy, z+mh+0.9), (0.9, 1.3, 2.6))
            for k in range(3):
                acc.box((cx, cy-0.4+0.4*k, z+mh+2.4), (0.22, 0.22, 0.45))
    else:   # flat with a parapet and coping
        prism(acc, rrect(x0+0.3, y0+0.3, x1-0.3, y1-0.3, 0.2), z, z+0.05, top=True)
        # roof plant box (lift housing)
        acc.box(((x0+x1)/2, (y0+y1)/2, z+1.2), (min(w, 6)*0.5, min(d, 6)*0.5, 2.4))


# ------------------------------------------------------------------ street, lamps, trees
def street(mode, mats, x0, x1, y0, y1, pave_w=2.0, coll=None, look=blib.LOOK_DUSK, along='y'):
    """a roadway of cobbles between kerbs and paved pavements (axis-aligned)."""
    if 'cobble' not in mats:
        mats['cobble'] = blib.painted('cobble', 'cobble', dict(c=BP['cobble'], scale=7.0), mode, look)
        mats['pave'] = blib.painted('pave', 'stone', dict(c1=BP['pave'], c2='#8E858C', joint='#7C737C', bw=0.9, rh=0.6, bscale=0.8), mode, look)
        mats['kerb'] = blib.painted('kerb', 'plain', dict(c=BP['kerb'], bscale=2.0), mode, look)
    road, pave, kerb = Acc(), Acc(), Acc()
    if along == 'y':
        road.quad((x0+pave_w, y0, 0), (x1-pave_w, y0, 0), (x1-pave_w, y1, 0), (x0+pave_w, y1, 0))
        pave.box((x0+pave_w/2, (y0+y1)/2, 0.07), (pave_w, y1-y0, 0.14))
        pave.box((x1-pave_w/2, (y0+y1)/2, 0.07), (pave_w, y1-y0, 0.14))
        kerb.box((x0+pave_w-0.1, (y0+y1)/2, 0.08), (0.2, y1-y0, 0.16))
        kerb.box((x1-pave_w+0.1, (y0+y1)/2, 0.08), (0.2, y1-y0, 0.16))
    else:
        road.quad((x0, y0+pave_w, 0), (x1, y0+pave_w, 0), (x1, y1-pave_w, 0), (x0, y1-pave_w, 0))
        pave.box(((x0+x1)/2, y0+pave_w/2, 0.07), (x1-x0, pave_w, 0.14))
        pave.box(((x0+x1)/2, y1-pave_w/2, 0.07), (x1-x0, pave_w, 0.14))
        kerb.box(((x0+x1)/2, y0+pave_w-0.1, 0.08), (x1-x0, 0.2, 0.16))
        kerb.box(((x0+x1)/2, y1-pave_w+0.1, 0.08), (x1-x0, 0.2, 0.16))
    return [road.build('road', mats['cobble'], coll=coll), pave.build('pave', mats['pave'], coll=coll),
            kerb.build('kerb', mats['kerb'], coll=coll)]


def lamp_post(mode, mats, x, y, coll=None, look=blib.LOOK_DUSK, h=4.2):
    if 'metal' not in mats:
        mats['metal'] = blib.painted('metal', 'plain', dict(c=BP['metal'], bscale=4.0, dab=0.08), mode, look)
        mats['lamp_glow'] = blib.mat_emit('lamp_glow', BP['lamp_glow'], strength=1.0)
    a = Acc()
    # tapered post as an octagonal prism stack, a base, an arm, a lantern frame
    for (z0, z1, r0) in ((0, 0.5, 0.16), (0.5, h-0.4, 0.07)):
        prism(a, [(x+r0*math.cos(i*math.pi/4), y+r0*math.sin(i*math.pi/4)) for i in range(8)], z0, z1)
    a.box((x, y, h-0.25), (0.42, 0.42, 0.06))
    a.box((x, y, h+0.32), (0.48, 0.48, 0.08))
    for (dx, dy) in ((-0.19, -0.19), (0.19, -0.19), (0.19, 0.19), (-0.19, 0.19)):
        a.box((x+dx, y+dy, h+0.03), (0.035, 0.035, 0.55))
    g = Acc()
    g.box((x, y, h+0.03), (0.34, 0.34, 0.5))
    out = [a.build('lamp_post', mats['metal'], coll=coll), g.build('lamp_glass', mats['lamp_glow'], coll=coll)]
    cam = bpy.context.scene.camera
    if cam is not None:
        out.append(halo(f'halo_{x:.0f}_{y:.0f}', (x, y, h+0.03), cam.location, 1.1, BP['lamp_glow'], 0.35, coll))
    return out


def halo(name, c, cam_loc, r, col, k, coll=None):
    """a soft glow card facing the camera (painted lamp halo): radial falloff, additive"""
    from sflib import new_material
    m, b = new_material(name)
    tc = b.node('ShaderNodeTexCoord')
    g = b.node('ShaderNodeTexGradient', gradient_type='SPHERICAL')
    b._set(g.inputs['Vector'], tc.outputs['Object'])
    f = b.math('POWER', g.outputs['Fac'], 2.2)
    em = b.node('ShaderNodeEmission'); b._set(em.inputs['Color'], col); b._set(em.inputs['Strength'], b.mul(f, k))
    tr = b.node('ShaderNodeBsdfTransparent')
    ad = b.node('ShaderNodeAddShader'); b.nt.links.new(tr.outputs[0], ad.inputs[0]); b.nt.links.new(em.outputs[0], ad.inputs[1])
    o = b.node('ShaderNodeOutputMaterial', target='ALL'); b.nt.links.new(ad.outputs[0], o.inputs['Surface'])
    a = Acc(); a.quad((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))
    ob = a.build(name, m, coll=coll)
    ob.scale = (r, r, r)
    ob.location = c
    from mathutils import Vector
    d = Vector(cam_loc) - Vector(c)
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ob.visible_shadow = False
    return ob


def tree(mode, mats, x, y, h=7.0, crown=2.6, coll=None, look=blib.LOOK_DUSK, tid=0):
    """a street tree: tapered trunk, a crown of 7 leaf clusters (each a displaced icosphere), painted foliage
    (lit clusters toward the key, deep shade inside: the cluster shapes read, not a ball)"""
    if 'foliage' not in mats:
        mats['foliage'] = blib.painted('foliage', 'plain', dict(c=BP['foliage'], bscale=3.0, dab=0.16, aniso=(1, 1, 1), bump=0.6), mode, look)
        mats['trunk'] = blib.painted('trunk', 'plain', dict(c=BP['trunk'], bscale=4.0), mode, look)
    t = Acc()
    prism(t, [(x+0.16*math.cos(i*math.pi/3), y+0.16*math.sin(i*math.pi/3)) for i in range(6)], 0, h*0.55)
    out = [t.build(f'trunk{tid}', mats['trunk'], smooth=True, coll=coll)]
    import bmesh
    from mathutils import noise, Vector
    bm = bmesh.new()
    cl = [(0, 0, 0.62, 1.0), (0.55, 0.2, 0.55, 0.72), (-0.5, 0.35, 0.58, 0.7), (0.1, -0.55, 0.57, 0.68), (0.15, 0.5, 0.8, 0.66),
          (-0.3, -0.35, 0.82, 0.62), (0.45, -0.25, 0.85, 0.55)]
    for (dx, dy, dz, rs) in cl:
        res = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=crown*0.55*rs)
        for v in res['verts']:
            v.co += Vector((x+dx*crown, y+dy*crown, h*dz+crown*0.2))
            n = noise.noise(v.co*1.6+Vector((tid*13.1, 0, 0)))
            v.co += (v.co - Vector((x+dx*crown, y+dy*crown, h*dz+crown*0.2))).normalized()*n*0.22*crown
    me = bpy.data.meshes.new(f'crown{tid}')
    bm.to_mesh(me); bm.free()
    me.shade_smooth()
    ob = bpy.data.objects.new(f'crown{tid}', me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    me.materials.append(mats['foliage'])
    out.append(ob)
    return out
