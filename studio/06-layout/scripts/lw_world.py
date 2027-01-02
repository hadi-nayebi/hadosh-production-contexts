"""Layout world (06-layout): the one geography of the key frames as a Workbench greybox.

Everything sits in geo.py's frame (metres, x east, y north, origin at the river mouth). Buildings come from
dlayout.city() (the same lots, heights and roofs the key frames and proof render), so a camera that frames a roof
here frames the same roof in the finished shot. Colours are Workbench object colours (dusk key: warm fronts facing
the low western light, cool lavender shade, warm lit windows). Nothing calls a random generator; variation is dlayout's
fixed hash.
Hero sets built here as proxies with real dimensions: her block (south front on the river, bays 3.4 m, see layout.md
L-D3), the rooms behind the four acting bays, the family room one floor down, the 2017 house and its office, the
station, harbour, headland, region terrain and towns. Linked assets (cloud_v2 mesh, characters) are added by lw_build.
"""
import math
import numpy as np
import bpy
import lw_common as C
import geo as G
import dlayout as DL

COL = {}


def col(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def mesh(name, V, F, color, coll='set', smooth=False):
    me = bpy.data.meshes.new(name)
    V = np.asarray(V, float)
    me.from_pydata([tuple(v) for v in V], [], [list(f) for f in F])
    me.update()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    ob.color = C.hexc(color) if isinstance(color, str) else color
    col(coll).objects.link(ob)
    return ob


class MB:
    """mesh accumulator: boxes, quads, prisms into one object"""
    def __init__(self):
        self.V, self.F = [], []

    def quad(self, q):
        o = len(self.V)
        self.V += [tuple(p) for p in q]
        self.F.append([o, o + 1, o + 2, o + 3])

    def poly(self, vs, faces):
        o = len(self.V)
        self.V += [tuple(p) for p in vs]
        for f in faces:
            self.F.append([o + i for i in f])

    def box(self, c, s, rz=0.0):
        cx, cy, cz = c
        sx, sy, sz = s[0] / 2, s[1] / 2, s[2] / 2
        ca, sa = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        P = []
        for (a, b, z) in [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]:
            x, y = a * sx, b * sy
            P.append((cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z * sz))
        self.poly(P, [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])

    def cyl(self, p0, p1, r0, r1=None, n=12):
        r1 = r0 if r1 is None else r1
        p0, p1 = np.array(p0, float), np.array(p1, float)
        d = p1 - p0
        d /= np.linalg.norm(d)
        a = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < 0.9 else np.cross(d, [1.0, 0, 0])
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        P = []
        for (p, r) in ((p0, r0), (p1, r1)):
            for k in range(n):
                t = 2 * math.pi * k / n
                P.append(p + r * (math.cos(t) * a + math.sin(t) * b))
        F = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
        F.append(list(range(n - 1, -1, -1)))
        F.append([n + k for k in range(n)])
        self.poly(P, F)

    def sphere(self, c, r, seg=16, rings=10):
        c = np.array(c, float)
        r = np.broadcast_to(np.array(r, float), (3,))
        P = [c + np.array([0, 0, -r[2]])]
        for i in range(1, rings):
            th = -math.pi / 2 + math.pi * i / rings
            for j in range(seg):
                ph = 2 * math.pi * j / seg
                P.append(c + r * np.array([math.cos(th) * math.cos(ph), math.cos(th) * math.sin(ph), math.sin(th)]))
        P.append(c + np.array([0, 0, r[2]]))
        F = []
        for j in range(seg):
            F.append([0, 1 + (j + 1) % seg, 1 + j])
        for i in range(rings - 2):
            for j in range(seg):
                a = 1 + i * seg + j
                b = 1 + i * seg + (j + 1) % seg
                F.append([a, b, b + seg, a + seg])
        top = len(P) - 1
        for j in range(seg):
            a = 1 + (rings - 2) * seg + j
            b = 1 + (rings - 2) * seg + (j + 1) % seg
            F.append([a, b, top])
        self.poly(P, F)

    def build(self, name, color, coll='set', smooth=False):
        if not self.V:
            return None
        return mesh(name, self.V, self.F, color, coll, smooth)


# ------------------------------------------------------------------ palette (dusk, the locked Afterglow key)
PAL = dict(
    wall=['#8E7A8A', '#A08478', '#7E7C96', '#9A8890', '#86788E'],   # five plaster/brick families (lavender-ochre)
    wall_old=['#A4806A', '#98786E', '#B08A70', '#8E7466', '#A88A78'],
    roof='#4E4660', roof_old='#6A4E4E', slate='#3E3A52', tower='#7A7E9E',
    win_lit='#FFC880', win_dark='#2E2A44', ground='#4A4658', grass='#46524A', water='#5A6494', quay='#7A7080',
    road='#3E3A4A', sea='#5C6898', sand='#8A7C78')

# her block: layout decision L-D3 (layout.md): the acting bays are 3.4 m apart (a Haussmann bay), not 4.5, so the
# camera can travel her window -> the neighbour's balcony -> the grandfather's room at 4-5 m on 35-40 mm under the cap
HER_FACE = G.HER_FACE_Y          # 55.0
BAY = 3.4
HER_BAYS = [BAY * k for k in range(-7, 8)]   # bay centres x along her front (x -23.8 .. 23.8)
FLOORS = [0.0, 4.2, 7.25, 10.3, 13.35, 16.7, 19.75]   # ground floor shopfronts, then storeys; 19.75 hers
WIN_W, SILL, WIN_H = 1.35, 0.45, 2.55       # French windows (sill 0.45 m, keyframes.md R2): people read waist up
ROOM_D = 5.0


def city(xmin=-2600.0, xmax=28.0, emax=1300.0):
    B = DL.city(xmin=xmin, xmax=xmax, emax=emax) + DL.towers()
    groups = {}
    wins_lit, wins_dark = MB(), MB()
    for b in B:
        V, F, K = DL.building_mesh(b)
        d = b['dist']
        wall = (PAL['wall_old'] if d == 'old' else PAL['wall'])[b['pal']]
        if b['roof'] == 'tower':
            wall = PAL['tower']
        roofc = PAL['roof_old'] if d == 'old' else (PAL['slate'] if b['roof'] == 'mansard' else PAL['roof'])
        for f, k in zip(F, K):
            key = ('roof', roofc) if k.startswith('roof') else ('wall', wall)
            g = groups.setdefault(key, MB())
            g.poly([V[i] for i in f], [list(range(len(f)))])
        # windows on the fronts the camera meets: river fronts (row 0) both sides, the towers, the first rows inland
        if b['row'] <= 1 or b['roof'] == 'tower':
            faces = ('wall_s', 'wall_e', 'wall_w') if b['side'] > 0 else ('wall_n', 'wall_e', 'wall_w')
            for (c, n, ww, hh, on, warm) in DL.windows(b, faces=faces, lit=0.22):
                n = np.array(n, float)
                t = np.array([-n[1], n[0], 0.0])
                c = np.array(c) + n * 0.03
                q = [c - t * ww / 2 - [0, 0, hh / 2], c + t * ww / 2 - [0, 0, hh / 2], c + t * ww / 2 + [0, 0, hh / 2], c - t * ww / 2 + [0, 0, hh / 2]]
                if n[0] < 0 or n[1] > 0:
                    q = q[::-1]
                (wins_lit if on else wins_dark).quad(q)
    obs = []
    for i, ((kind, c), g) in enumerate(sorted(groups.items())):
        obs.append(g.build('city_%s_%d' % (kind, i), c, 'city'))
    wins_lit.build('city_win_lit', PAL['win_lit'], 'city')
    wins_dark.build('city_win_dark', PAL['win_dark'], 'city')
    # landmarks: dome and spire
    m = MB()
    dx, dy = G.DOME
    m.cyl((dx, dy, 0), (dx, dy, 26), 16, n=24)
    m.sphere((dx, dy, 26), (16, 16, 13), seg=24, rings=8)
    sx, sy = G.SPIRE
    m.box((sx, sy, 17), (9, 9, 34))
    m.cyl((sx, sy, 34), (sx, sy, 74), 5.2, 0.2, n=8)
    m.build('landmarks', '#8A7E92', 'city')
    return B


def ground():
    # land: a big plate west of the coast, the city plate, the sea east of the quay (x > 40), the north bay
    m = MB()
    ys = np.linspace(-60000, 60000, 121)
    xs_w = -90000.0
    for y0, y1 in zip(ys[:-1], ys[1:]):
        c0, c1 = float(DL.coast_x(y0)), float(DL.coast_x(y1))
        m.quad([(xs_w, y0, 0), (c0, y0, 0), (c1, y1, 0), (xs_w, y1, 0)])
    m.build('land', PAL['ground'], 'ground')
    sea = MB()
    sea.quad([(-20000, -90000, -0.6), (120000, -90000, -0.6), (120000, 90000, -0.6), (-20000, 90000, -0.6)])
    sea.build('sea', PAL['sea'], 'ground')
    # the river water (cut visually by a lighter strip over the land plate) and its quays
    wv = MB()
    qv = MB()
    xs = np.arange(-2700.0, 45.0, 10.0)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        for (a, b, tgt, z) in ((-1, 1, wv, 0.05),):
            ya0, yb0 = G.river_y(x0) - G.river_w(x0), G.river_y(x0) + G.river_w(x0)
            ya1, yb1 = G.river_y(x1) - G.river_w(x1), G.river_y(x1) + G.river_w(x1)
            tgt.quad([(x0, ya0, z), (x1, ya1, z), (x1, yb1, z), (x0, yb0, z)])
        for s in (-1, 1):
            e0 = G.river_y(x0) + s * G.river_w(x0)
            e1 = G.river_y(x1) + s * G.river_w(x1)
            f0 = G.bank_line(x0, s)
            f1 = G.bank_line(x1, s)
            q = [(x0, e0, 2.4), (x1, e1, 2.4), (x1, f1, 2.4), (x0, f0, 2.4)]
            qv.quad(q if s < 0 else q[::-1])
            w = [(x0, e0, 0.0), (x1, e1, 0.0), (x1, e1, 2.4), (x0, e0, 2.4)]
            qv.quad(w if s > 0 else w[::-1])
    wv.build('river', PAL['water'], 'ground')
    qv.build('quays', PAL['quay'], 'ground')
    # park (south bank meadows) and street trees along both river fronts (lollipop proxies)
    p = MB()
    x0, x1 = G.MEADOWS
    p.quad([(x0, G.bank_line(x0, -1) - 330, 0.1), (x1, G.bank_line(x1, -1) - 330, 0.1), (x1, G.bank_line(x1, -1), 0.1), (x0, G.bank_line(x0, -1), 0.1)])
    p.build('park', PAL['grass'], 'ground')
    tr, tk = MB(), MB()
    for s in (-1, 1):
        for x in np.arange(-2500.0, -40.0, 14.0):
            if any(abs(x - bx) < 24 for bx in G.BRIDGES):
                continue
            y = G.river_y(x) + s * (G.river_w(x) + 6.5)
            tk.cyl((x, y, 2.4), (x, y, 6.5), 0.25, n=6)
            tr.sphere((x, y, 8.6), (3.0, 3.0, 2.8), seg=8, rings=5)
    tr.build('trees', '#4E5E50', 'ground')
    tk.build('trunks', '#3A3036', 'ground')
    # bridges (the datum)
    br = MB()
    for bx in G.BRIDGES:
        y0, y1 = G.bank_line(bx, -1), G.bank_line(bx, 1)
        br.box((bx, (y0 + y1) / 2, 6.0), (14.0, y1 - y0, 1.6))
        for k in (-1, 0, 1):
            br.box((bx, G.river_y(bx) + k * 20, 3.0), (3.0, 4.0, 6.0))
    br.build('bridges', '#8A7E86', 'ground')
    # street lamps along her quay (north bank, near her block) for scale at the street
    lm = MB()
    for x in np.arange(-60.0, 36.0, 12.0):
        y = G.river_y(x) + G.river_w(x) + 1.2
        lm.cyl((x, y, 2.4), (x, y, 6.6), 0.08, n=6)
        lm.sphere((x, y, 6.8), 0.3, seg=8, rings=4)
    lm.build('lamps', '#FFD89A', 'ground')


# ------------------------------------------------------------------ her block (hero set)
def her_block():
    x0, x1, y0, y1, hp = G.BLOCK
    y0 = HER_FACE
    m, tr, glass, lit = MB(), MB(), MB(), MB()
    # south front with openings: per floor, per bay, a window; walls built as strips round the openings
    zs = FLOORS + [23.0]
    for fi, fz in enumerate(FLOORS):
        z0, z1 = fz, zs[fi + 1]
        if fi == 0:
            # ground-floor shopfronts: piers and glazing
            for bx in HER_BAYS:
                m.quad([(bx - BAY / 2, y0, 0), (bx - 1.2, y0, 0), (bx - 1.2, y0, z1), (bx - BAY / 2, y0, z1)])
                m.quad([(bx + 1.2, y0, 0), (bx + BAY / 2, y0, 0), (bx + BAY / 2, y0, z1), (bx + 1.2, y0, z1)])
                m.quad([(bx - 1.2, y0, 3.1), (bx + 1.2, y0, 3.1), (bx + 1.2, y0, z1), (bx - 1.2, y0, z1)])
                (lit if int(bx / BAY) % 3 == 0 else glass).quad([(bx - 1.2, y0 + 0.2, 0), (bx + 1.2, y0 + 0.2, 0), (bx + 1.2, y0 + 0.2, 3.1), (bx - 1.2, y0 + 0.2, 3.1)])
            continue
        ws, wh = fz + SILL, fz + SILL + WIN_H
        for bx in HER_BAYS:
            a, b = bx - WIN_W / 2, bx + WIN_W / 2
            m.quad([(bx - BAY / 2, y0, z0), (a, y0, z0), (a, y0, z1), (bx - BAY / 2, y0, z1)])
            m.quad([(b, y0, z0), (bx + BAY / 2, y0, z0), (bx + BAY / 2, y0, z1), (b, y0, z1)])
            m.quad([(a, y0, z0), (b, y0, z0), (b, y0, ws), (a, y0, ws)])
            m.quad([(a, y0, wh), (b, y0, wh), (b, y0, z1), (a, y0, z1)])
            # reveal (0.35 m deep) and frame
            for (p, q) in (((a, ws), (a, wh)), ((b, wh), (b, ws))):
                m.quad([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y0 + 0.35, q[1]), (p[0], y0 + 0.35, p[1])])
            m.quad([(a, y0, wh), (a, y0 + 0.35, wh), (b, y0 + 0.35, wh), (b, y0, wh)])
            tr.box((bx, y0 - 0.12, ws - 0.06), (WIN_W + 0.3, 0.3, 0.12))          # sill
            tr.box((bx, y0 - 0.05, wh + 0.18), (WIN_W + 0.4, 0.12, 0.3))          # lintel
            # rooms behind the acting bays are open (real interiors); the rest get a glass card
            key = (round(bx, 2), fi)
            if key in ACTING:
                continue
            on = DL.h(bx, fi, 3.3) < 0.35
            (lit if on else glass).quad([(a, y0 + 0.36, ws), (b, y0 + 0.36, ws), (b, y0 + 0.36, wh), (a, y0 + 0.36, wh)])
        tr.box(((x0 + x1) / 2, y0 - 0.15, z1 - 0.1), (x1 - x0, 0.3, 0.22))       # string course
    # ends, back, roof (mansard with dormers)
    top = 23.0
    m.quad([(x1, y0, 0), (x1, y1, 0), (x1, y1, top), (x1, y0, top)])
    m.quad([(x0, y1, 0), (x0, y0, 0), (x0, y0, top), (x0, y1, top)])
    m.quad([(x1, y1, 0), (x0, y1, 0), (x0, y1, top), (x1, y1, top)])
    m.build('herblock_front', '#A08C96', 'herblock')
    tr.box(((x0 + x1) / 2, y0 - 0.35, top + 0.2), (x1 - x0 + 0.8, 0.9, 0.5))          # cornice
    tr.build('herblock_trim', '#D4C4C0', 'herblock')
    rf = MB()
    s = 2.6
    rf.poly([(x0, y0, top), (x1, y0, top), (x1 - s, y0 + s, top + 4.6), (x0 + s, y0 + s, top + 4.6),
             (x1, y1, top), (x0, y1, top), (x0 + s, y1 - s, top + 4.6), (x1 - s, y1 - s, top + 4.6)],
            [[0, 1, 2, 3], [4, 5, 6, 7], [1, 4, 7, 2], [5, 0, 3, 6], [3, 2, 7, 6]])
    for bx in HER_BAYS[1:-1:2]:
        rf.box((bx, y0 + 1.6, top + 2.2), (1.6, 1.4, 2.2))
    for k, bx in enumerate(HER_BAYS[::4]):                                        # skylights where tokens land (KF10)
        rf.box((bx + 1.7, y0 + 4.0, top + 4.7), (1.4, 1.0, 0.25))
    rf.build('herblock_roof', PAL['slate'], 'herblock')
    glass.build('herblock_glass', PAL['win_dark'], 'herblock')
    lit.build('herblock_lit', PAL['win_lit'], 'herblock')


