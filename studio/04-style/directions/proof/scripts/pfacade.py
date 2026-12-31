"""Her block as a designed facade (condition 5, KF02's foreground; KF01's and KF12's wall) and the quay neighbours,
built for the bible's painted model and baked (condition 2).

Her block (x -26..29, south face y 55 over the river, parapet 24.4; geo.BLOCK) is designed once:
- 12 window axes at 4.5 m (x -22.5 .. 27); her window is axis 5 (x 0), the neighbour's French window axis 4 (x -4.5),
  top floor (19.75); floors 0 / 4.15 / 7.27 / 10.39 / 13.51 / 16.63 / 19.75, windows 1.7 x 2.2 m, sill 0.85 m
- a rusticated stone ground floor with five shopfronts and the entrance (axis 6) under a projecting ground cornice
- two oriel bays (axes 1 and 9, floors 1-5, 0.8 m proud) carrying top-floor balconies: the bays break the slab and
  catch the low western sun on their west cheeks
- every upper window in a stone architrave with a sill; lintel cornices on floors 1-2; a sill course on each floor
- French windows with balconies: axis 4 top floor (the neighbour, KF12), axes 2 and 7 floor 3
- a three-step main cornice (0.55 m corona) wrapping onto the east return, a slate mansard with dormers on even axes
- the east return (seen in KF02) with three window axes
Lit windows come in flats of two or three by the fixed hash (about 14 %), plus her room and the neighbour's.
Groups for the bake: 'blk_core' (x -12..10, z >= 13: the part KF01 and KF12 see from 12 m) at 0.7 cm a texel and
'blk_rest' at about 1.6 cm; 'quay' (the riverfront blocks KF02 sees within 450 m) at about 4.5 cm.
"""
import math
import numpy as np
import bpy
import pkit as K

D, L, A, G = K.D, K.L, K.A, K.G
Y0 = float(G.HER_FACE_Y)          # 55.0
X0, X1 = -26.0, 29.0
YB = Y0 + 18.0
FLV = [0.0, 4.15, 7.27, 10.39, 13.51, 16.63, 19.75]
TOP = 22.95
AX = [-22.5 + 4.5 * k for k in range(12)]
WW, WH, SILL = 1.7, 2.2, 0.85
RD = 0.28                         # window reveal depth
ORIEL = (1, 9)
OR_D = 0.8
FRENCH = {(4, 6): 'balcony', (2, 3): 'balcony', (7, 3): 'balcony', (1, 6): 'oriel_top', (9, 6): 'oriel_top'}
OPEN = {(5, 6): 'her', (4, 6): 'neighbour'}
SHOPS = [(0, 3.0), (2, 3.0), (4, 3.0), (8, 3.0), (10, 3.0)]
ENTR = 6
CORE = (-12.0, 10.0, 13.0)

# the painted model's look for the Afterglow (the low sun at bearing 255, 5 deg; the facade turned 15 deg from it
# sits in soft shade, west cheeks and jambs catch the sun); warm values (C's terracotta and plaster) in A's rule
import blib  # noqa: E402
LOOK_AG = dict(blib.LOOK_DUSK,
               key_dir=tuple(float(v) for v in A.sun_vec()), key='#FFC79C', key_k=1.05,
               shadow='#6A78C8', fill='#B4A6CC', fill_k=0.26,
               occl='#4A3C5A', occl_k=0.38, occl_dist=1.4,
               rim='#FFC79A', rim_k=0.0,
               term=(0.66, 0.86), brush_n=0.30, brush_t=0.08,
               keyvis=True, aovis=True, ao_samples=0)

def alb_plaster2(b, co, p):
    """v2 (review-proof-v1 G2): the bible's plaster without its orange fleck and with half its fine grain.
    The flecks were the brushed normal and the terminator jitter pushing single dabs of a wall that sits right at the
    terminator (south face, key 15 deg off its plane) into the warm key: the plaster now takes no terminator jitter
    and a weak bump (ALB below), so the wall stays in one soft shade. Grain: the 55/m tooth 2.8 -> 1.4 %, the fine
    dab layer 7 -> 3.5 %. Carried instead by large soft value shifts: a sky-fill gradient up the wall (+-5 % over
    the block's height, lighter under the cornice's sky) and broad 4-9 m washes (+-4 %), so the wall reads as soft
    paint, not stains."""
    base = b.rgb(p['c'])
    bf = blib.brush_field(b, co, scale=p.get('bscale', 1.2), aniso=(1.0, 1.0, 3.0), seed=p.get('seed', 0.0))
    col = blib.vary(b, base, bf, p.get('dab', 0.07))
    mot = b.noise(co, 0.28, detail=2.0, rough=0.5)
    col = blib.vary(b, col, mot, 0.05)
    x, y, z = b.sep(co)
    st = b.noise(b.comb(b.mul(b.add(x, y), 2.2), b.mul(z, 0.12), 0.0), 1.0, detail=2.0)
    col = blib.vary(b, col, b.smooth(0.35, 0.75, st), 0.04)
    gr = blib.grain_field(b, co, 55.0)
    col = blib.vary(b, col, gr, 0.014)
    bf2 = blib.brush_field(b, co, scale=p.get('bscale2', 3.6), aniso=(1.0, 1.0, 2.2), seed=p.get('seed', 0.0) + 7.0, detail=2.0, fine=0.2)
    col = blib.vary(b, col, bf2, p.get('dab2', 0.035))
    # large soft value shifts: the sky fill up the wall (z 0 -> 24 m) and broad washes
    zg = b.clamp01(b.math('DIVIDE', z, 24.0))
    col = blib.vary(b, col, zg, 0.05)
    wash = b.noise(b.comb(b.mul(x, 1.0), b.mul(y, 1.0), b.mul(z, 0.6)), 0.16, detail=1.0, rough=0.4)
    col = blib.vary(b, col, b.smooth(0.3, 0.7, wash), 0.04)
    return col, b.add(b.mul(bf, 0.7), b.mul(bf2, 0.3)), bf


