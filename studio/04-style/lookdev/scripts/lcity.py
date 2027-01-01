"""The far city: a district kit that reads as a skyline, on the layout's lots (dlayout.city()).

19 building types (district x roof x facade grammar), chosen per lot by the fixed hash:
  old town  O1 front-gable narrow house, O2 eave-gable house, O3 stepped gable, O4 hipped house, O5 flat with
            cornice (corner), all brick or limewash, slate or clay roofs, chimneys;
  mid city  M1 mansard with dormers, M2 flat with cornice and attic storey, M3 eave-gable plaster, M4 hipped tile,
            M5 corner house with a round turret, all pastel plaster;
  new town  N1 flat slab with parapet and roof plant, N2 setback top, N3 balcony bands, N4 terrace steps,
            N5 modern mansard, pale stone;
  towers    T1 slab with fins and a crown, T2 round banded tower with a ring, T3 stepped (deco) tower.
Facades: windows are drawn in the shader from facade coordinates (storeys 3.2 m; bays grouped in twos and threes
with wider piers between groups, a margin at corners; window size by district), never as a uniform grid.
Lights by rule: a lit 'flat' is one bay group on one floor (hash of building, floor, group), 12-22 % by district, a
few TV-blue; so lights come in clusters, never a sea of windows. Painted light in the shader (the render rule): the
act's key (low, WSW) by wrap-lambert, the sky from above, a street-canyon darkening toward the ground, depth haze.
Landmarks: the spire church, the domed market hall, the clock tower; the new town's towers in three designs.
Trees with trunks on the quays, the squares and the park. Painted skyline cards beyond the built city."""
import math
import os
import sys
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lscene as S  # noqa: E402
import lsdf as SD  # noqa: E402

sys.path.insert(0, S.STUDIO + '/04-style/directions/scripts')
import dlayout as DL  # noqa: E402
G = DL.G
h = DL.h
ST = 3.2

PAL = {
    'old': dict(walls=['#9A604E', '#8E5848', '#A46A52', '#87543F', '#B58A6E', '#C9B49A'],
                roofs=['#5E5A70', '#6A5E6E', '#986C5E', '#86605A'], trim='#D8CDB8'),
    'mid': dict(walls=['#D6C6A8', '#C8B4B8', '#A9B298', '#B07060', '#D2B49A', '#BFB4A6', '#C4A682', '#9E6A5C'],
                roofs=['#A06654', '#946050', '#5C5676', '#64607A'], trim='#E6DCC8'),
    'new': dict(walls=['#C8BCA8', '#9A8E86', '#B4AA9C', '#8E7A70', '#CFC6B6', '#A89C90', '#B88C7C', '#8C8AA0'],
                roofs=['#58526A', '#5E586C', '#64606E'], trim='#E2DACA'),
}
DIST_ID = {'old': 0.0, 'mid': 1.0, 'new': 2.0}
LIT_P = {'old': 0.15, 'mid': 0.12, 'new': 0.085}
FAC = {  # bay pitch, group size choices, window width, window height (m)
    'old': (2.3, (1, 2), 1.0, 1.65),
    'mid': (2.6, (2, 3), 1.15, 1.70),
    'new': (2.9, (3, 4), 1.55, 1.75),
    'tower': (2.4, (4, 6), 1.8, 2.3),
}


def lin3(hx):
    c = S.D.lin(hx)
    return (c[0], c[1], c[2])


class MB:
    """mesh builder with per-face attributes; every face gets its own vertices (facade coords stay sharp)"""

    def __init__(self):
        self.V = []; self.F = []; self.fu = []; self.fv = []
        self.fa = {k: [] for k in ('bid', 'wl', 'eave', 'bay', 'grp', 'ww', 'wh', 'kind', 'dist', 'lit')}
        self.col = []

    def face(self, pts, col, kind, bid=0.0, wl=1.0, eave=1e4, fac=(2.6, 2, 1.2, 1.7), dist=0.0, lit=0.15, uv=None):
        i = len(self.V)
        self.V.extend(pts)
        self.F.append(list(range(i, i + len(pts))))
        if uv is None:
            uv = [(0.0, p[2]) for p in pts]
        for (u, v) in uv:
            self.fu.append(u); self.fv.append(v)
        for k, val in (('bid', bid), ('wl', wl), ('eave', eave), ('bay', fac[0]), ('grp', fac[1]), ('ww', fac[2]),
                       ('wh', fac[3]), ('kind', kind), ('dist', dist), ('lit', lit)):
            self.fa[k].append(val)
        self.col.append(col)

    def wall(self, a, b, z0, z1, col, n_out, **kw):
        """a vertical quad from a to b (xy), heights z0..z1, facade u from a along to b"""
        a = np.asarray(a, float); b = np.asarray(b, float)
        L = float(np.linalg.norm(b - a))
        pts = [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]
        uv = [(0.0, z0), (L, z0), (L, z1), (0.0, z1)]
        d = b - a
        nrm = np.array([d[1], -d[0]])
        if nrm @ np.asarray(n_out) < 0:
            pts = pts[::-1]; uv = uv[::-1]
        self.face(pts, col, kw.pop('kind', 0.0), wl=L, uv=uv, **kw)

    def poly(self, pts, col, kind=2.0, up=True, **kw):
        pts = [tuple(p) for p in pts]
        P = np.asarray(pts)
        n = np.cross(P[1] - P[0], P[2] - P[0])
        if (n[2] < 0) == up:
            pts = pts[::-1]
        self.face(pts, col, kind, **kw)

    def vpoly(self, pts, n_out, col, kind=0.0, **kw):
        """a vertical polygon facing n_out (xy), facade u along the wall"""
        P = np.asarray(pts, float)
        nrm = np.cross(P[1] - P[0], P[2] - P[0])
        if nrm[0] * n_out[0] + nrm[1] * n_out[1] < 0:
            P = P[::-1]
        t = np.array([-n_out[1], n_out[0]], float)
        u = P[:, :2] @ t
        u = u - u.min()
        self.face([tuple(p) for p in P], col, kind, wl=float(u.max()), uv=[(float(a), float(p[2])) for a, p in zip(u, P)], **kw)

    def box(self, x0, x1, y0, y1, z0, z1, col, kind=2.0, top=True, **kw):
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        for (a, b, n) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
            self.wall(a, b, z0, z1, col, n, kind=kind, **kw)
        if top:
            self.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], col, kind=kind, **kw)

    def obj(self, name, mat):
        V = np.asarray(self.V, np.float32)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
        lens = np.array([len(f) for f in self.F], np.int32)
        loops = np.concatenate([np.asarray(f, np.int32) for f in self.F])
        me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops)
        me.polygons.add(len(self.F))
        me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(lens)[:-1]]).astype(np.int32))
        me.polygons.foreach_set('loop_total', lens)
        me.update()
        for nm, arr in (('fu', self.fu), ('fv', self.fv)):
            a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(arr, np.float32))
        for nm, arr in self.fa.items():
            a = me.attributes.new(nm, 'FLOAT', 'FACE'); a.data.foreach_set('value', np.asarray(arr, np.float32))
        c = np.asarray([lin3(x) if isinstance(x, str) else x for x in self.col], np.float32)
        a = me.attributes.new('alb', 'FLOAT_VECTOR', 'FACE'); a.data.foreach_set('vector', c.ravel())
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(mat)
        return ob