# acting bays (bay x, floor index): layout.md L-D3
ACTING = {(0.0, 6): 'her', (-3.4, 6): 'grandfather', (0.0, 5): 'family', (-3.4, 5): 'family2'}


def room(bx, fz, wall, floor_c, name, depth=ROOM_D, width=None, lit=True):
    """an interior behind bay bx at floor fz: floor, ceiling, side and back walls (box open to the front)"""
    width = width or BAY - 0.3
    y0 = HER_FACE + 0.35
    y1 = HER_FACE + depth
    a, b = bx - width / 2, bx + width / 2
    m = MB()
    z1 = fz + 2.95
    m.quad([(a, y0, fz), (b, y0, fz), (b, y1, fz), (a, y1, fz)])                   # floor
    m.build(name + '_floor', floor_c, 'rooms')
    w = MB()
    w.quad([(a, y1, fz), (b, y1, fz), (b, y1, z1), (a, y1, z1)])                   # back wall
    w.quad([(a, y0, fz), (a, y1, fz), (a, y1, z1), (a, y0, z1)])
    w.quad([(b, y1, fz), (b, y0, fz), (b, y0, z1), (b, y1, z1)])
    w.quad([(a, y1, z1), (b, y1, z1), (b, y0, z1), (a, y0, z1)])                   # ceiling
    w.build(name + '_walls', wall, 'rooms')
    return (a, b, y0, y1, fz)