blib.ALB['plaster2'] = alb_plaster2
ALB = dict(
    plaster=('plaster2', dict(c='#D2A383', bscale=1.1, dab=0.07, bscale2=3.6, dab2=0.035, bump=0.06, brush_t=0.0)),
    rust=('stone', dict(c1='#C9B597', c2='#BCA88A', joint='#8E7E6C', bw=1.25, rh=0.55, dab=0.07)),
    stone=('stone', dict(c1='#D9C0A0', c2='#CDB494', joint='#B09A82', bw=0.9, rh=0.42, dab=0.06)),
    slate=('tile', dict(c1='#5E5C6A', c2='#6A6676', m='#4A4856', bw=0.30, rh=0.17)),
)
QUAY_ALB = ['#E2CDAE', '#D6A58A', '#C9C7A8', '#DDB98A', '#BFC2C6']


class Acc:
    def __init__(self):
        self.V, self.F = [], []

    def quad(self, a, b, c, d):
        o = len(self.V)
        self.V += [a, b, c, d]
        self.F.append([o, o + 1, o + 2, o + 3])

    def box(self, x0, x1, y0, y1, z0, z1, skip=()):
        """axis-aligned box, outward faces; skip: names of faces left out ('n','s','e','w','t','b')"""
        P = {'s': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
             'n': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
             'e': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
             'w': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
             't': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
             'b': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
        for k, q in P.items():
            if k not in skip:
                self.quad(*q)


class Parts:
    """accumulators keyed by (group, material)"""

    def __init__(self):
        self.a = {}

    def __call__(self, grp, mat):
        return self.a.setdefault((grp, mat), Acc())


def grp_of(x, z):
    return 'blk_core' if CORE[0] <= x <= CORE[1] and z >= CORE[2] else 'blk_rest'


def openings():
    """south-face openings: list of dict(x0 x1 z0 z1 kind axis floor plane-y)"""
    O = []
    for f in range(1, 7):
        fl = FLV[f]
        for k, x in enumerate(AX):
            if k in ORIEL and f <= 5:
                continue
            kind = FRENCH.get((k, f))
            z0 = fl + (0.0 if kind else SILL)
            z1 = fl + (2.75 if kind else SILL + WH)
            O.append(dict(x0=x - WW / 2, x1=x + WW / 2, z0=z0, z1=z1, kind=kind or 'win', k=k, f=f, y=Y0))
    for (k, w) in SHOPS:
        x = AX[k] + 2.25
        O.append(dict(x0=x - w / 2, x1=x + w / 2, z0=0.4, z1=3.45, kind='shop', k=k, f=0, y=Y0))
    x = AX[ENTR] + 2.25
    O.append(dict(x0=x - 1.0, x1=x + 1.0, z0=0.0, z1=3.3, kind='door', k=ENTR, f=0, y=Y0))
    return O


def wall_with_holes(parts, holes, xa, xb, za, zb, y, normal, mat_of, extra_x=(), extra_z=()):
    """a planar wall (south: normal -y at plane y; or east: normal +x at plane x=y) minus rectangular holes,
    decomposed on the grid of all hole edges"""
    xs = sorted(set([xa, xb] + [h[0] for h in holes] + [h[1] for h in holes] + [v for v in extra_x if xa < v < xb]))
    zs = sorted(set([za, zb] + [h[2] for h in holes] + [h[3] for h in holes] + [v for v in extra_z if za < v < zb]))
    xs = [v for v in xs if xa <= v <= xb]
    zs = [v for v in zs if za <= v <= zb]
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes):
                continue
            a0, a1, b0, b1 = xs[i], xs[i + 1], zs[j], zs[j + 1]
            mat = mat_of(cz)
            if normal == 'S':
                parts(grp_of(cx, cz), mat).quad((a0, y, b0), (a1, y, b0), (a1, y, b1), (a0, y, b1))
            else:
                parts('blk_rest', mat).quad((y, a0, b0), (y, a1, b0), (y, a1, b1), (y, a0, b1))