def roof_gable(m, x0, x1, y0, y1, ze, pitch_deg, col, ridge_x, wallcol, bid, ov=0.35, kwf=None, stepped=False):
    """gable roof: ridge along x (ridge_x True) or y, overhang ov; gable end walls in the wall colour"""
    kwf = kwf or {}
    t = math.tan(math.radians(pitch_deg))
    if ridge_x:
        half = (y1 - y0) / 2; yr = (y0 + y1) / 2; zr = ze + half * t
        a0, a1 = x0 - ov * 0.5, x1 + ov * 0.5
        m.poly([(a0, y0 - ov, ze - ov * t), (a1, y0 - ov, ze - ov * t), (a1, yr, zr), (a0, yr, zr)], col, 1.0, bid=bid)
        m.poly([(a1, y1 + ov, ze - ov * t), (a0, y1 + ov, ze - ov * t), (a0, yr, zr), (a1, yr, zr)], col, 1.0, bid=bid)
        for xx, n in ((x0, -1), (x1, 1)):
            pts = [(xx, y0, ze), (xx, y1, ze), (xx, yr, zr)]
            if stepped:
                pts = _stepped(pts, axis=1)
            m.vpoly(pts, (n, 0), wallcol, 0.0, bid=bid, eave=ze, **kwf)
        return zr
    else:
        half = (x1 - x0) / 2; xr = (x0 + x1) / 2; zr = ze + half * t
        a0, a1 = y0 - ov * 0.5, y1 + ov * 0.5
        m.poly([(x0 - ov, a1, ze - ov * t), (x0 - ov, a0, ze - ov * t), (xr, a0, zr), (xr, a1, zr)], col, 1.0, bid=bid)
        m.poly([(x1 + ov, a0, ze - ov * t), (x1 + ov, a1, ze - ov * t), (xr, a1, zr), (xr, a0, zr)], col, 1.0, bid=bid)
        for yy, n in ((y0, -1), (y1, 1)):
            pts = [(x1, yy, ze), (x0, yy, ze), (xr, yy, zr)]
            if stepped:
                pts = _stepped(pts, axis=0)
            m.vpoly(pts, (0, n), wallcol, 0.0, bid=bid, eave=ze, **kwf)
        return zr


def _stepped(tri, axis):
    """a stepped gable outline (crow steps) from a triangle (base a, base b, apex)"""
    a, b, c = [np.asarray(p, float) for p in tri]
    n = 4
    out = [tuple(a)]
    for i in range(1, n + 1):
        t = i / (n + 1)
        p = a + (c - a) * t
        q = a + (c - a) * (t + 1.0 / (n + 1))
        out.append((p[0], p[1], q[2]) if True else tuple(p))
        out.append((q[0], q[1], q[2]))
    out.append(tuple(c))
    for i in range(n, 0, -1):
        t = i / (n + 1)
        p = b + (c - b) * (t + 1.0 / (n + 1))
        q = b + (c - b) * t
        out.append((p[0], p[1], p[2]))
        out.append((q[0], q[1], p[2]))
    out.append(tuple(b))
    return out


def roof_hip(m, x0, x1, y0, y1, ze, pitch_deg, col, bid, ov=0.35):
    t = math.tan(math.radians(pitch_deg))
    w, d = x1 - x0, y1 - y0
    r = min(w, d) / 2
    zr = ze + r * t
    X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    zo = ze - ov * t
    if w >= d:
        ra, rb = (x0 + r, (y0 + y1) / 2, zr), (x1 - r, (y0 + y1) / 2, zr)
        m.poly([(X0, Y0, zo), (X1, Y0, zo), rb, ra], col, 1.0, bid=bid)
        m.poly([(X1, Y1, zo), (X0, Y1, zo), ra, rb], col, 1.0, bid=bid)
        m.poly([(X1, Y0, zo), (X1, Y1, zo), rb], col, 1.0, bid=bid)
        m.poly([(X0, Y1, zo), (X0, Y0, zo), ra], col, 1.0, bid=bid)
    else:
        ra, rb = ((x0 + x1) / 2, y0 + r, zr), ((x0 + x1) / 2, y1 - r, zr)
        m.poly([(X1, Y0, zo), (X1, Y1, zo), rb, ra], col, 1.0, bid=bid)
        m.poly([(X0, Y1, zo), (X0, Y0, zo), ra, rb], col, 1.0, bid=bid)
        m.poly([(X0, Y0, zo), (X1, Y0, zo), ra], col, 1.0, bid=bid)
        m.poly([(X1, Y1, zo), (X0, Y1, zo), rb], col, 1.0, bid=bid)
    return zr


def roof_mansard(m, x0, x1, y0, y1, ze, col, top_col, bid, front_y, side, dormers=True, wallcol=None, fac=None, dist=0.0, lit=0.15):
    s = min(1.6, (x1 - x0) * 0.18, (y1 - y0) * 0.18)
    zt = ze + 2.9
    X0, X1, Y0, Y1 = x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2
    m.poly([(X0, Y0, ze), (X1, Y0, ze), (x1 - s, y0 + s, zt), (x0 + s, y0 + s, zt)], col, 1.0, bid=bid)
    m.poly([(X1, Y1, ze), (X0, Y1, ze), (x0 + s, y1 - s, zt), (x1 - s, y1 - s, zt)], col, 1.0, bid=bid)
    m.poly([(X1, Y0, ze), (X1, Y1, ze), (x1 - s, y1 - s, zt), (x1 - s, y0 + s, zt)], col, 1.0, bid=bid)
    m.poly([(X0, Y1, ze), (X0, Y0, ze), (x0 + s, y0 + s, zt), (x0 + s, y1 - s, zt)], col, 1.0, bid=bid)
    m.poly([(x0 + s, y0 + s, zt), (x1 - s, y0 + s, zt), (x1 - s, y1 - s, zt), (x0 + s, y1 - s, zt)], top_col, 2.0, bid=bid)
    if dormers:
        L = x1 - x0
        nd = max(1, int((L - 2.0) / 3.2))
        for k in range(nd):
            xc = x0 + (k + 0.5) * L / nd
            yf = y0 - 0.1 if side > 0 else y1 + 0.1
            yb = yf + side * 1.4
            zb, ztop = ze + 0.6, ze + 2.2
            m.box(xc - 0.55, xc + 0.55, min(yf, yb), max(yf, yb), zb, ztop, wallcol or '#D8CDB8', kind=2.0, top=False, bid=bid)
            # the dormer's little window face (lit by the same flat rule as the floor below)
            m.wall((xc - 0.55, yf), (xc + 0.55, yf), zb, ztop, wallcol or '#D8CDB8', (0, -side), kind=4.0, bid=bid,
                   eave=ztop, fac=(1.1, 1, 0.7, 1.2), dist=dist, lit=lit)
            m.poly([(xc - 0.65, yf, ztop), (xc + 0.65, yf, ztop), (xc + 0.65, yb, ztop + 0.5), (xc - 0.65, yb, ztop + 0.5)], col, 1.0, bid=bid)
    return zt


def chimney(m, x, y, z, col, bid):
    m.box(x - 0.35, x + 0.35, y - 0.25, y + 0.25, z - 1.0, z + 1.3, col, kind=2.0, bid=bid)