def her_rooms():
    """the rooms behind the acting bays, dressed with the props the acting needs (desk, lamp, shelves, picture)"""
    out = {}
    fz = FLOORS[6]
    out['her'] = room(0.0, fz, '#C8A890', '#7A5A4A', 'room_her')
    out['grandfather'] = room(-3.4, fz, '#B89A80', '#6A4A3E', 'room_gf')
    out['family'] = room(-1.7, FLOORS[5], '#C8B090', '#7A5E48', 'room_fam', width=2 * BAY - 0.3)
    p = MB()
    # her room: desk under the window (user faces the window, +y behind her is the room), lamp, shelf, picture
    p.box((0.35, HER_FACE + 1.45, fz + 0.71), (1.2, 0.62, 0.04))
    for dx in (-0.22, 0.92):
        p.box((dx, HER_FACE + 1.45, fz + 0.35), (0.05, 0.55, 0.7))
    p.box((-1.15, HER_FACE + 4.7, fz + 1.2), (0.9, 0.3, 2.4))                  # shelf on the back wall
    p.box((0.9, HER_FACE + 4.95, fz + 1.7), (0.7, 0.03, 0.5))                  # picture
    p.cyl((0.85, HER_FACE + 1.55, fz + 0.73), (0.85, HER_FACE + 1.55, fz + 1.15), 0.02, n=6)
    p.sphere((0.85, HER_FACE + 1.55, fz + 1.2), (0.12, 0.12, 0.09), seg=10, rings=6)
    p.box((0.2, HER_FACE + 2.15, fz + 0.24), (0.44, 0.42, 0.48))               # her chair seat block
    # grandfather: armchair by the window, side table and standing lamp, the desk with the long letter
    p.box((-3.95, HER_FACE + 2.05, fz + 0.22), (0.8, 0.8, 0.44), rz=30)     # armchair (he sits facing south-east)
    p.box((-4.15, HER_FACE + 2.4, fz + 0.7), (0.8, 0.18, 0.9), rz=30)
    p.box((-2.75, HER_FACE + 1.9, fz + 0.3), (0.45, 0.45, 0.6))               # side table
    p.cyl((-2.7, HER_FACE + 2.7, fz), (-2.7, HER_FACE + 2.7, fz + 1.55), 0.02, n=6)   # standing lamp
    p.sphere((-2.7, HER_FACE + 2.7, fz + 1.62), (0.2, 0.2, 0.16), seg=10, rings=6)
    p.box((-4.6, HER_FACE + 4.75, fz + 1.0), (1.2, 0.35, 2.0))                 # dresser
    # family: table across the room (they sit round it; seen from the south, 3/4)
    fzf = FLOORS[5]
    p.box((-1.6, HER_FACE + 2.4, fzf + 0.74), (1.8, 0.9, 0.05))
    for dx in (-0.8, 0.8):
        for dy in (-0.35, 0.35):
            p.box((-1.6 + dx, HER_FACE + 2.4 + dy, fzf + 0.36), (0.05, 0.05, 0.72))
    p.cyl((-1.6, HER_FACE + 2.4, fzf + 2.95), (-1.6, HER_FACE + 2.4, fzf + 1.7), 0.01, n=4)   # pendant cord
    p.sphere((-1.6, HER_FACE + 2.4, fzf + 1.62), (0.22, 0.22, 0.14), seg=10, rings=6)
    p.build('room_props', '#8A6A58', 'rooms')
    # the neighbour's balcony (bay -3.4): slab + railing in front of the facade
    b = MB()
    # the grandfather's balcony runs from his bay east past the pier (x -4.6 .. -1.0): the neighbour (his daughter) steps
    # out of his window and stands at its east end, 1.9 m from her window (layout.md L-D3)
    x0b, x1b = -4.6, -1.0
    b.box(((x0b + x1b) / 2, HER_FACE - 0.55, fz - 0.08), (x1b - x0b, 1.1, 0.16))
    b.box(((x0b + x1b) / 2, HER_FACE - 1.08, fz + 1.0), (x1b - x0b, 0.05, 0.05))
    k = 0
    while x0b + 0.1 + k * 0.19 < x1b:
        b.box((x0b + 0.1 + k * 0.19, HER_FACE - 1.08, fz + 0.5), (0.02, 0.02, 1.0))
        k += 1
    for xx in (x0b, x1b):
        b.box((xx, HER_FACE - 0.55, fz + 1.0), (0.05, 1.1, 0.05))
    b.build('balcony', '#3A3446', 'rooms')
    return out