def reveal(parts, o, grp, depth=RD, y=None):
    y = o['y'] if y is None else y
    x0, x1, z0, z1 = o['x0'], o['x1'], o['z0'], o['z1']
    acc = parts(grp, 'stone')
    acc.quad((x0, y, z0), (x0, y + depth, z0), (x0, y + depth, z1), (x0, y, z1))          # west jamb, faces +x
    acc.quad((x1, y + depth, z0), (x1, y, z0), (x1, y, z1), (x1, y + depth, z1))          # east jamb, faces -x
    acc.quad((x0, y + depth, z1), (x1, y + depth, z1), (x1, y, z1), (x0, y, z1))          # head, faces -z
    acc.quad((x0, y, z0), (x1, y, z0), (x1, y + depth, z0), (x0, y + depth, z0))          # sill, faces +z


def surround(parts, o, grp, lintel=False, y=None):
    y = o['y'] if y is None else y
    x0, x1, z0, z1 = o['x0'], o['x1'], o['z0'], o['z1']
    a = parts(grp, 'stone')
    w, p = 0.16, 0.05
    a.box(x0 - w, x0, y - p, y, z0, z1 + w, skip=('n',))
    a.box(x1, x1 + w, y - p, y, z0, z1 + w, skip=('n',))
    a.box(x0, x1, y - p, y, z1, z1 + w, skip=('n', 'b'))
    if lintel:
        a.box(x0 - 0.30, x1 + 0.30, y - 0.16, y, z1 + w, z1 + w + 0.16, skip=('n',))
    if o['kind'] == 'win':
        a.box(x0 - 0.15, x1 + 0.15, y - 0.12, y + 0.02, z0 - 0.08, z0, skip=('n',))