def building(m, b, bid):
    d = b['dist']
    x0, x1, y0, y1 = b['x0'], b['x1'], b['y0'], b['y1']
    w, dd = x1 - x0, y1 - y0
    hv = h(bid * 0.13, 3.3)
    P = PAL[d]
    wall = P['walls'][int(h(bid, 1.1) * len(P['walls'])) % len(P['walls'])]
    roofc = P['roofs'][int(h(bid, 2.2) * len(P['roofs'])) % len(P['roofs'])]
    bay, grps, ww, wh = FAC[d]
    grp = grps[int(h(bid, 4.4) * len(grps)) % len(grps)]
    st = b['st'] + (int(h(bid, 9.1) * 4) if d == 'new' else (int(h(bid, 9.1) * 2.4) if d == 'mid' else 0))
    # v2 block rhythm: whole 90 m blocks step up or down a storey together (hash of the block cell), so the roofscape
    # has streets of taller and lower houses instead of a uniform carpet; corners of the old town keep their gables
    blk = h(math.floor(x0 / 90.0), math.floor(y0 / 90.0), 7.7)
    st = max(2, st + (-1 if blk < 0.30 else (1 if blk > 0.72 else 0)) + (1 if (d != 'old' and blk > 0.92) else 0))
    zt = st * ST + 0.6
    side = b['side']
    lit = LIT_P[d] * (0.7 + 0.6 * h(bid, 8.8))
    if b.get('row', 1) == 0:
        lit *= 3.0     # v2: the river-front row (the fronts the film looks at: where people sit at their windows)
    kw = dict(bid=float(bid), fac=(bay * (0.92 + 0.16 * h(bid, 5.5)), grp, ww, wh), dist=DIST_ID[d], lit=lit)
    # type choice
    if d == 'old':
        t = 'O1' if (w < 10.5 and hv < 0.55) else ('O3' if hv < 0.66 else ('O4' if hv < 0.78 else ('O5' if hv < 0.86 else 'O2')))
    elif d == 'mid':
        # v2: fewer flat roofs in the mid city (v1 2 in 7 flat: from the air a carpet of boxes)
        t = ['M1', 'M1', 'M3', 'M4', 'M2', 'M5', 'M1'][int(hv * 7) % 7]
    else:
        # v2: one plain slab in seven (v1 three): setbacks, terraces, balcony bands and modern mansards carry the new town
        t = ['N1', 'N2', 'N3', 'N4', 'N5', 'N3', 'N2'][int(hv * 7) % 7]
    roofed = t in ('O1', 'O2', 'O3', 'O4', 'M1', 'M3', 'M4', 'N5')
    ze = zt - (ST if t in ('M1', 'N5') else 0.0)
    if t in ('O1', 'O2', 'O3', 'O4'):
        ze = (st - 1) * ST + 0.6
    # walls (the four faces; windows on all, the shader keeps margins)
    for (a, bb, n) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
        m.wall(a, bb, 0.0, ze, wall, n, eave=ze, **kw)
    trim = P['trim']
    if t in ('O1', 'O3'):
        zr = roof_gable(m, x0, x1, y0, y1, ze, 52 if t == 'O1' else 48, roofc, False, wall, float(bid), kwf=dict(fac=kw['fac'], dist=kw['dist'], lit=lit), stepped=(t == 'O3'))
        if h(bid, 6.1) < 0.6:
            chimney(m, x0 + w * 0.3, (y0 + y1) / 2 + dd * 0.18, ze + (w / 2) * 1.0, '#7A5A50', float(bid))
    elif t == 'O2' or t == 'M3':
        zr = roof_gable(m, x0, x1, y0, y1, ze, 40, roofc, True, wall, float(bid), kwf=dict(fac=kw['fac'], dist=kw['dist'], lit=lit))
        if h(bid, 6.2) < 0.7:
            chimney(m, x0 + w * (0.2 + 0.6 * h(bid, 6.3)), (y0 + y1) / 2, zr, '#7A5A50', float(bid))
    elif t in ('O4', 'M4'):
        roof_hip(m, x0, x1, y0, y1, ze, 38, roofc, float(bid))
    elif t in ('M1', 'N5'):
        roof_mansard(m, x0, x1, y0, y1, ze, roofc if t == 'M1' else '#5E5A6E', '#6A6474', float(bid), None, side,
                     dormers=True, wallcol=trim, fac=kw['fac'], dist=kw['dist'], lit=lit)
    else:
        # flat roofs: a cornice band, a parapet, roof plant; N2 sets back its top storey; N4 steps
        m.box(x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, ze - 0.45, ze, trim, kind=2.0, top=False, bid=float(bid))
        m.poly([(x0, y0, ze), (x1, y0, ze), (x1, y1, ze), (x0, y1, ze)], '#544E62', 2.0, bid=float(bid))
        if t == 'M2' or t == 'O5':
            # an attic storey set back 1.2 m, with its own small windows
            ax0, ax1, ay0, ay1 = x0 + 1.2, x1 - 1.2, y0 + 1.2, y1 - 1.2
            if ax1 - ax0 > 3 and ay1 - ay0 > 3:
                for (a, bb, n) in (((ax0, ay0), (ax1, ay0), (0, -1)), ((ax1, ay0), (ax1, ay1), (1, 0)), ((ax1, ay1), (ax0, ay1), (0, 1)), ((ax0, ay1), (ax0, ay0), (-1, 0))):
                    m.wall(a, bb, ze, ze + 2.6, trim, n, eave=ze + 2.6, kind=0.0, bid=float(bid), fac=(bay, 1, ww * 0.8, 1.3), dist=kw['dist'], lit=lit)
                roof_hip(m, ax0, ax1, ay0, ay1, ze + 2.6, 25, roofc, float(bid), ov=0.2)
        elif t == 'N2':
            ax0, ax1, ay0, ay1 = x0 + 2.0, x1 - 2.0, y0 + 2.0, y1 - 2.0
            if ax1 - ax0 > 4 and ay1 - ay0 > 4:
                for (a, bb, n) in (((ax0, ay0), (ax1, ay0), (0, -1)), ((ax1, ay0), (ax1, ay1), (1, 0)), ((ax1, ay1), (ax0, ay1), (0, 1)), ((ax0, ay1), (ax0, ay0), (-1, 0))):
                    m.wall(a, bb, ze, ze + 6.4, wall, n, eave=ze + 6.4, kind=0.0, **kw)
                m.poly([(ax0, ay0, ze + 6.4), (ax1, ay0, ze + 6.4), (ax1, ay1, ze + 6.4), (ax0, ay1, ze + 6.4)], '#544E62', 2.0, bid=float(bid))
                m.box(ax0 - 0.2, ax1 + 0.2, ay0 - 0.2, ay1 + 0.2, ze + 6.1, ze + 6.4, trim, kind=2.0, top=False, bid=float(bid))
        elif t == 'N4':
            # terrace steps toward the back
            yy0, yy1 = (y0 + dd * 0.4, y1) if side > 0 else (y0, y1 - dd * 0.4)
            for (a, bb, n) in (((x0, yy0), (x1, yy0), (0, -1)), ((x1, yy0), (x1, yy1), (1, 0)), ((x1, yy1), (x0, yy1), (0, 1)), ((x0, yy1), (x0, yy0), (-1, 0))):
                m.wall(a, bb, ze, ze + 3.2, wall, n, eave=ze + 3.2, kind=0.0, **kw)
            m.poly([(x0, yy0, ze + 3.2), (x1, yy0, ze + 3.2), (x1, yy1, ze + 3.2), (x0, yy1, ze + 3.2)], '#544E62', 2.0, bid=float(bid))
        elif t == 'N3':
            # balcony bands: a slab line every second floor on the river face
            yf = y0 if side > 0 else y1
            for fl in range(2, st, 2):
                z = fl * ST
                m.box(x0 + 0.6, x1 - 0.6, min(yf, yf - side * 1.1), max(yf, yf - side * 1.1), z - 0.18, z, trim, kind=2.0, bid=float(bid))
        if h(bid, 8.3) < 0.45 and w > 7 and dd > 7:
            # v2 roof gardens: a planter strip along the river-side parapet with a green top (the targets' planters)
            yy = (y0 + 1.0, y0 + 2.2) if side > 0 else (y1 - 2.2, y1 - 1.0)
            m.box(x0 + 1.0, x1 - 1.0, yy[0], yy[1], ze, ze + 0.6, '#7A6A60', kind=2.0, bid=float(bid))
            m.box(x0 + 1.1, x1 - 1.1, yy[0] + 0.1, yy[1] - 0.1, ze + 0.6, ze + 1.3, '#6E8A62', kind=2.0, bid=float(bid))
        if d == 'new' or h(bid, 7.7) < 0.5:
            # roof plant / stair house
            px = x0 + w * (0.25 + 0.5 * h(bid, 7.1)); py = y0 + dd * (0.3 + 0.4 * h(bid, 7.2))
            if w > 6 and dd > 6:
                m.box(px - 1.6, px + 1.6, py - 1.2, py + 1.2, ze, ze + 2.4, '#8A8290', kind=2.0, bid=float(bid))