# ------------------------------------------------------------------ the 2017 house and office (Act 3)
HOUSE = dict(x0=-1363.0, x1=-1337.0, y0=-8.0, y1=8.0, h=14.2)
HWIN_X = [-1360.4, -1355.1, -1351.5, -1346.2, -1341.2]
HFLOORS = [(3.5, 4.4, 5.9), (7.0, 7.9, 9.4), (10.5, 11.3, 12.8)]
OFFICE = dict(x0=-1358.0, x1=-1349.5, y0=-8.0, y1=-0.9, z0=7.0, z1=9.9)


def house():
    x0, x1, y0, y1, hh = HOUSE['x0'], HOUSE['x1'], HOUSE['y0'], HOUSE['y1'], HOUSE['h']
    m, tr, glass, lit = MB(), MB(), MB(), MB()
    # front (y0) with openings; office windows (x -1355.1, -1351.5 on floor 7.0) open into the room
    zs = [0.0, 3.5, 7.0, 10.5, hh]
    for fi in range(4):
        z0, z1 = zs[fi], zs[fi + 1]
        xs = [x0]
        if fi == 0:
            m.quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
            continue
        _, sill, head = HFLOORS[fi - 1]
        last = x0
        for x in HWIN_X:
            a, b = x - 0.6, x + 0.6
            m.quad([(last, y0, z0), (a, y0, z0), (a, y0, z1), (last, y0, z1)])
            m.quad([(a, y0, z0), (b, y0, z0), (b, y0, sill), (a, y0, sill)])
            m.quad([(a, y0, head), (b, y0, head), (b, y0, z1), (a, y0, z1)])
            last = b
            tr.box((x, y0 - 0.12, sill - 0.05), (1.6, 0.3, 0.1))
            for s in (-1, 1):
                tr.box((x + s * 1.0, y0 - 0.05, (sill + head) / 2), (0.6, 0.05, head - sill + 0.1))
            office = fi == 2 and x in (-1355.1, -1351.5)
            if not office:
                (lit if DL.h(x, fi, 5.5) > 0.6 else glass).quad([(a, y0 + 0.25, sill), (b, y0 + 0.25, sill), (b, y0 + 0.25, head), (a, y0 + 0.25, head)])
            else:
                for (p, q) in (((a, sill), (a, head)), ((b, head), (b, sill))):
                    m.quad([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y0 + 0.3, q[1]), (p[0], y0 + 0.3, p[1])])
        m.quad([(last, y0, z0), (x1, y0, z0), (x1, y0, z1), (last, y0, z1)])
    m.quad([(x1, y0, 0), (x1, y1, 0), (x1, y1, hh), (x1, y0, hh)])
    m.quad([(x0, y1, 0), (x0, y0, 0), (x0, y0, hh), (x0, y1, hh)])
    m.build('house_front', '#C8986A', 'house')                         # ochre plaster: the one warm front on the lane
    tr.box(((x0 + x1) / 2, y0 - 0.25, hh - 0.35), (x1 - x0 + 0.5, 0.6, 0.7))
    tr.box(((x0 + x1) / 2, y0 - 0.12, 0.55), (x1 - x0 + 0.2, 0.4, 1.1))
    tr.box((-1348.0, y0 - 0.05, 1.3), (1.3, 0.12, 2.6))                 # door
    tr.build('house_trim', '#5A6478', 'house')
    rf = MB()
    rf.poly([(x0, y0, hh), (x1, y0, hh), (x1 - 3, y0 + 5, hh + 4), (x0 + 3, y0 + 5, hh + 4),
             (x1, y1, hh), (x0, y1, hh), (x0 + 3, y1 - 5, hh + 4), (x1 - 3, y1 - 5, hh + 4)],
            [[0, 1, 2, 3], [4, 5, 6, 7], [1, 4, 7, 2], [5, 0, 3, 6], [3, 2, 7, 6]])
    rf.build('house_roof', '#5E4650', 'house')
    glass.build('house_glass', PAL['win_dark'], 'house')
    lit.build('house_lit', PAL['win_lit'], 'house')
    # bikes at the door (two frames)
    bk = MB()
    for i, bx in enumerate((-1344.2, -1343.3)):
        for wx in (-0.5, 0.5):
            bk.cyl((bx + wx, y0 - 0.6 - 0.2 * i, 0.36), (bx + wx, y0 - 0.63 - 0.2 * i, 0.36), 0.34, n=14)
        bk.box((bx, y0 - 0.6 - 0.2 * i, 0.72), (1.0, 0.04, 0.04))
    bk.build('bikes', '#2A2636', 'house')
    # the office interior
    o = OFFICE
    r = MB()
    r.quad([(o['x0'], o['y0'], o['z0']), (o['x1'], o['y0'], o['z0']), (o['x1'], o['y1'], o['z0']), (o['x0'], o['y1'], o['z0'])])
    r.build('office_floor', '#6A5044', 'office')
    w = MB()
    w.quad([(o['x0'], o['y1'], o['z0']), (o['x1'], o['y1'], o['z0']), (o['x1'], o['y1'], o['z1']), (o['x0'], o['y1'], o['z1'])])
    w.quad([(o['x0'], o['y0'], o['z0']), (o['x0'], o['y1'], o['z0']), (o['x0'], o['y1'], o['z1']), (o['x0'], o['y0'], o['z1'])])
    w.quad([(o['x1'], o['y1'], o['z0']), (o['x1'], o['y0'], o['z0']), (o['x1'], o['y0'], o['z1']), (o['x1'], o['y1'], o['z1'])])
    w.quad([(o['x0'], o['y1'], o['z1']), (o['x1'], o['y1'], o['z1']), (o['x1'], o['y0'], o['z1']), (o['x0'], o['y0'], o['z1'])])
    w.build('office_walls', '#C0AC94', 'office')
    # board on the back (north) wall, big table in the middle, the reader's desk under the east office window
    bd = MB()
    bd.box((-1354.6, o['y1'] - 0.03, 8.55), (3.6, 0.04, 1.5))
    bd.build('board', '#F2EEE6', 'office')
    bf = MB()
    bf.box((-1354.6, o['y1'] - 0.05, 8.55), (3.7, 0.06, 1.6))
    bf.box((-1354.6, o['y1'] - 0.12, 7.78), (3.6, 0.12, 0.04))         # marker tray
    bf.build('board_frame', '#7A7E8A', 'office')
    fu = MB()
    fu.box((-1355.0, -4.2, 7.74), (2.6, 1.1, 0.05))                    # team table
    for dx in (-1.2, 1.2):
        for dy in (-0.45, 0.45):
            fu.box((-1355.0 + dx, -4.2 + dy, 7.36), (0.05, 0.05, 0.72))
    fu.box((-1351.4, -7.15, 7.73), (1.3, 0.6, 0.04))                   # the reader's desk under the window
    fu.box((-1357.6, -3.0, 8.0), (0.5, 2.6, 2.0))                      # bookshelf (west wall)
    fu.box((-1352.0, -1.2, 7.9), (1.4, 0.5, 1.8))                      # printer cabinet
    fu.build('office_furniture', '#7A5A46', 'office')
    bk2 = MB()
    for i in range(4):                                                  # dictionaries on the table (the old way)
        bk2.box((-1356.0 + 0.45 * i, -4.1, 7.82), (0.32, 0.24, 0.1), rz=8 * i)
    bk2.build('dictionaries', '#8E3E3E', 'office')
    lp = MB()
    lp.cyl((-1350.9, -7.3, 7.75), (-1350.9, -7.3, 8.25), 0.015, n=6)
    lp.sphere((-1350.9, -7.3, 8.3), (0.1, 0.1, 0.07), seg=10, rings=6)
    lp.build('desk_lamp', '#FFD08A', 'office')
    return o