def build_block(mat_for):
    """her block -> {(group, mat): object}; mat_for(mat_name) gives the material. Also returns the window records."""
    parts = Parts()
    O = openings()
    holes = [(o['x0'], o['x1'], o['z0'], o['z1']) for o in O]
    # the oriels cover the wall behind them: no holes there; extra grid lines at the core edges
    rust_top = 3.85
    mat_of = lambda z: 'rust' if z < rust_top else 'plaster'
    wall_with_holes(parts, holes, X0, X1, 0.0, TOP, Y0, 'S', mat_of, extra_x=(CORE[0], CORE[1]) + tuple(a for k in ORIEL for a in (AX[k] - 1.5, AX[k] + 1.5)),
                    extra_z=(CORE[2], rust_top))
    for o in O:
        g = grp_of((o['x0'] + o['x1']) / 2, (o['z0'] + o['z1']) / 2)
        reveal(parts, o, g)
        if o['f'] >= 1:
            surround(parts, o, g, lintel=o['f'] in (1, 2))
    # oriels: a proud box, its front a wall with one window a floor, its cheeks plain plaster, a corbel and a cap
    win_oriel = []
    for k in ORIEL:
        x = AX[k]
        xa, xb, yf = x - 1.5, x + 1.5, Y0 - OR_D
        za, zb = 4.6, FLV[6] - 0.30
        oh = []
        for f in range(1, 6):
            fl = FLV[f]
            o = dict(x0=x - 0.75, x1=x + 0.75, z0=max(fl + SILL, za + 0.2), z1=fl + SILL + WH, kind='win', k=k, f=f, y=yf)
            oh.append(o)
            win_oriel.append(o)
        wall_with_holes(parts, [(o['x0'], o['x1'], o['z0'], o['z1']) for o in oh], xa, xb, za, zb, yf, 'S', lambda z: 'plaster')
        for o in oh:
            g = grp_of(x, (o['z0'] + o['z1']) / 2)
            reveal(parts, o, g, depth=0.22)
            surround(parts, o, g, lintel=o['f'] in (1, 2))
        g = grp_of(x, 10.0)
        pa = parts(g, 'plaster')
        pa.quad((xa, Y0, za), (xa, yf, za), (xa, yf, zb), (xa, Y0, zb))      # west cheek (faces -x: the sun)
        pa.quad((xb, yf, za), (xb, Y0, za), (xb, Y0, zb), (xb, yf, zb))      # east cheek
        st = parts(g, 'stone')
        st.box(xa - 0.1, xb + 0.1, yf - 0.1, Y0, za - 0.45, za, skip=('n',))                        # corbel
        st.box(xa - 0.15, xb + 0.15, yf - 0.15, Y0, zb, zb + 0.3, skip=('n',))                      # cap = balcony floor
        st.box(xa - 0.1, xb + 0.1, yf - 0.15, yf + 0.05, zb + 0.3, zb + 1.25, skip=())              # balustrade front
        st.box(xa - 0.1, xa + 0.1, yf - 0.15, Y0, zb + 0.3, zb + 1.25, skip=('n',))
        st.box(xb - 0.1, xb + 0.1, yf - 0.15, Y0, zb + 0.3, zb + 1.25, skip=('n',))
    # courses: the ground cornice and a sill course on every floor (broken by the oriels)
    st_rest = lambda x: parts(grp_of(x, 14.0) if False else 'blk_rest', 'stone')
    breaks = sorted([(AX[k] - 1.5, AX[k] + 1.5) for k in ORIEL])
    spans = []
    xa = X0
    for (b0, b1) in breaks:
        spans.append((xa, b0)); xa = b1
    spans.append((xa, X1))
    for (s0, s1) in [(X0, X1)]:
        parts('blk_rest', 'stone').box(s0, s1 + 0.25, Y0 - 0.25, Y0, 3.85, 4.35, skip=('n',))
        parts('blk_rest', 'stone').box(s0, s1 + 0.12, Y0 - 0.12, Y0, 3.72, 3.85, skip=('n',))
    for f in range(1, 7):
        z0, z1 = FLV[f] + SILL - 0.10, FLV[f] + SILL - 0.02
        for (s0, s1) in spans:
            # split at the core edges so the core group gets its own pieces
            cuts = sorted(set([s0, s1] + [c for c in (CORE[0], CORE[1]) if s0 < c < s1]))
            for a0, a1 in zip(cuts[:-1], cuts[1:]):
                parts(grp_of((a0 + a1) / 2, z0), 'stone').box(a0, a1, Y0 - 0.06, Y0, z0, z1, skip=('n',))
    # the main cornice (three steps) and its east return
    for (z0, z1, p) in ((TOP, 23.2, 0.14), (23.2, 23.85, 0.04), (23.85, 24.4, 0.55)):
        cuts = [X0, CORE[0], CORE[1], X1 + p]
        for a0, a1 in zip(cuts[:-1], cuts[1:]):
            parts(grp_of((a0 + a1) / 2, z0), 'stone').box(a0, a1, Y0 - p, Y0, z0, z1, skip=('n',))
        parts('blk_rest', 'stone').box(X1, X1 + p, Y0, YB, z0, z1, skip=('w', 's'))
    # the mansard: front and east slopes, a flat top; dormers on the even axes
    sl = parts('blk_rest', 'slate')
    mz0, mz1, inset = 24.4, 27.6, 1.3
    sl.quad((X0, Y0 + 0.3, mz0), (X1, Y0 + 0.3, mz0), (X1 - inset, Y0 + 0.3 + inset, mz1), (X0, Y0 + 0.3 + inset, mz1))
    sl.quad((X1, Y0 + 0.3, mz0), (X1, YB, mz0), (X1 - inset, YB, mz1), (X1 - inset, Y0 + 0.3 + inset, mz1))
    sl.quad((X0, Y0 + 0.3 + inset, mz1), (X1 - inset, Y0 + 0.3 + inset, mz1), (X1 - inset, YB, mz1), (X0, YB, mz1))
    dormers = []
    for k in range(0, 12, 2):
        x = AX[k]
        g = 'blk_rest'
        # v2: zinc-clad dormers (dark, the slate's material), as on a Paris mansard: pale stone dormers put bright
        # shapes under KF02's caption, which stands on this roof (review-proof-v1 G6)
        st = parts(g, 'slate')
        yd = Y0 + 0.75
        st.box(x - 0.75, x + 0.75, yd, Y0 + 2.4, mz0, 26.4, skip=('n',))
        sr = parts(g, 'slate')
        sr.quad((x - 0.95, yd - 0.1, 26.4), (x - 0.95, Y0 + 2.4, 26.4), (x, Y0 + 2.4, 27.25), (x, yd - 0.1, 27.25))
        sr.quad((x + 0.95, Y0 + 2.4, 26.4), (x + 0.95, yd - 0.1, 26.4), (x, yd - 0.1, 27.25), (x, Y0 + 2.4, 27.25))
        dormers.append(dict(x0=x - 0.45, x1=x + 0.45, z0=24.7, z1=26.0, y=yd - 0.005, kind='dormer', k=k, f=7))
    # the east return: plaster with three axes, rusticated ground floor
    eh = []
    for f in range(1, 7):
        for yy in (59.6, 64.0, 68.4):
            eh.append(dict(y0=yy - 0.7, y1=yy + 0.7, z0=FLV[f] + SILL, z1=FLV[f] + SILL + WH, f=f, yc=yy))
    eh_shop = dict(y0=57.2, y1=60.6, z0=0.4, z1=3.45, f=0, yc=58.9)
    wall_with_holes(parts, [(h['y0'], h['y1'], h['z0'], h['z1']) for h in eh + [eh_shop]], Y0, YB, 0.0, TOP, X1, 'E', mat_of, extra_z=(rust_top,))
    st = parts('blk_rest', 'stone')
    for h in eh + [eh_shop]:
        y0_, y1_, z0, z1 = h['y0'], h['y1'], h['z0'], h['z1']
        st.quad((X1, y0_, z0), (X1 - RD, y0_, z0), (X1 - RD, y0_, z1), (X1, y0_, z1))
        st.quad((X1 - RD, y1_, z0), (X1, y1_, z0), (X1, y1_, z1), (X1 - RD, y1_, z1))
        st.quad((X1 - RD, y0_, z1), (X1 - RD, y1_, z1), (X1, y1_, z1), (X1, y0_, z1))
        st.quad((X1, y0_, z0), (X1, y1_, z0), (X1 - RD, y1_, z0), (X1 - RD, y0_, z0))
        if h['f'] >= 1:
            st.box(X1, X1 + 0.12, y0_ - 0.15, y1_ + 0.15, z0 - 0.08, z0, skip=('w',))
            st.box(X1, X1 + 0.05, y0_ - 0.16, y0_, z0, z1 + 0.16, skip=('w',))
            st.box(X1, X1 + 0.05, y1_, y1_ + 0.16, z0, z1 + 0.16, skip=('w',))
            st.box(X1, X1 + 0.05, y0_, y1_, z1, z1 + 0.16, skip=('w',))
    for f in range(1, 7):
        st.box(X1, X1 + 0.06, Y0, YB, FLV[f] + SILL - 0.10, FLV[f] + SILL - 0.02, skip=('w',))
    st.box(X1, X1 + 0.25, Y0 - 0.25, YB, 3.85, 4.35, skip=('w',))
    objs = {}
    for (g, mname), acc in parts.a.items():
        if not acc.F:
            continue
        objs[(g, mname)] = D.mesh(f'{g}_{mname}', np.array(acc.V, np.float32), acc.F, mat=mat_for(mname))
    recs = dict(south=O, oriel=win_oriel, dormers=dormers, east=eh, east_shop=eh_shop)
    return objs, recs