def tower(m, b, bid, design):
    """three tower designs (T1 slab with fins and crown, T2 round banded with a ring, T3 stepped deco)"""
    x0, x1, y0, y1, H = b['x0'], b['x1'], b['y0'], b['y1'], b['h']
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    fac = FAC['tower']
    kw = dict(bid=float(bid), fac=(fac[0], fac[1][design % 2], fac[2], fac[3]), dist=3.0, lit=0.16)
    if design == 0:
        wall = '#C9C0B4'
        for (a, bb, n) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
            m.wall(a, bb, 0.0, H, wall, n, eave=H - 2, kind=3.0, **kw)
        # vertical fins every 6 m on the long faces
        for xf in np.arange(x0 + 3, x1 - 1, 6.0):
            m.box(xf - 0.25, xf + 0.25, y0 - 0.9, y0, 0.0, H + 1.0, '#DCD4C8', kind=2.0, bid=float(bid))
            m.box(xf - 0.25, xf + 0.25, y1, y1 + 0.9, 0.0, H + 1.0, '#DCD4C8', kind=2.0, bid=float(bid))
        m.poly([(x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H)], '#544E62', 2.0, bid=float(bid))
        # the crown: an open frame lifted over the roof
        m.box(x0 + 2, x1 - 2, y0 + 2, y1 - 2, H, H + 7, '#B8AEA4', kind=2.0, bid=float(bid))
        m.box(cx - 0.4, cx + 0.4, cy - 0.4, cy + 0.4, H + 7, H + 22, '#9A92A0', kind=2.0, bid=float(bid))
    elif design == 1:
        r = min(x1 - x0, y1 - y0) / 2 * 1.05
        n = 28
        wall = '#D6CCBE'
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0)); p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
            m.wall(p0, p1, 0.0, H, wall, (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)), eave=H - 2, kind=3.0,
                   bid=float(bid) + 0.37 * i, fac=(3.0, 1, 1.9, 2.4), dist=3.0, lit=0.16)
        for zb in np.arange(4 * ST, H, 4 * ST):        # banding every four floors
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                rr = r + 0.45
                p0 = (cx + rr * math.cos(a0), cy + rr * math.sin(a0)); p1 = (cx + rr * math.cos(a1), cy + rr * math.sin(a1))
                m.wall(p0, p1, zb - 0.35, zb, '#E6DED0', (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)), kind=2.0, bid=float(bid))
        top = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), H) for i in range(n)]
        m.poly(top, '#544E62', 2.0, bid=float(bid))
        # the crown ring and a short mast
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            rr = r * 0.8
            p0 = (cx + rr * math.cos(a0), cy + rr * math.sin(a0)); p1 = (cx + rr * math.cos(a1), cy + rr * math.sin(a1))
            m.wall(p0, p1, H, H + 5.5, '#C8BEB2', (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)), kind=2.0, bid=float(bid))
        m.box(cx - 0.3, cx + 0.3, cy - 0.3, cy + 0.3, H, H + 16, '#9A92A0', kind=2.0, bid=float(bid))
    else:
        # stepped: three setbacks, each with its own windows; a lantern top
        wall = '#CDB89C'
        tiers = [(0.0, H * 0.62, 0.0), (H * 0.62, H * 0.84, 2.2), (H * 0.84, H, 4.0)]
        for (za, zb, inset) in tiers:
            a0, a1, b0, b1 = x0 + inset, x1 - inset, y0 + inset, y1 - inset
            for (a, bb, n) in (((a0, b0), (a1, b0), (0, -1)), ((a1, b0), (a1, b1), (1, 0)), ((a1, b1), (a0, b1), (0, 1)), ((a0, b1), (a0, b0), (-1, 0))):
                m.wall(a, bb, za, zb, wall, n, eave=zb - 1.0, kind=3.0, **kw)
            m.poly([(a0, b0, zb), (a1, b0, zb), (a1, b1, zb), (a0, b1, zb)], '#8A7E78', 2.0, bid=float(bid))
            m.box(a0 - 0.3, a1 + 0.3, b0 - 0.3, b1 + 0.3, zb - 0.5, zb, '#E2D6C2', kind=2.0, top=False, bid=float(bid))
        m.box(cx - 2.2, cx + 2.2, cy - 2.2, cy + 2.2, H, H + 6, '#D9C9AE', kind=2.0, bid=float(bid))
        m.poly([(cx - 2.4, cy - 2.4, H + 6), (cx + 2.4, cy - 2.4, H + 6), (cx, cy, H + 14)], '#7A9A8C', 1.0, bid=float(bid))
        m.poly([(cx + 2.4, cy - 2.4, H + 6), (cx + 2.4, cy + 2.4, H + 6), (cx, cy, H + 14)], '#7A9A8C', 1.0, bid=float(bid))
        m.poly([(cx + 2.4, cy + 2.4, H + 6), (cx - 2.4, cy + 2.4, H + 6), (cx, cy, H + 14)], '#7A9A8C', 1.0, bid=float(bid))
        m.poly([(cx - 2.4, cy + 2.4, H + 6), (cx - 2.4, cy - 2.4, H + 6), (cx, cy, H + 14)], '#7A9A8C', 1.0, bid=float(bid))


LANDMARK_R = [(G.SPIRE, 34.0), (G.DOME, 30.0), (G.TOWN_HALL, 30.0)]