# ------------------------------------------------------------------ station, pylons, harbour, headland, lighthouse
ST = dict(hall=((-55.0, -806.0), (130.0, 58.0, 34.0)), boiler=((-128.0, -806.0), (34.0, 52.0, 52.0)),
          stacks=[(-152.0, -796.0), (-152.0, -818.0)], stack_h=140.0)
FEED = [(-24.0, -750.0), (-24.0, -660.0), (-24.0, -570.0), (-24.0, -482.0)]


def station():
    m = MB()
    (hx, hy), (hl, hw, hh) = ST['hall']
    m.box((hx, hy, hh / 2), (hl, hw, hh))
    m.box((hx, hy, hh + 3.0), (hl * 0.92, hw * 0.35, 6.0))
    (bx, by), (bl, bw, bh) = ST['boiler']
    m.box((bx, by, bh / 2), (bl, bw, bh))
    for k in range(10):
        x = hx - hl / 2 + (k + 0.5) * hl / 10
        m.box((x - hl / 20, hy - hw / 2 - 0.8, hh / 2), (1.6, 1.6, hh))
    m.box((40.0, -770.0, 9.0), (90.0, 3.0, 2.2), rz=30)
    for k in range(4):
        m.box((-30.0 + 9 * k, -752.0, 3.0), (4.0, 3.0, 6.0))
    m.build('station', '#6E6078', 'station')
    s = MB()
    for (sx, sy) in ST['stacks']:
        s.cyl((sx, sy, 0), (sx, sy, ST['stack_h']), 5.2, 3.2, n=16)
    s.build('stacks', '#8A7A88', 'station')
    wl = MB()
    for k in range(10):
        x = hx - hl / 2 + (k + 0.5) * hl / 10
        for zz in (8.0, 17.0, 26.0):
            if DL.h(k, zz, 2.2) < 0.75:
                wl.quad([(x - 2.6, hy - hw / 2 - 0.3, zz - 3.2), (x + 2.6, hy - hw / 2 - 0.3, zz - 3.2), (x + 2.6, hy - hw / 2 - 0.3, zz + 3.2), (x - 2.6, hy - hw / 2 - 0.3, zz + 3.2)])
    wl.build('station_win', PAL['win_lit'], 'station')
    st = MB()
    wd = np.array([0.94, 0.34, 0.0])
    for si, (sx, sy) in enumerate(ST['stacks']):
        top = np.array([sx, sy, ST['stack_h']])
        for kk in range(9):
            cc = top + np.array([0, 0, 10.0 + 14.0 * kk + 1.2 * kk * kk]) + wd * (6.0 * kk ** 1.6)
            rad = 5.5 + 4.2 * kk ** 0.95
            st.sphere(cc, (rad * 1.15, rad, rad * 0.8), seg=12, rings=7)
    st.build('steam', '#D8CCD4', 'station', smooth=True)
    py = MB()
    tops = []
    for (x, y) in FEED:
        py.box((x, y, 14.0), (1.4, 1.4, 28.0))
        py.box((x, y, 26.0), (9.0, 0.6, 0.6))
        tops.append((x, y, 26.0))
    # the two inland lines (geo.PYLONS) to the substations on the city's south edge
    for line in G.PYLONS:
        for (x, y) in line:
            py.box((x, y, 16.0), (1.6, 1.6, 32.0))
            py.box((x, y, 30.0), (10.0, 0.7, 0.7))
    py.build('pylons', '#4A4458', 'station')
    return tops