def lit_state(k, f, side=0.0):
    """is a window lit (a flat of two or three axes on one floor, by the fixed hash) and its warmth"""
    flat = k // 3 if f % 2 else (k + 1) // 3
    on = L.h(flat, f, 3.7 + side) < 0.16
    warm = L.h(flat, f, 9.1 + side)
    return on, warm


def windows_mesh(recs, skip_open=True, name='blk_glass'):
    """the glass of every window, pre-lit (not baked): dark glass holding the sky (lighter at the top), or a lit room
    with a curtain on one side; a mullion and transom in dark frame. Returns the glass and frame objects."""
    GV, GF, GC = [], [], []
    FV, FF = [], []
    sky_top, sky_bot = D.lin3('#77709A'), D.lin3('#3C3754')
    warm_c = [D.lin3('#FFC683'), D.lin3('#F7B46E'), D.lin3('#FFD7A0')]
    curtain = D.lin3('#B0683E')

    def glass(p0, du, dv, lit, warm, curtain_side):
        # 2x2 cells so a curtain or the sky gradient has corners to vary over
        for (a, b, c0) in ((0.0, 0.5, 0), (0.5, 1.0, 1)):
            o = len(GV)
            q = [p0 + du * a, p0 + du * b, p0 + du * b + dv, p0 + du * a + dv]
            GV.extend(q); GF.append([o, o + 1, o + 2, o + 3])
            if lit:
                wc = warm_c[int(warm * 2.99)]
                cc = curtain * 1.1 if c0 == curtain_side else wc
                GC.extend([cc * 0.82, cc * 0.82, cc, cc])
            else:
                GC.extend([sky_bot, sky_bot, sky_top, sky_top])

    def frame(p0, du, dv, nrm):
        t = 0.045
        lu, lv = np.linalg.norm(du), np.linalg.norm(dv)
        u, v = du / lu, dv / lv
        for (c, a, b) in ((p0 + du * 0.5 + dv * 0.5, t, lv), (p0 + du * 0.5 + dv * 0.70, lu, t)):
            o = len(FV)
            FV.extend([c - u * a / 2 - v * b / 2 - nrm * 0.03, c + u * a / 2 - v * b / 2 - nrm * 0.03, c + u * a / 2 + v * b / 2 - nrm * 0.03, c - u * a / 2 + v * b / 2 - nrm * 0.03])
            FF.append([o, o + 1, o + 2, o + 3])
    for o in recs['south'] + recs['oriel'] + recs['dormers']:
        if skip_open and (o['k'], o['f']) in OPEN and o in recs['south']:
            continue
        if o['kind'] == 'door':
            continue
        y = o['y'] + (RD if o['kind'] != 'dormer' else 0.0) - 0.01
        if o in recs['oriel']:
            y = o['y'] + 0.21
        p0 = np.array([o['x0'], y, o['z0']]); du = np.array([o['x1'] - o['x0'], 0, 0]); dv = np.array([0, 0, o['z1'] - o['z0']])
        if o['kind'] == 'shop':
            on, warm = L.h(o['k'], 0, 2.2) < 0.6, 0.6
        elif o['kind'] == 'dormer':
            on, warm = False, 0.0                 # the attic is dark (no lit dormer under KF02's caption)
        else:
            on, warm = lit_state(o['k'], o['f'], 0.5 if o in recs['oriel'] else 0.0)
        glass(p0, du, dv, on, warm, int(L.h(o['k'], o['f'], 5.5) * 2))
        if o['kind'] in ('win', 'dormer', 'balcony', 'oriel_top'):
            frame(p0, du, dv, np.array([0, -1.0, 0]))
    for h in recs['east'] + [recs['east_shop']]:
        x = X1 - RD + 0.01
        p0 = np.array([x, h['y1'], h['z0']]); du = np.array([0, h['y0'] - h['y1'], 0]); dv = np.array([0, 0, h['z1'] - h['z0']])
        on, warm = lit_state(int(h['yc']), h['f'], 7.0)
        glass(p0, du, dv, on, warm, 0)
        if h['f'] >= 1:
            frame(p0, du, dv, np.array([1.0, 0, 0]))
    g = D.mesh(name, np.array(GV), GF, mat=A.mat_prelit(name + '_m', strength=1.0, haze_scale=1.6), pattrs={'col': np.array(GC, np.float32)})
    fr = D.mesh(name + '_frames', np.array(FV), FF, mat=A.mat_prelit(name + '_fm', const='#2C2838', haze_scale=1.6))
    return g, fr