def in_landmark(b):
    cx, cy = (b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2
    for (p, r) in LANDMARK_R:
        if math.hypot(cx - p[0], cy - p[1]) < r:
            return True
    for t in DL.towers():
        if b['x1'] > t['x0'] - 4 and b['x0'] < t['x1'] + 4 and b['y1'] > t['y0'] - 4 and b['y0'] < t['y1'] + 4:
            return True
    return False


def landmarks(mat):
    """the spire church, the domed market hall, the clock tower: SDF solids (0.35 m), pre-lit by the city shader
    through face colours by height bands (stone body, copper roofs)"""
    out = []
    import lprops  # noqa: F401  (for parity of imports)

    def mk(name, f, lo, hi, vox, colfun):
        Gd = SD.Grid(lo, hi, vox)
        V, T = SD.mesh_from(Gd, f(Gd.X, Gd.Y, Gd.Z))
        m = MB()
        m.V = [tuple(v) for v in V]
        m.F = [list(t) for t in T]
        m.fu = [0.0] * len(V); m.fv = list(V[:, 2])
        cen = V[T].mean(1)
        for k in m.fa:
            m.fa[k] = [0.0] * len(T)
        m.fa['kind'] = [5.0] * len(T)
        m.col = [colfun(c) for c in cen]
        out.append(m.obj(name, mat))
    sx, sy = G.SPIRE
    copper = lin3('#6E9A8A'); stone = lin3('#C8B8A0'); slate = lin3('#5E5A70'); cream = lin3('#F0E6D0')

    def church(X, Y, Z):
        nave = SD.rbox(X, Y, Z, (sx + 22, sy, 9), (20, 8, 9), 0.3)
        roof = SD.smax(SD.rbox(X, Y, Z, (sx + 22, sy, 18), (20.5, 9, 9), 0.2),
                       np.maximum(SD.plane(X, Y, Z, (0, sy, 27), (0, 0.8, 0.6)), SD.plane(X, Y, Z, (0, sy, 27), (0, -0.8, 0.6))), 0.2)
        d = np.minimum(nave, roof)
        tw = SD.rbox(X, Y, Z, (sx, sy, 20), (5.5, 5.5, 20), 0.3)
        sp = SD.capsule(X, Y, Z, (sx, sy, 40), (sx, sy, 78), 6.2, 0.3)
        d = np.minimum(d, np.minimum(tw, sp))
        d = np.minimum(d, SD.sphere(X, Y, Z, (sx, sy - 5.6, 30), 2.2))     # the clock
        return d
    mk('lm_church', church, (sx - 12, sy - 14, -1), (sx + 46, sy + 14, 82), 0.35,
       lambda c: copper if c[2] > 40.2 else (cream if (c[2] > 27.5 and c[2] < 32.5 and c[1] < sy - 5.3) else (slate if (c[2] > 18.2 and c[0] > sx + 5.6) else stone)))
    dx, dy = G.DOME

    def market(X, Y, Z):
        drum = SD.capsule(X, Y, Z, (dx, dy, 0), (dx, dy, 16), 19.0)
        drum = SD.smax(drum, Z - 16.0, 0.3)
        dome = SD.smax(SD.sphere(X, Y, Z, (dx, dy, 15.5), 17.5), 15.5 - Z, 0.3)
        lant = SD.capsule(X, Y, Z, (dx, dy, 32), (dx, dy, 38), 2.6, 1.4)
        wings = SD.rbox(X, Y, Z, (dx, dy, 6), (30, 10, 6), 0.3)
        d = np.minimum(np.minimum(drum, dome), np.minimum(lant, wings))
        # ribs on the dome
        az = np.arctan2(Y - dy, X - dx)
        return d - 0.25 * np.clip(np.cos(az * 8) * 4 - 3, 0, 1) * (Z > 16)
    mk('lm_dome', market, (dx - 32, dy - 22, -1), (dx + 32, dy + 22, 41), 0.35,
       lambda c: copper if c[2] > 16.2 else (lin3('#D9C6A8')))
    tx, ty = G.TOWN_HALL

    def hall(X, Y, Z):
        body = SD.rbox(X, Y, Z, (tx, ty, 8), (18, 9, 8), 0.3)
        roof = SD.smax(SD.rbox(X, Y, Z, (tx, ty, 16), (18.5, 9.5, 6), 0.2),
                       np.maximum(SD.plane(X, Y, Z, (0, ty, 22), (0, 0.75, 0.66)), SD.plane(X, Y, Z, (0, ty, 22), (0, -0.75, 0.66))), 0.2)
        tw = SD.rbox(X, Y, Z, (tx, ty + 9, 21), (4.2, 4.2, 21), 0.25)
        bel = SD.smax(SD.rbox(X, Y, Z, (tx, ty + 9, 45), (3.8, 3.8, 3.2), 0.2), -SD.rbox(X, Y, Z, (tx, ty + 9, 45), (4.5, 2.0, 2.2), 0.3), 0.1)
        bel = SD.smax(bel, -SD.rbox(X, Y, Z, (tx, ty + 9, 45), (2.0, 4.5, 2.2), 0.3), 0.1)
        cap = SD.capsule(X, Y, Z, (tx, ty + 9, 48), (tx, ty + 9, 56), 4.8, 0.2)
        cap = SD.smax(cap, 48.0 - Z, 0.1)
        d = np.minimum(np.minimum(body, roof), np.minimum(np.minimum(tw, bel), cap))
        for (ox, oy) in ((0, -4.3), (4.3, 0), (0, 4.3), (-4.3, 0)):
            d = np.minimum(d, SD.sphere(X, Y, Z, (tx + ox, ty + 9 + oy, 37), 2.3) if True else d)
        return d
    mk('lm_hall', hall, (tx - 21, ty - 12, -1), (tx + 21, ty + 16, 58), 0.35,
       lambda c: copper if c[2] > 48.1 else (cream if (35 < c[2] < 39 and math.hypot(c[0] - tx, c[1] - ty - 9) > 4.0) else (slate if (14 < c[2] < 23 and abs(c[1] - ty - 9) > 4.3) else lin3('#CDBDA4'))))
    return out


def mat_city(name='city', key=(255.0, 18.0), key_col='#FFCFA4', k_key=1.75, sky_col='#9C94C4', k_sky=0.36,
             shade='#4A4262', k_shade=0.30, win_dark='#3A3652', win_lit='#FFB866', win_tv='#BFD2EE', lit_k=1.75,
             haze_scale=0.8, night=False, nb_scale=220.0):
    """the city's painted light (see the module notes); window grammar from the facade attributes"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
    N.clear()

    def at(nm):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = nm; a.attribute_type = 'GEOMETRY'
        return a

    def M(op, a, b=None, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                Lk(v, n.inputs[i])
        return n.outputs[0]
    fu = at('fu').outputs['Fac']; fv = at('fv').outputs['Fac']
    bid = at('bid').outputs['Fac']; wl = at('wl').outputs['Fac']; eave = at('eave').outputs['Fac']
    bay = at('bay').outputs['Fac']; grp = at('grp').outputs['Fac']; ww = at('ww').outputs['Fac']; wh = at('wh').outputs['Fac']
    kind = at('kind').outputs['Fac']; litp = at('lit').outputs['Fac']
    alb = at('alb').outputs['Vector']
    geo = N.new('ShaderNodeNewGeometry')
    nrm = geo.outputs['Normal']
    sep = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'], sep.inputs[0])
    sn = N.new('ShaderNodeSeparateXYZ'); Lk(nrm, sn.inputs[0])
    # ---- window grammar
    pier = 1.2
    GW = M('ADD', M('MULTIPLY', grp, bay), pier)
    U = M('SUBTRACT', wl, 1.8)
    ng = M('MAXIMUM', M('FLOOR', M('DIVIDE', U, GW)), 1.0)
    u0 = M('ADD', M('ADD', 0.9, M('MULTIPLY', M('SUBTRACT', U, M('MULTIPLY', ng, GW)), 0.5)), pier * 0.5)
    ul = M('SUBTRACT', fu, u0)
    gi = M('FLOOR', M('DIVIDE', ul, GW))
    inside = M('MULTIPLY', M('GREATER_THAN', ul, 0.0), M('LESS_THAN', gi, ng))
    lu = M('SUBTRACT', ul, M('MULTIPLY', gi, GW))
    wi = M('FLOOR', M('DIVIDE', lu, bay))
    fr = M('ABSOLUTE', M('SUBTRACT', M('SUBTRACT', lu, M('MULTIPLY', wi, bay)), M('MULTIPLY', bay, 0.5)))
    wx = M('MULTIPLY', M('LESS_THAN', fr, M('MULTIPLY', ww, 0.5)), M('LESS_THAN', wi, grp))
    fl = M('FLOOR', M('DIVIDE', fv, ST))
    fvv = M('SUBTRACT', fv, M('MULTIPLY', fl, ST))
    wy = M('MULTIPLY', M('GREATER_THAN', fvv, 0.95), M('LESS_THAN', fvv, M('ADD', 0.95, wh)))
    below = M('LESS_THAN', fv, M('SUBTRACT', eave, 0.4))
    is_wall = M('MULTIPLY', M('LESS_THAN', kind, 0.5), 1.0)
    is_tw = M('MULTIPLY', M('GREATER_THAN', kind, 2.5), M('LESS_THAN', kind, 4.5))
    canwin = M('MAXIMUM', is_wall, is_tw)
    win = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', wx, wy), M('MULTIPLY', inside, below)), canwin)
    # the lit rule: a flat = one bay group on one floor
    hv = N.new('ShaderNodeCombineXYZ'); Lk(bid, hv.inputs[0]); Lk(fl, hv.inputs[1]); Lk(gi, hv.inputs[2])
    wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; Lk(hv.outputs[0], wn.inputs['Vector'])
    # v2 neighbourhoods: the lit chance is scaled by a 220 m field (0.3x to 2.0x), so lights gather in a few warm
    # quarters with darker ones between (the painted targets' clusters), never an even sprinkle
    nbz = N.new('ShaderNodeTexNoise'); nbz.inputs['Scale'].default_value = 1.0 / nb_scale; nbz.inputs['Detail'].default_value = 0.0
    Lk(geo.outputs['Position'], nbz.inputs['Vector'])
    nbf = N.new('ShaderNodeMapRange'); nbf.interpolation_type = 'SMOOTHSTEP'
    nbf.inputs[1].default_value = 0.38; nbf.inputs[2].default_value = 0.66; nbf.inputs[3].default_value = 0.3; nbf.inputs[4].default_value = 2.0
    Lk(nbz.outputs['Fac'], nbf.inputs[0])
    lit = M('LESS_THAN', wn.outputs['Value'], M('MULTIPLY', litp, nbf.outputs[0]))
    wn2 = N.new('ShaderNodeTexWhiteNoise'); wn2.noise_dimensions = '3D'
    hv2 = N.new('ShaderNodeVectorMath'); hv2.operation = 'ADD'; Lk(hv.outputs[0], hv2.inputs[0]); hv2.inputs[1].default_value = (17.3, 5.1, 2.9)
    Lk(hv2.outputs[0], wn2.inputs['Vector'])
    tv = M('LESS_THAN', wn2.outputs['Value'], 0.14)
    # ---- painted light
    kd = A_dir(*key)
    dp = N.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; Lk(nrm, dp.inputs[0]); dp.inputs[1].default_value = kd
    wrap = M('DIVIDE', M('ADD', dp.outputs['Value'], 0.25), 1.25, clamp=True)
    skyt = M('ADD', 0.55, M('MULTIPLY', sn.outputs[2], 0.45))
    canyon = M('ADD', 0.55, M('MULTIPLY', M('DIVIDE', sep.outputs[2], 14.0, clamp=True), 0.45))
    roofy = M('GREATER_THAN', kind, 0.5)
    canyon = M('ADD', canyon, M('MULTIPLY', roofy, M('SUBTRACT', 1.0, canyon)))
    def vcol(hx, k):
        c = S.D.lin(hx); return (c[0] * k, c[1] * k, c[2] * k)
    def vscale(v, f):
        n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'
        if isinstance(v, tuple):
            n.inputs[0].default_value = v
        else:
            Lk(v, n.inputs[0])
        Lk(f, n.inputs['Scale']); return n.outputs[0]
    def vadd(a, b):
        n = N.new('ShaderNodeVectorMath'); n.operation = 'ADD'; Lk(a, n.inputs[0]); Lk(b, n.inputs[1]); return n.outputs[0]
    def vmul(a, b):
        n = N.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; Lk(a, n.inputs[0]); Lk(b, n.inputs[1]); return n.outputs[0]
    light = vadd(vadd(vscale(vcol(shade, k_shade), M('ADD', 0.0, 1.0)), vscale(vcol(sky_col, k_sky), skyt)),
                 vscale(vcol(key_col, k_key), wrap))
    light = vscale(light, canyon)
    # surface: a painted mottle (0.6 m and 2.5 m, +-7 %), a darker plinth, a light string course at each floor
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 3.0
    Lk(geo.outputs['Position'], nz.inputs['Vector'])
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 0.22; nz2.inputs['Detail'].default_value = 1.0
    Lk(geo.outputs['Position'], nz2.inputs['Vector'])
    mott = M('ADD', 1.0, M('MULTIPLY', M('ADD', M('SUBTRACT', nz.outputs['Fac'], 0.5), M('SUBTRACT', nz2.outputs['Fac'], 0.5)), 0.14))
    plinth = M('ADD', 0.86, M('MULTIPLY', M('GREATER_THAN', fv, 0.9), 0.14))
    course = M('ADD', 1.0, M('MULTIPLY', M('LESS_THAN', fvv, 0.16), M('MULTIPLY', is_wall, 0.10)))
    surf = M('MULTIPLY', M('MULTIPLY', mott, course), M('ADD', plinth, M('MULTIPLY', roofy, M('SUBTRACT', 1.0, plinth))))
    # v2 stone courses for near views: a joint line every 0.55 m up and every 1.1 m along (alternate courses offset
    # half a block), 8 % darker, only on walls and only within 250 m of the camera (beyond, it would alias)
    cdat = N.new('ShaderNodeCameraData')
    near = M('SUBTRACT', 1.0, M('DIVIDE', cdat.outputs['View Distance'], 250.0), clamp=True)
    crow = M('FLOOR', M('DIVIDE', fv, 0.55))
    jz = M('LESS_THAN', M('SUBTRACT', M('DIVIDE', fv, 0.55), crow), 0.06)
    jx = M('LESS_THAN', M('FRACT', M('DIVIDE', M('ADD', fu, M('MULTIPLY', M('MODULO', crow, 2.0), 0.55)), 1.1)), 0.03)
    joint = M('MULTIPLY', M('MINIMUM', M('ADD', jz, jx), 1.0), M('MULTIPLY', near, is_wall))
    surf = M('MULTIPLY', surf, M('SUBTRACT', 1.0, M('MULTIPLY', joint, 0.08)))
    col = vscale(vmul(alb, light), surf)
    # window frames and sills (a light border 8 cm round each window, a sill band under it)
    wx2 = M('MULTIPLY', M('LESS_THAN', fr, M('ADD', M('MULTIPLY', ww, 0.5), 0.09)), M('LESS_THAN', wi, grp))
    wy2 = M('MULTIPLY', M('GREATER_THAN', fvv, 0.82), M('LESS_THAN', fvv, M('ADD', 1.04, wh)))
    frame = M('MAXIMUM', M('SUBTRACT', M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', wx2, wy2), M('MULTIPLY', inside, below)), canwin), win), 0.0)
    trimc = vscale(vcol('#E4DACA', 1.0), M('MULTIPLY', light_l := M('ADD', 0.0, 1.0), 1.0))
    trimc = vmul(trimc, light)
    fmix = N.new('ShaderNodeMix'); fmix.data_type = 'VECTOR'; Lk(frame, fmix.inputs[0]); Lk(col, fmix.inputs[4]); Lk(trimc, fmix.inputs[5])
    col = fmix.outputs[1]
    # windows: dark glass (a touch of sky), lit warm or TV-blue
    wd0 = vscale(vcol(win_dark, 1.0), M('ADD', 0.75, M('MULTIPLY', skyt, 0.3)))
    wdm = N.new('ShaderNodeMix'); wdm.data_type = 'VECTOR'; wdm.inputs[0].default_value = 0.35
    Lk(wd0, wdm.inputs[4]); Lk(vmul(alb, light), wdm.inputs[5])
    wd = wdm.outputs[1]
    wl_c = N.new('ShaderNodeMix'); wl_c.data_type = 'VECTOR'; Lk(tv, wl_c.inputs[0])
    wl_c.inputs[4].default_value = vcol(win_lit, lit_k); wl_c.inputs[5].default_value = vcol(win_tv, lit_k * 0.7)
    wcol = N.new('ShaderNodeMix'); wcol.data_type = 'VECTOR'; Lk(lit, wcol.inputs[0]); Lk(wd, wcol.inputs[4]); Lk(wl_c.outputs[1], wcol.inputs[5])
    out = N.new('ShaderNodeMix'); out.data_type = 'VECTOR'; Lk(win, out.inputs[0]); Lk(col, out.inputs[4]); Lk(wcol.outputs[1], out.inputs[5])
    c = out.outputs[1]
    hz = N.new('ShaderNodeGroup'); hz.node_tree = S.A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
    Lk(c, hz.inputs['Color'])
    # lit windows keep part of their light through the haze (lights read further than walls)
    keep = M('MULTIPLY', M('MULTIPLY', win, lit), 0.55)
    mixk = N.new('ShaderNodeMix'); mixk.data_type = 'RGBA'; Lk(keep, mixk.inputs[0]); Lk(hz.outputs['Color'], mixk.inputs[6]); Lk(c, mixk.inputs[7])
    em = N.new('ShaderNodeEmission'); Lk(mixk.outputs[2], em.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); Lk(em.outputs[0], o.inputs['Surface'])
    return m


def A_dir(bearing, elev):
    b, e = math.radians(bearing), math.radians(elev)
    return (math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e))


def build_buildings(mat, keep=None):
    B = DL.city()
    mm = {'old': MB(), 'mid': MB(), 'new': MB()}
    n = 0
    for i, b in enumerate(B):
        if in_landmark(b):
            continue
        if keep is not None and not keep(b):
            continue
        building(mm[b['dist']], b, i + 1)
        n += 1
    obs = [mm[k].obj('city_' + k, mat) for k in mm if mm[k].F]
    mt = MB()
    for j, t in enumerate(DL.towers()):
        tower(mt, t, 90000 + j, j % 3)
    obs.append(mt.obj('city_towers', mat))
    return obs, n


def tree_variants():
    """four tree designs: a trunk and a crown of 4-6 soft lobes (SDF, 0.28 m voxels): plane tree, lime, poplar, round"""
    vs = []
    designs = [
        ((0.0, 0.0, 9.0), [(0, 0, 9.5, 3.4), (1.8, 0.6, 8.2, 2.6), (-1.6, -0.8, 8.4, 2.7), (0.4, -1.6, 10.6, 2.4), (-0.6, 1.4, 11.0, 2.3)], 0.32),
        ((0.0, 0.0, 7.5), [(0, 0, 8.5, 3.0), (1.2, 0.8, 7.4, 2.3), (-1.4, 0.2, 7.6, 2.2), (0.2, -1.2, 9.8, 2.0)], 0.28),
        ((0.0, 0.0, 6.0), [(0, 0, 9.0, 1.7), (0, 0, 11.5, 1.5), (0, 0, 13.6, 1.1), (0.4, 0.3, 7.2, 1.6)], 0.24),
        ((0.0, 0.0, 5.5), [(0, 0, 7.0, 2.6), (1.0, -0.6, 6.4, 1.9), (-0.9, 0.7, 6.6, 1.9)], 0.24),
    ]
    for (top, lobes, rt) in designs:
        lo = np.array([-5.0, -5.0, -0.2]); hi = np.array([5.0, 5.0, 15.5])
        Gd = SD.Grid(lo, hi, 0.28)
        d = SD.capsule(Gd.X, Gd.Y, Gd.Z, (0, 0, 0), top, rt, rt * 0.7)
        cr = None
        # v2: each main lobe carries 3 smaller lobes on its outer side (golden angle, 0.45-0.6 of it) and the union is
        # tighter (0.5), so the crown reads as clumps of leaves with a broken outline, not a smooth lollipop
        ga = math.pi * (3 - math.sqrt(5))
        allb = list(lobes)
        for li, (x, y, z, r) in enumerate(lobes):
            for k in range(3):
                a = li * 1.7 + k * ga * 2.0
                pol = 0.9 + 0.5 * k / 2
                dirv = np.array([math.sin(pol) * math.cos(a), math.sin(pol) * math.sin(a), math.cos(pol)])
                allb.append((x + dirv[0] * r * 0.85, y + dirv[1] * r * 0.85, z + dirv[2] * r * 0.85, r * (0.45 + 0.15 * ((li + k) % 3) / 2)))
        for (x, y, z, r) in allb:
            e = SD.sphere(Gd.X, Gd.Y, Gd.Z, (x, y, z), r)
            cr = e if cr is None else SD.smin(cr, e, 0.5)
        V1, T1 = SD.mesh_from(Gd, d)
        V2, T2 = SD.mesh_from(Gd, cr)
        vs.append((V1, T1, V2, T2))
    return vs


def tree_points():
    """where trees stand: two rows on each quay (8.5 m apart), the meadows park (a loose grid), the squares"""
    P = []
    # v2: one quay row at 14 m (v1 8.5 m read as a solid hedge of lollipops hiding the fronts the film looks at)
    for side in (1, -1):
        for x in np.arange(-2550.0, 20.0, 14.0):
            if any(abs(x - bx) < 14 for bx in G.BRIDGES):
                continue
            y = G.river_y(x) + side * (G.river_w(x) + 8.5)
            P.append((x, y, int(h(x, side) * 2), 0.85 + 0.3 * h(x, side, 2.2)))
    # the park on the south bank: groves (5-9 trees round a centre) with open lawns between, an avenue along the path
    gi = 0
    # v2: denser groves (48 x 46 m cells, 25 % left open as lawns, 7-13 trees each): v1's sparse lollipops (70 x 64 m,
    # 35 % open, 5-9 trees) read as a sports pitch from the KF31 camera
    for x in np.arange(G.MEADOWS[0] + 30, G.MEADOWS[1] - 20, 48.0):
        for e in np.arange(40.0, 325.0, 46.0):
            gi += 1
            if h(gi, 0.3) < 0.25:
                continue
            gx = x + 22 * (h(gi, 1.1) - 0.5); gy = G.bank_line(x, -1) - e + 20 * (h(gi, 2.1) - 0.5)
            nt = 7 + int(h(gi, 3.1) * 7)
            var = [0, 1, 3][int(h(gi, 4.1) * 3) % 3]
            for k in range(nt):
                a = k * 2.39996 + gi
                r = 4.0 + 9.0 * math.sqrt((k + 0.5) / nt)
                P.append((gx + r * math.cos(a), gy + r * math.sin(a), var, 0.75 + 0.45 * h(gi, k, 5.1)))
    for t in np.arange(0.05, 0.95, 0.045):     # the avenue: the park's diagonal path
        x = G.MEADOWS[0] + (G.MEADOWS[1] - G.MEADOWS[0]) * t
        y = G.bank_line(x, -1) - 40 - 250 * t
        for o in (-7.0, 7.0):
            P.append((x + o * 0.5, y + o, 2, 0.9))
    for (cx, cy) in ((-860.0, 200.0), (-1640.0, 150.0)):
        for a in range(10):
            th = a / 10 * 2 * math.pi
            P.append((cx + 46 * math.cos(th), cy + 40 * math.sin(th), 2, 0.9))
    return P


def build_trees(mat):
    vs = tree_variants()
    m = MB()
    trunk_c = lin3('#4A3A36')
    # v2: dusk-muted greens (v1 read as bright toy lollipops at the quay)
    greens = [lin3('#5E6E58'), lin3('#687456'), lin3('#566450'), lin3('#727A5A')]
    allV, allT, cols = [], [], []
    off = 0
    for i, (x, y, var, s) in enumerate(tree_points()):
        V1, T1, V2, T2 = vs[var]
        yaw = h(x, y) * 6.28
        c, sn = math.cos(yaw), math.sin(yaw)
        R = np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1]]) * s
        g = greens[int(h(y, x, 1.3) * 4) % 4]
        for (V, T, col) in ((V1, T1, trunk_c), (V2, T2, g)):
            Vw = V @ R.T + np.array([x, y, 0.0])
            allV.append(Vw); allT.append(T + off); cols.append(np.broadcast_to(col, (len(T), 3)))
            off += len(V)
    V = np.concatenate(allV); T = np.concatenate(allT); C = np.concatenate(cols)
    me = bpy.data.meshes.new('trees')
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.astype(np.int32).ravel())
    me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32))
    me.update()
    me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); me.update()
    for nm, val in (('fu', 0.0), ('fv', 0.0)):
        a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(len(V), val, np.float32))
    for nm in ('bid', 'wl', 'eave', 'bay', 'grp', 'ww', 'wh', 'dist', 'lit'):
        a = me.attributes.new(nm, 'FLOAT', 'FACE'); a.data.foreach_set('value', np.zeros(len(T), np.float32))
    a = me.attributes.new('kind', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.full(len(T), 6.0, np.float32))
    a = me.attributes.new('alb', 'FLOAT_VECTOR', 'FACE'); a.data.foreach_set('vector', C.astype(np.float32).ravel())
    ob = bpy.data.objects.new('trees', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob, len(tree_points())


def ground_and_water(night=False):
    """land (streets and quays) pre-lit; the river and the sea a soft mirror (one glossy bounce) tinted by the sky"""
    # land
    land = S.prelit('land', '#3A3348' if not night else '#1E1C2E', haze_scale=0.8, mottle=0.12, mscale=0.35)
    S.plane('land', -0.05, 40000.0, land, centre=(-1500.0, 0.0))
    # the park: a lawn (muted green under dusk) and its diagonal path
    pm = S.prelit('lawn', '#4E5A4C' if not night else '#1C2420', haze_scale=0.8, mottle=0.22, mscale=0.02)
    xs_ = np.arange(G.MEADOWS[0], G.MEADOWS[1] + 1, 20.0)
    Vp = [(x, G.bank_line(x, -1) - 2.0, 0.01) for x in xs_] + [(x, G.bank_line(x, -1) - 330.0, 0.01) for x in xs_]
    npn = len(xs_)
    S.D.mesh('lawn', np.array(Vp), [[i + npn, i + npn + 1, i + 1, i] for i in range(npn - 1)], mat=pm)
    path = S.prelit('path', '#8A7C74' if not night else '#2A2630', haze_scale=0.8)
    Vq = []
    ts = np.linspace(0.0, 1.0, 30)
    for t in ts:
        x = G.MEADOWS[0] + (G.MEADOWS[1] - G.MEADOWS[0]) * t
        y = G.bank_line(x, -1) - 40 - 250 * t
        Vq += [(x, y - 2.2, 0.03), (x, y + 2.2, 0.03)]
    S.D.mesh('path', np.array(Vq), [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(len(ts) - 1)], mat=path)
    # river polygon (both banks' water lines), the sea east of the quay
    xs = np.arange(-2700.0, 41.0, 10.0)
    top = [(x, G.river_y(x) + G.river_w(x)) for x in xs]
    bot = [(x, G.river_y(x) - G.river_w(x)) for x in xs]
    V = [(x, y, 0.02) for (x, y) in bot] + [(x, y, 0.02) for (x, y) in top]
    n = len(xs)
    F = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
    wm = bpy.data.materials.new('water'); wm.use_nodes = True
    nt = wm.node_tree; Nn = nt.nodes; Nn.clear()
    gl = Nn.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.08
    gl.inputs['Color'].default_value = (0.62, 0.60, 0.72, 1.0)
    em = Nn.new('ShaderNodeEmission'); em.inputs['Color'].default_value = S.D.lin('#3E3A5A' if not night else '#141630')
    ad = Nn.new('ShaderNodeAddShader'); nt.links.new(gl.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    o = Nn.new('ShaderNodeOutputMaterial'); nt.links.new(ad.outputs[0], o.inputs['Surface'])
    S.D.mesh('river', np.array(V), F, mat=wm)
    S.D.mesh('sea', np.array([(40.0, -30000, 0.02), (30000, -30000, 0.02), (30000, 30000, 0.02), (40.0, 30000, 0.02)]), [[0, 1, 2, 3]], mat=wm)
    # quay edges: a low stone kerb along each bank
    m = MB()
    for side in (1, -1):
        for x0 in np.arange(-2690.0, 40.0, 10.0):
            x1 = x0 + 10.0
            y0 = G.river_y(x0) + side * G.river_w(x0); y1 = G.river_y(x1) + side * G.river_w(x1)
            m.wall((x0, y0), (x1, y1), -0.5, 1.2, '#8A7E80', (0, -side), kind=2.0)
    return m


def bridges(m):
    for bx in G.BRIDGES:
        yc = G.river_y(bx); w = G.river_w(bx) + 6
        m.box(bx - 6, bx + 6, yc - w, yc + w, 5.5, 6.8, '#B4A694', kind=2.0)
        for k in (-1, 0, 1):
            yy = yc + k * w * 0.55
            m.box(bx - 5.4, bx + 5.4, yy - 1.6, yy + 1.6, -0.5, 5.5, '#A8998A', kind=2.0)


def skyline_card_image(path, seed, W=4096, H=640, layers=3, col=(120, 108, 140), lit=True):
    """a painted skyline: rooftop silhouettes (gables, flat tops, a few towers, domes and spires) in 3 value layers,
    lights in small clusters; RGBA (alpha = the silhouette)"""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for L in range(layers):
        base = H - 30 - L * 34
        x = 0
        k = 0
        shade = tuple(int(c * (0.86 + 0.07 * L)) for c in col)
        while x < W:
            w = int(22 + 70 * h(seed, L, k))
            ht = int(40 + 120 * h(seed, L, k, 2.2) * (1.0 - 0.25 * L))
            kind = h(seed, L, k, 3.3)
            top = base - ht
            d.rectangle([x, top, x + w, H], fill=shade + (255,))
            if kind < 0.35:
                d.polygon([(x - 2, top), (x + w + 2, top), (x + w // 2, top - int(w * 0.55))], fill=shade + (255,))
            elif kind < 0.40:
                d.rectangle([x + w // 3, top - int(ht * 1.2), x + 2 * w // 3, top], fill=shade + (255,))
            elif kind < 0.42:
                d.ellipse([x, top - w // 2, x + w, top + w // 2], fill=shade + (255,))
            elif kind < 0.44:
                d.polygon([(x + w // 2 - 6, top), (x + w // 2 + 6, top), (x + w // 2, top - 90)], fill=shade + (255,))
            if lit and L == 0:
                # lights in clusters (a lit flat = 2-3 dots on one row)
                for fl in range(int(ht / 14)):
                    if h(seed, k, fl, 5.5) < 0.16:
                        yy = base - 10 - fl * 14
                        for j in range(1 + int(h(seed, k, fl, 6.6) * 3)):
                            xx = x + 6 + j * 7 + int((w - 30) * h(seed, k, fl, 7.7))
                            if xx < x + w - 4:
                                d.rectangle([xx, yy, xx + 3, yy + 3], fill=(255, 205, 130, 255))
            x += w
            k += 1
    im.save(path)
    return path


def skyline_cards(cards):
    """cards: list of (centre xyz, facing unit (x, y), width m, height m, seed); emission image with alpha, hazed"""
    import lprops as PR
    obs = []
    for i, (c, n, w, ht, seed) in enumerate(cards):
        p = os.path.join(PR.TEX, 'skyline_%d.png' % seed)
        if not os.path.exists(p):
            skyline_card_image(p, seed)
        m = bpy.data.materials.new('card_%d' % i); m.use_nodes = True
        nt = m.node_tree; N = nt.nodes; N.clear()
        it = N.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(p); it.interpolation = 'Linear'
        hz = N.new('ShaderNodeGroup'); hz.node_tree = S.A.haze_group(); hz.inputs['Scale'].default_value = 2.0   # v2: 1.0 washed them out
        nt.links.new(it.outputs['Color'], hz.inputs['Color'])
        em = N.new('ShaderNodeEmission'); nt.links.new(hz.outputs['Color'], em.inputs['Color'])
        tr = N.new('ShaderNodeBsdfTransparent')
        mx = N.new('ShaderNodeMixShader'); nt.links.new(it.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        o = N.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
        m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
        n = np.array([n[0], n[1], 0.0]); n /= np.linalg.norm(n)
        u = np.array([n[1], -n[0], 0.0])
        c = np.asarray(c, float)
        V = [c - u * w / 2, c + u * w / 2, c + u * w / 2 + (0, 0, ht), c - u * w / 2 + (0, 0, ht)]
        me = bpy.data.meshes.new('card_%d' % i)
        me.from_pydata([tuple(v) for v in V], [], [[0, 1, 2, 3]])
        ul = me.uv_layers.new(); ul.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
        ob = bpy.data.objects.new('card_%d' % i, me); bpy.context.scene.collection.objects.link(ob)
        me.materials.append(m)
        obs.append(ob)
    return obs


DEFAULT_CARDS = [
    ((-3500.0, 0.0, -2.0), (1, 0), 7000.0, 120.0, 11),
    ((-5200.0, 600.0, -2.0), (1, -0.1), 9000.0, 140.0, 12),
    ((-7600.0, -400.0, -2.0), (1, 0.05), 13000.0, 170.0, 13),
    ((-1300.0, 2300.0, -2.0), (0, -1), 6000.0, 110.0, 14),
    ((-1800.0, 4200.0, -2.0), (0.1, -1), 9000.0, 140.0, 15),
    ((-1300.0, -2300.0, -2.0), (0, 1), 6000.0, 110.0, 16),
]


def street_lamps(x0=-1500.0, x1=-300.0, pitch=24.0, night=False):
    """v2: quay lamps (KF36): a post every 24 m on both quays, 3 m in from the kerb, skipping bridge heads; a warm
    lantern (emission 6x, so it blooms through haze and reflects in the river) and a soft pool on the paving under it
    (an emissive disc fading out with the radius). Returns the lamp positions."""
    post = S.prelit('lamp_post', '#2E2A36', haze_scale=1.3)
    head = bpy.data.materials.new('lamp_head'); head.use_nodes = True
    nt = head.node_tree; Nn = nt.nodes; Nn.clear()
    em = Nn.new('ShaderNodeEmission'); em.inputs['Color'].default_value = S.D.lin('#FFD49A'); em.inputs['Strength'].default_value = 9.0
    o = Nn.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs['Surface'])
    pool = bpy.data.materials.new('lamp_pool'); pool.use_nodes = True
    nt = pool.node_tree; Nn = nt.nodes; Nn.clear()
    tc = Nn.new('ShaderNodeTexCoord')
    gr = Nn.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    em2 = Nn.new('ShaderNodeEmission'); em2.inputs['Color'].default_value = S.D.lin('#FFC890'); em2.inputs['Strength'].default_value = 0.9
    tr = Nn.new('ShaderNodeBsdfTransparent')
    mx = Nn.new('ShaderNodeMixShader'); nt.links.new(gr.outputs['Fac'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em2.outputs[0], mx.inputs[2])
    o2 = Nn.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o2.inputs['Surface'])
    Vp, Fp, Vh, Fh = [], [], [], []
    pos = []
    for side in (1, -1):
        for x in np.arange(x0, x1, pitch):
            if any(abs(x - bx) < 16 for bx in G.BRIDGES):
                continue
            y = G.river_y(x) + side * (G.river_w(x) + 3.0)
            pos.append((x, y))
            n = len(Vp)
            r, hgt = 0.09, 4.2
            for (dx, dy) in ((-r, -r), (r, -r), (r, r), (-r, r)):
                Vp += [(x + dx, y + dy, 0.0)]
            for (dx, dy) in ((-r, -r), (r, -r), (r, r), (-r, r)):
                Vp += [(x + dx, y + dy, hgt)]
            Fp += [[n, n + 1, n + 5, n + 4], [n + 1, n + 2, n + 6, n + 5], [n + 2, n + 3, n + 7, n + 6], [n + 3, n + 0, n + 4, n + 7]]
            # lantern: an octahedron 0.32 m across
            k = len(Vh); c = (x, y, hgt + 0.3); a = 0.24
            Vh += [(c[0] + a, c[1], c[2]), (c[0] - a, c[1], c[2]), (c[0], c[1] + a, c[2]), (c[0], c[1] - a, c[2]), (c[0], c[1], c[2] + a * 1.3), (c[0], c[1], c[2] - a * 1.1)]
            Fh += [[k + 4, k + 0, k + 2], [k + 4, k + 2, k + 1], [k + 4, k + 1, k + 3], [k + 4, k + 3, k + 0],
                   [k + 5, k + 2, k + 0], [k + 5, k + 1, k + 2], [k + 5, k + 3, k + 1], [k + 5, k + 0, k + 3]]
    S.D.mesh('lamp_posts', np.array(Vp), Fp, mat=post)
    S.D.mesh('lamp_heads', np.array(Vh), Fh, mat=head)
    for i, (x, y) in enumerate(pos):
        ob = S.D.mesh('pool%d' % i, np.array([(-5.5, -5.5, 0.0), (5.5, -5.5, 0.0), (5.5, 5.5, 0.0), (-5.5, 5.5, 0.0)]), [[0, 1, 2, 3]], mat=pool)
        ob.location = (x, y, 0.06)
        ob.scale = (1.0, 1.0, 1.0)
    return pos