def wires(paths, name, color, r=0.35, coll='station'):
    m = MB()
    for P in paths:
        P = np.array(P, float)
        for a, b in zip(P[:-1], P[1:]):
            # a catenary-ish sag in 6 pieces
            for k in range(6):
                u0, u1 = k / 6, (k + 1) / 6
                p0 = a + (b - a) * u0 - [0, 0, 4 * 3.0 * u0 * (1 - u0)]
                p1 = a + (b - a) * u1 - [0, 0, 4 * 3.0 * u1 * (1 - u1)]
                m.cyl(p0, p1, r, n=5)
    return m.build(name, color, coll)


def harbour():
    cols = ['#B85A4A', '#4E6E8E', '#C88E4E', '#5E8A6A', '#8A5E7E', '#D0B070']
    groups = {c: MB() for c in cols}
    for row in range(6):
        for bay in range(9):
            hgt = 1 + int(DL.h(row, bay, 1.7) * 3.0)
            for t in range(hgt):
                c = cols[(row * 2 + bay + t) % len(cols)]
                groups[c].box((-250.0 + bay * 13.5, -300.0 + row * 3.2, 1.3 + t * 2.6 + 3.0), (12.2, 2.45, 2.55))
    for c, g in groups.items():
        g.build('cont_' + c[1:], c, 'harbour')
    cx, cy = 22.0, -260.0
    cr = MB()
    for (dx, dy) in ((-9, -8), (9, -8), (-9, 8), (9, 8)):
        cr.box((cx + dx, cy + dy, 25.0), (1.6, 1.6, 44.0))
    cr.box((cx, cy - 8, 48.0), (20.0, 2.0, 2.6))
    cr.box((cx, cy + 8, 48.0), (20.0, 2.0, 2.6))
    cr.box((cx + 22.0, cy, 52.0), (70.0, 2.2, 3.0))
    cr.box((cx - 14.0, cy, 56.0), (12.0, 6.0, 6.0))
    cr.build('crane', '#E8C870', 'harbour')
    sh = MB()
    sh.box((62.0, -250.0, 4.0), (24.0, 150.0, 9.0))
    sh.box((62.0, -312.0, 15.0), (20.0, 14.0, 14.0))
    sh.build('ship', '#3E3E58', 'harbour')
    x0, x1, y0, y1, ph = G.PORT_OFFICE
    po = MB()
    po.box(((x0 + x1) / 2, (y0 + y1) / 2, ph / 2), (x1 - x0, y1 - y0, ph))
    po.build('portoffice', '#8E7A86', 'harbour')
    sc = MB()
    sc.quad([(x1 + 0.05, y0 + 9.0, 9.0), (x1 + 0.05, y0 + 15.0, 9.0), (x1 + 0.05, y0 + 15.0, 13.0), (x1 + 0.05, y0 + 9.0, 13.0)])
    sc.build('po_screen', '#BFE0F0', 'harbour')
    hd = MB()
    hcx, hcy, rx, ry, hh = G.HEADLAND
    nr, ns = 8, 32
    V = []
    for i in range(nr + 1):
        t = i / nr
        for j in range(ns):
            a = 2 * math.pi * j / ns
            w = 1.0 + 0.10 * math.sin(3 * a + 1.0) + 0.06 * math.sin(7 * a)
            V.append((hcx + rx * w * math.cos(a) * (1.0 - 0.75 * t), hcy + ry * w * math.sin(a) * (1.0 - 0.75 * t), -2.0 + hh * min(1.0, 1.25 * math.sin(math.pi / 2 * t))))
    F = [[i * ns + j, i * ns + (j + 1) % ns, (i + 1) * ns + (j + 1) % ns, (i + 1) * ns + j] for i in range(nr) for j in range(ns)]
    hd.poly(V, F)
    hd.build('headland', '#5A5060', 'harbour', smooth=True)
    lh = MB()
    lx, ly = G.HEAD_LIGHT
    lh.cyl((lx, ly, 20.0), (lx, ly, 46.0), 2.6, 2.1, n=12)
    lh.build('lighthouse', '#E8DCD8', 'harbour')
    return dict(crane=(cx, cy))