def balconies(mat_slab, mat_rail):
    """the French windows' balconies (slab and a railing of balusters): axis 4 top floor (KF12), axes 2 and 7 floor 3"""
    out = []
    for (k, f), kind in FRENCH.items():
        if kind != 'balcony':
            continue
        x, fl = AX[k], FLV[f]
        x0, x1 = x - WW / 2, x + WW / 2
        out.append(B_box('bslab', ((x0 + x1) / 2, Y0 - 0.25, fl - 0.07), (x1 - x0 + 0.5, 0.5, 0.14), mat_slab))
        out.append(B_box('brail', ((x0 + x1) / 2, Y0 - 0.46, fl + 0.98), (x1 - x0 + 0.46, 0.05, 0.05), mat_rail))
        out.append(B_box('brailb', ((x0 + x1) / 2, Y0 - 0.46, fl + 0.08), (x1 - x0 + 0.46, 0.04, 0.04), mat_rail))
        for xs in (x0 - 0.21, x1 + 0.21):
            # the side returns: a handrail and a bottom bar back to the wall, filled with balusters (a side panel,
            # never a bar end sticking out)
            out.append(B_box('bsidet', (xs, Y0 - 0.25, fl + 0.98), (0.05, 0.42, 0.05), mat_rail))
            out.append(B_box('bsideb', (xs, Y0 - 0.25, fl + 0.08), (0.04, 0.42, 0.04), mat_rail))
            for yb in (Y0 - 0.33, Y0 - 0.20, Y0 - 0.07):
                out.append(B_box('bsbal', (xs, yb, fl + 0.53), (0.022, 0.022, 0.86), mat_rail))
        for xb in np.arange(x0 - 0.17, x1 + 0.2, 0.13):
            out.append(B_box('bbal', (xb, Y0 - 0.46, fl + 0.53), (0.022, 0.022, 0.86), mat_rail))
    return out


def B_box(name, c, s, mat):
    return K.B.box(name, c, s, mat=mat)


def painted_mats():
    """the four facade materials in the painted render rule, reading 'keyvis' and 'aovis' (the bake wires lightmaps)"""
    M = {}
    for nm, (kind, p) in ALB.items():
        pp = dict(p); pp['space'] = 'WORLD'
        M[nm] = blib.painted(f'fac_{nm}', kind, pp, 'paint', LOOK_AG)
    return M


def quay_blocks(cam=None, xmin=-450.0):
    """the riverfront rows (both banks, row 0) between her block and x = xmin: the blocks KF02 passes within 450 m"""
    blds = [b for b in L.city(xmin=-5200.0, emax=60.0) if b['row'] == 0 and b['x1'] > xmin]
    return blds


def build_quay(blds, mat_for):
    """quay blocks as closed meshes (walls painted plaster in C's warm family by the block's palette index, roofs
    slate or tile) plus an eave cornice band; returns objects (one per material) for the 'quay' bake group"""
    parts = Parts()
    for b in blds:
        v, f, kd = L.building_mesh(b)
        wall = 'q%d' % b['pal']
        for ff, k in zip(f, kd):
            mat = wall if k.startswith('wall') else ('qroof' if k == 'roof' else 'qtile')
            acc = parts('quay', mat)
            o = len(acc.V)
            acc.V.extend([v[i] for i in ff]); acc.F.append(list(range(o, o + len(ff))))
        # eave cornice band on the street faces (0.35 m tall, 0.25 m proud)
        eave = b['h'] if b['roof'] in ('flat', 'tower') else b['h'] - (0.0 if b['roof'] == 'gable' else L.STOREY)
        y = b['y0'] if b['side'] > 0 else b['y1']
        acc = parts('quay', 'qstone')
        if b['side'] > 0:
            acc.box(b['x0'], b['x1'], y - 0.25, y, eave - 0.6, eave - 0.25, skip=('n',))
        else:
            acc.box(b['x0'], b['x1'], y, y + 0.25, eave - 0.6, eave - 0.25, skip=('s',))
    objs = {}
    for (g, mname), acc in parts.a.items():
        objs[(g, mname)] = D.mesh(f'{g}_{mname}', np.array(acc.V, np.float32), acc.F, mat=mat_for(mname))
    return objs


def quay_mats():
    M = {}
    for i, c in enumerate(QUAY_ALB):
        M['q%d' % i] = blib.painted(f'quay_q{i}', 'plaster', dict(c=c, space='WORLD', bscale=0.8, dab=0.10), 'paint', LOOK_AG)
    M['qroof'] = blib.painted('quay_roof', 'plain', dict(c='#7E7E8A', space='WORLD', bscale=0.5), 'paint', LOOK_AG)
    M['qtile'] = blib.painted('quay_tile', 'tile', dict(c1='#A2685A', c2='#94604E', m='#6E4038'), 'paint', LOOK_AG)
    M['qstone'] = blib.painted('quay_stone', 'plain', dict(c='#D8CCB4', space='WORLD', bscale=1.0), 'paint', LOOK_AG)
    return M


def quay_windows(blds, cam=None, name='quay_glass'):
    """windows on the quay blocks' street faces and east faces: dark glass holding the sky, lit flats warm"""
    GV, GF, GC = [], [], []
    sky_top, sky_bot = D.lin3('#58507A'), D.lin3('#38324E')
    for b in blds:
        faces = ('wall_s', 'wall_e') if b['side'] > 0 else ('wall_n', 'wall_e')
        for (c, n, ww, wh, on, warm) in L.windows(b, faces=faces, lit=0.12):
            c = np.array(c) + np.array(n) * 0.02
            du = np.array([ww / 2, 0, 0]) if n[1] != 0 else np.array([0, ww / 2, 0])
            dv = np.array([0, 0, wh / 2])
            o = len(GV)
            GV += [c - du - dv, c + du - dv, c + du + dv, c - du + dv]
            GF.append([o, o + 1, o + 2, o + 3])
            if on:
                col = D.lin3(A.PAL['win']) if warm < 0.7 else (D.lin3(A.PAL['win2']) if warm < 0.93 else D.lin3(A.PAL['win_tv']))
                GC += [col * 0.85, col * 0.85, col, col]
            else:
                GC += [sky_bot, sky_bot, sky_top, sky_top]
    return D.mesh(name, np.array(GV), GF, mat=A.mat_prelit(name + '_m', strength=1.0, haze_scale=1.6), pattrs={'col': np.array(GC, np.float32)})


# ------------------------------------------------------------------ the baked render material
SKIN = dict(fine=0.19, fine_scale=150.0, mid=0.40, mid_scale=10.0, clip_dn=0.13, clip_up=0.12,
            fine_fade=(25.0, 45.0), mid_fade=(70.0, 170.0))