# ------------------------------------------------------------------ region (Acts 2 climb and the industrial/cognitive beat)
def region():
    """terrain from dlayout.terrain on a 1 km grid out to 60 km (coarse: it is seen from 2.6-20 km), town clusters as
    blocks of boxes sized by rank (dlayout.towns), their electric web (dlayout.roads) as ribbons"""
    xs = np.arange(-70000.0, 40001.0, 1000.0)
    ys = np.arange(-60000.0, 60001.0, 1000.0)
    X, Y = np.meshgrid(xs, ys)
    Z = DL.terrain(X, Y)
    sea = DL.is_sea(X, Y)
    Z = np.where(sea, -1.0, Z)
    # keep our city's plate flat (the city mesh sits at z 0)
    near = (np.abs(X + 1300) < 2600) & (np.abs(Y) < 2200)
    Z = np.where(near & ~sea, 0.0, Z)
    # blend to 0 around the city so the plate meets the terrain
    dd = np.maximum(np.abs(X + 1300) - 2600, np.abs(Y) - 2200)
    Z = np.where(~sea & (dd > 0) & (dd < 4000), Z * np.clip(dd / 4000, 0, 1), Z)
    Z = np.where(~sea, Z - 0.4, Z)           # a hair under the land plate near the city
    ny, nx = X.shape
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    F = []
    S = sea.ravel()
    for i in range(ny - 1):
        for j in range(nx - 1):
            a = i * nx + j
            if S[a] and S[a + 1] and S[a + nx] and S[a + nx + 1]:
                continue
            F.append([a, a + 1, a + nx + 1, a + nx])
    mesh('terrain', V, F, '#5A566A', 'region', smooth=True)
    T = DL.towns()
    tb, tl = MB(), MB()
    for k, (x, y, s) in enumerate(T[1:]):
        if abs(x + 1300) < 4000 and abs(y) < 3000:
            continue
        n = int(6 + 30 * s)
        R = 300 + 1600 * s
        z0 = float(DL.terrain(x, y))
        for i in range(n):
            a = i * 2.39996
            r = R * math.sqrt((i + 0.5) / n)
            bx, by = x + r * math.cos(a), y + r * math.sin(a)
            hh = 20 + 60 * s * (1 - r / R)
            tb.box((bx, by, z0 + hh / 2), (120 + 160 * s, 120 + 160 * s, hh))
    tb.build('towns', '#7A6E86', 'region')
    return T