def skin_layer(N, Lk, col_socket, sk=None):
    """proof v3 (review-proof-v2 section 8: the plaster back inside the bible's band): a render-time value layer over
    the paint map, resolution independent (the 0.57 cm texels blurred v2's tooth below 1 %): a fine tooth (noise at
    150/m, about 6 mm) and mid dabs twice v1's size (noise at 6.5/m, 8-25 cm, stretched along the wall), both value only
    (every channel scaled alike: no warm/cool flip), the dabs' darkening clipped at -13 % linear (about -6 % of the
    value) so nothing reads as a stain, and each faded out by view distance before it falls under a pixel (no shimmer
    in a move). Returns the multiplied colour socket."""
    sk = dict(SKIN, **(sk or {}))
    geo = N.new('ShaderNodeNewGeometry')
    cd = N.new('ShaderNodeCameraData')

    def fade(f0, f1):
        mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
        mr.inputs['From Min'].default_value = f0; mr.inputs['From Max'].default_value = f1
        mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        Lk(cd.outputs['View Distance'], mr.inputs['Value'])
        return mr.outputs['Result']

    def noise(scale, detail, rough, stretch=(1.0, 1.0, 1.0)):
        vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'; vm.inputs[1].default_value = stretch
        Lk(geo.outputs['Position'], vm.inputs[0])
        nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '3D'
        nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail; nz.inputs['Roughness'].default_value = rough
        Lk(vm.outputs[0], nz.inputs['Vector'])
        return nz.outputs['Fac']

    def signed(fac, amp, lo, hi):
        mr = N.new('ShaderNodeMapRange'); mr.clamp = True
        mr.inputs['From Min'].default_value = 0.5 - 0.5 / max(amp, 1e-6) * 1.0; mr.inputs['From Max'].default_value = 0.5 + 0.5 / max(amp, 1e-6) * 1.0
        mr.inputs['To Min'].default_value = -1.0; mr.inputs['To Max'].default_value = 1.0
        mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.0
        mr.inputs['To Min'].default_value = -amp; mr.inputs['To Max'].default_value = amp
        Lk(fac, mr.inputs['Value'])
        cl = N.new('ShaderNodeClamp'); cl.inputs['Min'].default_value = lo; cl.inputs['Max'].default_value = hi
        # centre: noise Fac sits about 0.5, so the map gives about 0 there
        Lk(mr.outputs['Result'], cl.inputs['Value'])
        return cl.outputs['Result']
    fv = signed(noise(sk['fine_scale'], 3.0, 0.55), 2 * sk['fine'], -1.0, 1.0)
    mv = signed(noise(sk['mid_scale'], 1.5, 0.45, (1.0, 1.0, 1.7)), 2 * sk['mid'], -sk['clip_dn'], sk['clip_up'])
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; Lk(fv, a.inputs[0]); Lk(fade(*sk['fine_fade']), a.inputs[1])
    b_ = N.new('ShaderNodeMath'); b_.operation = 'MULTIPLY'; Lk(mv, b_.inputs[0]); Lk(fade(*sk['mid_fade']), b_.inputs[1])
    s_ = N.new('ShaderNodeMath'); s_.operation = 'ADD'; Lk(a.outputs[0], s_.inputs[0]); Lk(b_.outputs[0], s_.inputs[1])
    one = N.new('ShaderNodeMath'); one.operation = 'ADD'; one.inputs[1].default_value = 1.0; Lk(s_.outputs[0], one.inputs[0])
    mul = N.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    Lk(col_socket, mul.inputs[0]); Lk(one.outputs[0], mul.inputs['Scale'])
    return mul.outputs[0]


def soft_copy(img_path, radius=9.0):
    """proof v4: a blurred copy of a paint map (cached beside it), for softening a baked block's texture per shot"""
    import os
    from PIL import Image, ImageFilter
    out = img_path.replace('_paint.png', f'_paint_soft{int(radius)}.png')
    if not os.path.exists(out):
        Image.open(img_path).convert('RGB').filter(ImageFilter.GaussianBlur(radius)).save(out)
    return out


def baked_mat(name, img_path, haze_scale=1.0, rim_k=0.35, tint=1.0, skin=None, soften=0.0):
    """one paint-map lookup (UV 'lm'), the sun's rim on silhouettes facing away from the low sun (view dependent, so
    not in the bake), and A's haze; proof v3: the render-time skin layer (skin_layer) over the paint"""
    import os
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'lm'
    t = N.new('ShaderNodeTexImage'); t.interpolation = 'Linear'
    img = bpy.data.images.get(os.path.basename(img_path)) or bpy.data.images.load(img_path, check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    t.image = img
    Lk(uv.outputs[0], t.inputs['Vector'])
    src = t.outputs['Color']
    if soften:
        ts = N.new('ShaderNodeTexImage'); ts.interpolation = 'Linear'
        sp_ = soft_copy(img_path)
        ims = bpy.data.images.get(os.path.basename(sp_)) or bpy.data.images.load(sp_, check_existing=True)
        ims.colorspace_settings.name = 'sRGB'; ts.image = ims
        Lk(uv.outputs[0], ts.inputs['Vector'])
        sm_ = N.new('ShaderNodeMix'); sm_.data_type = 'RGBA'; sm_.inputs[0].default_value = soften
        Lk(src, sm_.inputs[6]); Lk(ts.outputs['Color'], sm_.inputs[7]); src = sm_.outputs[2]
    tn = N.new('ShaderNodeMix'); tn.data_type = 'RGBA'; tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1.0
    Lk(src, tn.inputs[6]); tn.inputs[7].default_value = (tint, tint * 0.97, tint, 1.0) if not isinstance(tint, tuple) else tint
    hz = N.new('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
    Lk(skin_layer(N, Lk, tn.outputs[2], skin) if skin is not False else tn.outputs[2], hz.inputs['Color'])
    e = N.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); Lk(e.outputs[0], o.inputs['Surface'])
    return m


def load_baked(lib_path, haze=None, tint=None, skin=None, soften=None):
    """append the baked groups (meshes with their 'lm' UVs) from the bake library; give each its baked material"""
    import os
    with bpy.data.libraries.load(lib_path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    out = {}
    for ob in dst.objects:
        if ob is None:
            continue
        bpy.context.scene.collection.objects.link(ob)
        p = f'{K.BAKE}/{ob.name}_paint.png'
        m = baked_mat(f'{ob.name}__baked', p, haze_scale=(haze or {}).get(ob.name, 1.0), tint=(tint or {}).get(ob.name, 1.0), skin=skin, soften=(soften or {}).get(ob.name, 0.0))
        ob.data.materials.clear(); ob.data.materials.append(m)
        out[ob.name] = ob
    return out
