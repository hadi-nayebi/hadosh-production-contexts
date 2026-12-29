"""Visual directions: the one layout all three directions render (pure numpy, no Blender).

Same geography as the key frames (05-keyframes/scripts/geo.py: x east, y north, metres; river mouth at the origin,
sea east of the quay x = 40; her block's south face y = 55, her window centre x = 0, floor 19.75). What is new here is
only what the directions need and the key frames lacked:
  city()     perimeter blocks that follow the river, lots of designed widths and heights per district, roofs by
             district (old town gables, mid-city mansards, new town flat with parapets), the towers, spire and dome;
             returned as a list of building records, so each direction draws them its own way.
  cloud()    the ONE hero cloud as a designed head hierarchy (stated masses, golden-angle children on exposed caps).
  figure()   a person as sphere chains along a posed skeleton (head, profile, hair, limbs, phone): an SDF union gives
             one smooth body; each direction shades it.
  region()   the region for KF20: terrain height, the coast with its bays, three rivers, towns placed by a design rule
             (on rivers and the coast, sized by rank), roads (minimum spanning tree + one ring), and the light points of
             electric light (town cores, streets, road ribbons).
Every variation comes from the fixed hash h(); nothing calls a random generator.
"""
import math
import sys
import numpy as np

sys.path.insert(0, '/home/claude/q4/wt/studio/05-keyframes/scripts')
import geo as G  # noqa: E402  (the key frames' geography: river, her block, landmarks)


def h(*k):
    v = 0.0
    for i, x in enumerate(k):
        v += x * (12.9898, 78.233, 37.719, 19.173, 53.47)[i % 5]
    v = math.sin(v) * 43758.5453
    return v - math.floor(v)


def hn(a, b, k=0.0):
    v = np.sin(a * 12.9898 + b * 78.233 + k * 37.719) * 43758.5453
    return v - np.floor(v)


STOREY = 3.2


# ------------------------------------------------------------------ city
def district(x):
    if x > G.NEW_TOWN[0]:
        return 'new'
    if x > G.MID_CITY[0]:
        return 'mid'
    return 'old'


def city(xmin=-2600.0, xmax=28.0, emax=1300.0, skip_her=True):
    """list of dicts: x0 x1 y0 y1 h roof ('flat'|'gable'|'mansard'|'tower') pal (0..4) dist side row; landmarks separate"""
    B = []
    for side in (1, -1):
        e = 0.0
        row = 0
        while e < emax:
            depth = 44.0 if row else 40.0
            x = xmin
            bi = 0
            while x < xmax:
                L = 62.0 + 34.0 * h(row, bi, side)        # block length along the river
                x1b = min(x + L, xmax)
                # squares / parks: the meadows on the south bank (open ground), one square per district
                yc = G.bank_line((x + x1b) / 2, side) + side * (e + depth / 2)
                park = (side < 0 and G.MEADOWS[0] < x < G.MEADOWS[1] and e < 330) or \
                       (abs(x + 860) < 50 and abs(yc - 200) < 60) or (abs(x + 1640) < 45 and abs(yc - 150) < 50)
                bridge = any(abs((x + x1b) / 2 - bx) < 30 for bx in G.BRIDGES) and row == 0
                if not park and not bridge and x1b - x > 14:
                    for sub in (0, 1):
                        e0 = e + sub * depth / 2
                        e1 = e0 + depth / 2 - (1.5 if sub == 0 else 0.0)
                        xl = x
                        li = 0
                        while xl < x1b - 6:
                            d = district(xl)
                            wl = (9.0 + 9.0 * h(bi, li, row, sub, side)) if d == 'old' else (14.0 + 14.0 * h(bi, li, row, sub, side))
                            xr = min(xl + wl, x1b)
                            if x1b - xr < 7:
                                xr = x1b
                            xc = (xl + xr) / 2
                            ya = G.bank_line(xc, side) + side * e0
                            yb = G.bank_line(xc, side) + side * e1
                            y0, y1 = min(ya, yb), max(ya, yb)
                            if skip_her and side > 0 and row == 0 and xr > G.BLOCK[0] - 1 and xl < G.BLOCK[1] + 1:
                                xl = xr; li += 1; continue
                            if xr > G.QUAY_X - 12:
                                xl = xr; li += 1; continue
                            hv = h(xl * 0.37, row, sub, side * 3.1)
                            if d == 'new':
                                st = 5 + int(hv * 4)
                            elif d == 'mid':
                                st = 4 + int(hv * 4)
                            else:
                                st = 3 + int(hv * 3)
                            if row == 0 and sub == 0:
                                st += 1                       # the river front stands a storey taller (a skyline edge)
                            rh = h(li, bi, side, 7.7)
                            roof = 'flat'
                            if d == 'old':
                                roof = 'gable' if rh < 0.8 else 'flat'
                            elif d == 'mid':
                                roof = 'mansard' if rh < 0.45 else ('gable' if rh < 0.6 else 'flat')
                            elif rh < 0.15:
                                roof = 'mansard'
                            B.append(dict(x0=xl, x1=xr, y0=y0, y1=y1, h=st * STOREY + 0.6, roof=roof,
                                          pal=int(h(xl, side, row, 2.2) * 5), dist=d, side=side, row=row,
                                          face=side * -1, st=st))
                            xl = xr
                            li += 1
                x = x1b + 12.0                                  # cross street
                bi += 1
            e += depth + (14.0 if row == 0 else 12.0)
            row += 1
    return B


def her_block():
    x0, x1, y0, y1, hp = G.BLOCK
    return dict(x0=x0, x1=x1, y0=y0, y1=y1, h=hp, roof='mansard', pal=1, dist='new', side=1, row=0, face=-1, st=7)


def towers():
    out = []
    for (x, y, hh, hw) in G.TOWERS:
        out.append(dict(x0=x - hw, x1=x + hw, y0=y - hw * 0.8, y1=y + hw * 0.8, h=hh, roof='tower', pal=4, dist='new',
                        side=1 if y > 0 else -1, row=9, face=-1, st=int(hh / STOREY)))
    return out


def building_mesh(b, bevel=0.0):
    """a building as one closed mesh: box + roof. Returns V (n,3), F (list of quads/tris), face kind list
    ('wall_s','wall_n','wall_e','wall_w','roof','ridge')"""
    x0, x1, y0, y1, hh = b['x0'], b['x1'], b['y0'], b['y1'], b['h']
    V, F, K = [], [], []

    def add(vs, kind):
        i = len(V)
        V.extend(vs)
        F.append(list(range(i, i + len(vs))))
        K.append(kind)
    roof = b['roof']
    eave = hh if roof in ('flat', 'tower') else hh - (0.0 if roof == 'gable' else STOREY)
    add([(x0, y0, 0), (x1, y0, 0), (x1, y0, eave), (x0, y0, eave)], 'wall_s')
    add([(x1, y1, 0), (x0, y1, 0), (x0, y1, eave), (x1, y1, eave)], 'wall_n')
    add([(x1, y0, 0), (x1, y1, 0), (x1, y1, eave), (x1, y0, eave)], 'wall_e')
    add([(x0, y1, 0), (x0, y0, 0), (x0, y0, eave), (x0, y1, eave)], 'wall_w')
    if roof == 'flat':
        add([(x0, y0, eave), (x1, y0, eave), (x1, y1, eave), (x0, y1, eave)], 'roof')
    elif roof == 'tower':
        # a setback crown: the top 12 % steps in by 18 %
        zt = hh
        add([(x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)], 'roof')
        ix, iy = (x1 - x0) * 0.18, (y1 - y0) * 0.18
        c0, c1, d0, d1 = x0 + ix, x1 - ix, y0 + iy, y1 - iy
        zc = zt + hh * 0.09
        add([(c0, d0, zt), (c1, d0, zt), (c1, d0, zc), (c0, d0, zc)], 'wall_s')
        add([(c1, d1, zt), (c0, d1, zt), (c0, d1, zc), (c1, d1, zc)], 'wall_n')
        add([(c1, d0, zt), (c1, d1, zt), (c1, d1, zc), (c1, d0, zc)], 'wall_e')
        add([(c0, d1, zt), (c0, d0, zt), (c0, d0, zc), (c0, d1, zc)], 'wall_w')
        add([(c0, d0, zc), (c1, d0, zc), (c1, d1, zc), (c0, d1, zc)], 'roof')
    elif roof == 'gable':
        # ridge along the longer side, 40 degree pitch
        if (x1 - x0) >= (y1 - y0):
            rise = (y1 - y0) / 2 * 0.84
            ym = (y0 + y1) / 2
            add([(x0, y0, eave), (x1, y0, eave), (x1, ym, eave + rise), (x0, ym, eave + rise)], 'roof_s')
            add([(x1, y1, eave), (x0, y1, eave), (x0, ym, eave + rise), (x1, ym, eave + rise)], 'roof_n')
            add([(x1, y0, eave), (x1, y1, eave), (x1, ym, eave + rise)], 'wall_e')
            add([(x0, y1, eave), (x0, y0, eave), (x0, ym, eave + rise)], 'wall_w')
        else:
            rise = (x1 - x0) / 2 * 0.84
            xm = (x0 + x1) / 2
            add([(x1, y0, eave), (x1, y1, eave), (xm, y1, eave + rise), (xm, y0, eave + rise)], 'roof_e')
            add([(x0, y1, eave), (x0, y0, eave), (xm, y0, eave + rise), (xm, y1, eave + rise)], 'roof_w')
            add([(x0, y0, eave), (x1, y0, eave), (xm, y0, eave + rise)], 'wall_s')
            add([(x1, y1, eave), (x0, y1, eave), (xm, y1, eave + rise)], 'wall_n')
    else:  # mansard: one storey of steep slopes and a flat top
        s = min(2.2, (x1 - x0) * 0.2, (y1 - y0) * 0.2)
        zt = hh
        add([(x0, y0, eave), (x1, y0, eave), (x1 - s, y0 + s, zt), (x0 + s, y0 + s, zt)], 'roof_s')
        add([(x1, y1, eave), (x0, y1, eave), (x0 + s, y1 - s, zt), (x1 - s, y1 - s, zt)], 'roof_n')
        add([(x1, y0, eave), (x1, y1, eave), (x1 - s, y1 - s, zt), (x1 - s, y0 + s, zt)], 'roof_e')
        add([(x0, y1, eave), (x0, y0, eave), (x0 + s, y0 + s, zt), (x0 + s, y1 - s, zt)], 'roof_w')
        add([(x0 + s, y0 + s, zt), (x1 - s, y0 + s, zt), (x1 - s, y1 - s, zt), (x0 + s, y1 - s, zt)], 'roof')
    return V, F, K


def landmarks():
    """spire (old town church) and dome (mid-city market hall) as sphere/cone recipes: list of (kind, params)"""
    sx, sy = G.SPIRE
    dx, dy = G.DOME
    return dict(spire=(sx, sy), dome=(dx, dy))


def windows(b, faces=('wall_s', 'wall_e'), lit=0.16, pitch=3.4, seed=0.0):
    """window rectangles on a building's facades: list of (centre xyz, normal, width, height, lit 0/1, warmth 0..1).
    Lit windows come in clusters (a lit flat is two or three windows on one floor): hash on (building, floor, flat)."""
    out = []
    x0, x1, y0, y1 = b['x0'], b['x1'], b['y0'], b['y1']
    st = b['st']
    top = st if b['roof'] in ('flat', 'tower') else st - 1
    for f in faces:
        if f == 'wall_s':
            a0, a1, n, fix = x0, x1, (0, -1, 0), y0
        elif f == 'wall_n':
            a0, a1, n, fix = x0, x1, (0, 1, 0), y1
        elif f == 'wall_e':
            a0, a1, n, fix = y0, y1, (1, 0, 0), x1
        else:
            a0, a1, n, fix = y0, y1, (-1, 0, 0), x0
        L = a1 - a0
        nw = max(1, int((L - 1.4) / pitch))
        off = (L - (nw - 1) * pitch) / 2
        for fl in range(1, top):
            z = fl * STOREY + 1.55
            for k in range(nw):
                a = a0 + off + k * pitch
                flat = k // 3
                q = h(b['x0'] * 0.11 + b['y0'] * 0.07, fl, flat, seed + (1.0 if f == 'wall_e' else 0.0))
                on = 1 if q < lit else 0
                warm = h(b['x0'], fl, flat, 4.4)
                if f in ('wall_s', 'wall_n'):
                    c = (a, fix + n[1] * 0.05, z)
                else:
                    c = (fix + n[0] * 0.05, a, z)
                out.append((c, n, 1.35, 1.75, on, warm))
    return out


# ------------------------------------------------------------------ the hero cloud
def cloud(centre=(-2050.0, 1350.0), base=420.0, scale=1.0, gens=3):
    """designed cumulus: (n,5) x y z r level. Stated base masses (a broad foot, one tower to the west-of-centre
    crown); three generations of heads on each parent's exposed cap at golden angles (no random)."""
    cx, cy = centre
    s = scale
    # masses in local (along, across) metres; along = toward bearing 305 axis is irrelevant: the cloud is seen from
    # several sides, so the design is radial: crown slightly west, foot wide
    M = [(-80, 0, 300, 380), (380, 100, 250, 300), (-520, -40, 235, 290), (150, -320, 220, 260), (-200, 330, 220, 260),
         (650, -150, 185, 220), (-780, 200, 170, 200), (820, 220, 150, 180), (-950, -120, 140, 165),
         (-150, 40, 560, 300), (260, -40, 480, 250), (-480, 100, 450, 230), (-60, -60, 770, 220), (130, 120, 690, 180)]
    out = []
    for (a, b, z, r) in M:
        out.append((cx + a * s, cy + b * s, base + (z - 0) * s * 0.9 - r * s * 0.15, r * s, 0))
    # the foot: overlapping low masses on a hex lattice filling the footprint ellipse, so the base is one continuous
    # flat underside with rounded edges (no row of separate discs)
    ax, ay = 900.0, 470.0
    rf = 250.0
    for j in range(-9, 10):
        for i in range(-16, 17):
            fx = (i + 0.5 * (j % 2)) * rf * 0.62
            fy = j * rf * 0.54
            e = (fx / ax) ** 2 + (fy / ay) ** 2
            if e > 1.0:
                continue
            r = rf * (1.0 - 0.35 * e)
            out.append((cx + fx * s, cy + fy * s, base + r * s * 0.5, r * s, 0))
    ga = math.pi * (3 - math.sqrt(5))
    parents = list(out)
    for g in range(1, gens + 1):
        kids = []
        for pi_, (px, py, pz, pr, lv) in enumerate(parents):
            nk = (7, 9, 9)[g - 1]
            for k in range(nk):
                # points on the upper cap (polar angle 0..70 deg), golden spiral, phase by parent
                t = (k + 0.5) / nk
                pol = math.acos(1 - t * (1 - math.cos(math.radians(96 if g == 1 else 80))))
                az = k * ga + pi_ * 1.7 + g
                rr = pr * (0.50 - 0.06 * g + 0.10 * h(pi_, k, g))
                d = pr * 0.82
                x = px + d * math.sin(pol) * math.cos(az)
                y = py + d * math.sin(pol) * math.sin(az)
                z = pz + d * math.cos(pol)
                if z - rr < base + 25:
                    continue
                kids.append((x, y, z, rr, g))
        out += kids
        parents = [k for k in kids if k[3] > 38 * s]
    return np.array(out, float)


# ------------------------------------------------------------------ people
def _chain(a, b, ra, rb, step):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    n = max(2, int(L / step) + 1)
    t = np.linspace(0, 1, n)
    P = a[None] + (b - a)[None] * t[:, None]
    R = ra + (rb - ra) * t
    return np.concatenate([P, R[:, None]], axis=1)


def figure(kind='phone', height=1.66, facing=0.0, at=(0, 0, 0), part=False, mirror=False):
    """a standing adult as spheres (n,4) in world metres, built facing +x then turned by `facing` (deg, CCW) and moved
    to `at` (feet). kind 'phone': right hand at the right ear holding a phone, head turned slightly up, mouth open;
    'sit': seated at a desk, forearms forward (typing). Returns (body spheres, hair spheres, phone box (centre, size),
    mouth point, part labels if part)."""
    s = height / 1.66
    J = {}
    if kind == 'phone':
        J.update(pelvis=(0, 0, 0.95), chest=(0.02, 0, 1.30), neck=(0.035, 0, 1.47), head=(0.07, 0, 1.56),
                 hipL=(0, 0.09, 0.92), hipR=(0, -0.09, 0.92), kneeL=(0.03, 0.10, 0.50), kneeR=(-0.02, -0.09, 0.50),
                 ankL=(0.0, 0.11, 0.08), ankR=(-0.06, -0.10, 0.08),
                 shL=(0.03, 0.18, 1.36), shR=(0.03, -0.18, 1.36),
                 elL=(0.06, 0.24, 1.10), wrL=(0.20, 0.17, 1.02),          # left forearm across the waist (relaxed)
                 elR=(0.02, -0.33, 1.36), wrR=(0.07, -0.12, 1.51))        # right hand up at the ear, elbow out
    else:  # sit
        J.update(pelvis=(0, 0, 0.52), chest=(0.05, 0, 0.86), neck=(0.08, 0, 1.03), head=(0.12, 0, 1.13),
                 hipL=(0, 0.09, 0.50), hipR=(0, -0.09, 0.50), kneeL=(0.44, 0.10, 0.52), kneeR=(0.44, -0.10, 0.52),
                 ankL=(0.46, 0.10, 0.08), ankR=(0.46, -0.10, 0.08),
                 shL=(0.06, 0.18, 0.92), shR=(0.06, -0.18, 0.92),
                 elL=(0.20, 0.22, 0.70), wrL=(0.42, 0.12, 0.74), elR=(0.20, -0.22, 0.70), wrR=(0.42, -0.12, 0.74))
    S = []
    lab = []

    def add(arr, name):
        S.append(arr); lab.extend([name] * len(arr))
    st = 0.018
    add(_chain(J['pelvis'], J['chest'], 0.155, 0.165, st), 'torso')           # sweater torso
    add(_chain(J['chest'], J['neck'], 0.15, 0.055, st), 'torso')
    add(_chain(J['neck'], J['head'], 0.05, 0.05, st), 'skin')
    hx, hy, hz = J['head']
    add(np.array([[hx, hy, hz + 0.02, 0.105], [hx + 0.01, hy, hz - 0.03, 0.095]]), 'skin')      # cranium, jaw
    add(np.array([[hx + 0.095, hy, hz - 0.005, 0.022], [hx + 0.108, hy, hz - 0.018, 0.014]]), 'skin')  # nose
    add(np.array([[hx + 0.07, hy, hz - 0.085, 0.032]]), 'skin')                 # chin
    for sd in ('L', 'R'):
        add(_chain(J['sh' + sd], J['el' + sd], 0.052, 0.042, st), 'torso')       # sleeves
        add(_chain(J['el' + sd], J['wr' + sd], 0.040, 0.032, st), 'torso')
        add(np.array([list(J['wr' + sd]) + [0.042]]), 'skin')                     # hand
        add(_chain(J['hip' + sd], J['knee' + sd], 0.085, 0.060, st), 'legs')
        add(_chain(J['knee' + sd], J['ank' + sd], 0.058, 0.042, st), 'legs')
        ax, ay, az_ = J['ank' + sd]
        add(_chain((ax - 0.04, ay, 0.04), (ax + 0.16, ay, 0.035), 0.045, 0.04, st), 'shoes')
    add(_chain(J['shL'], J['shR'], 0.065, 0.065, st), 'torso')
    add(_chain(J['hipL'], J['hipR'], 0.11, 0.11, st), 'legs')
    body = np.concatenate(S)
    # hair: a cap over the cranium (back and top), a bun at the nape-top, a fringe line
    # hair: one cap over the back and top of the cranium (fringe line at the brow), a bun high at the back
    hair = [[hx - 0.012, hy, hz + 0.032, 0.112], [hx - 0.035, hy, hz + 0.005, 0.104], [hx - 0.03, hy, hz - 0.035, 0.092],
            [hx + 0.03, hy, hz + 0.065, 0.075], [hx - 0.112, hy, hz + 0.075, 0.056], [hx - 0.135, hy, hz + 0.09, 0.044]]
    hair = np.array(hair)
    phone = None
    mouth = (hx + 0.09, hy, hz - 0.05)
    if kind == 'phone':
        wx, wy, wz = J['wrR']
        phone = ((wx + 0.02, wy + 0.035, wz + 0.02), (0.012, 0.075, 0.15))
    # turn and move
    c, sn = math.cos(math.radians(facing)), math.sin(math.radians(facing))
    Rz = np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1]])

    def tf(A):
        A = np.array(A, float)
        if mirror:
            A[:, 1] *= -1
        P = (A[:, :3] * s) @ Rz.T + np.asarray(at, float)
        return np.concatenate([P, A[:, 3:4] * s], axis=1)
    body = tf(body)
    hair = tf(hair)
    mouth = tf(np.array([list(mouth) + [0]]))[0, :3]
    if phone is not None:
        phone = (tf(np.array([list(phone[0]) + [0]]))[0, :3], np.array(phone[1]) * s, facing)
    return (body, hair, phone, mouth, np.array(lab)) if part else (body, hair, phone, mouth)


# ------------------------------------------------------------------ the region (KF20)
R_EARTH = 6.371e6


def coast_x(y):
    """the coast line (x of the shore) as a function of y: our quay at y=0 is x=40; bays and points at three scales"""
    y = np.asarray(y, float)
    return (40.0 + 2600 * np.sin(y / 9000.0 + 0.3) * (1 - np.exp(-(y / 6000.0) ** 2)) + 1200 * np.sin(y / 3100.0 + 1.1)
            * (1 - np.exp(-(y / 2500.0) ** 2)) + 380 * np.sin(y / 900.0 + 2.0) * (1 - np.exp(-(y / 1200.0) ** 2)))


def bay(x, y):
    """the northern bay (as in geo): water between y 8 km (+22 deg wedge inland) and y 34 km, reaching about 17 km
    inland; true where the bay is"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    sy = 8000.0 + np.maximum(0, -x + 40) * math.tan(math.radians(22)) + 900 * np.sin(x / 5200.0)
    ny = 34000.0 + 3000 * np.sin(x / 9000.0) - np.maximum(0, -x - 4000) * 0.45
    inland = x > -17000 + 2500 * np.sin(y / 4000.0)
    return (y > sy) & (y < ny) & inland


def is_sea(x, y):
    return (np.asarray(x) > coast_x(y)) | bay(x, y)


RIVERS = [  # (mouth y, wander amplitude, wavelength): each flows from the west to the coast
    (0.0, 1800.0, 7000.0), (-31000.0, 2600.0, 9000.0), (-58000.0, 2000.0, 8000.0), (52000.0, 2400.0, 8500.0)]


def river_path(i, x):
    y0, A, L = RIVERS[i]
    x = np.asarray(x, float)
    t = np.clip(-x / 6000.0, 0, 1)
    return y0 + A * t * np.sin(x / L + i * 1.3) + 0.35 * A * t * np.sin(x / (L * 0.37) + i)


def terrain(x, y):
    """height (m) of the land: a coastal plain rising to hills 30-60 km inland; river valleys cut in"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    inland = np.clip(-x / 60000.0, 0, 1)
    z = 30 + 260 * inland ** 1.3
    z += 90 * inland * (np.sin(x / 7000.0 + y / 11000.0) * np.sin(y / 6500.0 - x / 15000.0))
    z += 35 * np.sin(x / 2300.0 + 1.0) * np.sin(y / 2900.0) * inland
    for i in range(len(RIVERS)):
        d = np.abs(y - river_path(i, x))
        z -= 60 * inland * np.exp(-(d / 2500.0) ** 2) + 18 * np.exp(-(d / 600.0) ** 2)
    return np.maximum(z, 2.0)


def towns():
    """town centres (x, y, size 0..1) by a design rule: the river mouths and the coast take the large towns; inland
    towns sit on the rivers every 9-14 km and on a 13 km lattice between them; the hash only jitters within cells."""
    T = [(-700.0, 200.0, 1.0)]                       # our city (the key frames' city), the largest
    for i, (y0, A, L) in enumerate(RIVERS[1:], 1):
        T.append((float(coast_x(y0)) - 1500, y0, 0.85))
        for k in range(1, 7):
            x = -9000.0 * k - 3000 * h(i, k)
            T.append((x, float(river_path(i, x)), 0.65 - 0.06 * k))
    for k in range(1, 7):
        x = -9000.0 * k - 2500 * h(0, k)
        T.append((x, float(river_path(0, x)), 0.7 - 0.07 * k))
    # coast towns between the mouths
    for yy in np.arange(-90000, 110000, 11000):
        if any(abs(yy - r[0]) < 5000 for r in RIVERS):
            continue
        xx = float(coast_x(yy)) - 900
        if not bay(xx, yy):
            T.append((xx, float(yy), 0.45 + 0.2 * h(yy, 3)))
    # bay shore towns
    for xx in np.arange(-15000, 0, 5000):
        sy = 8000.0 + max(0, -xx + 40) * math.tan(math.radians(22)) + 900 * math.sin(xx / 5200.0)
        T.append((float(xx), sy - 700, 0.5))
    # inland lattice
    for i in range(-9, 10):
        for j in range(1, 12):
            x = -13000.0 * j + 9500 * (h(i, j, 1) - 0.5)
            y = 13000.0 * i + 9500 * (h(i, j, 2) - 0.5)
            if is_sea(x, y) or any(np.hypot(x - t[0], y - t[1]) < 6000 for t in T):
                continue
            T.append((x, y, 0.12 + 0.42 * h(i, j, 3) ** 2.5))
    return [t for t in T if not is_sea(t[0], t[1]) or t[2] >= 1.0]


def roads(T):
    """minimum spanning tree over the towns plus each town's second-nearest link (a mesh, not a tree), as polylines
    with a gentle bend (towns sorted by index; no randomness)"""
    P = np.array([(t[0], t[1]) for t in T])
    n = len(P)
    D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
    inT = np.zeros(n, bool); inT[0] = True
    best = D[0].copy(); par = np.zeros(n, int)
    E = []
    for _ in range(n - 1):
        best[inT] = np.inf
        j = int(np.argmin(best))
        E.append((par[j], j)); inT[j] = True
        upd = D[j] < best
        best[upd] = D[j][upd]; par[upd] = j
    es = set(tuple(sorted(e)) for e in E)
    for i in range(n):
        o = np.argsort(D[i])
        for j in o[2:3]:
            if D[i, j] < 20000:
                es.add(tuple(sorted((i, int(j)))))
    lines = []
    for (a, b) in sorted(es):
        A, Bp = P[a], P[b]
        L = np.hypot(*(Bp - A))
        nseg = max(8, int(L / 300))
        t = np.linspace(0, 1, nseg)
        nrm = np.array([-(Bp - A)[1], (Bp - A)[0]]) / max(L, 1)
        bend = (h(a, b) - 0.5) * 0.12 * L
        pts = A[None] + (Bp - A)[None] * t[:, None] + nrm[None] * (bend * np.sin(np.pi * t))[:, None] \
            + nrm[None] * (0.015 * L * np.sin(t * np.pi * 5 + a))[:, None]
        lines.append((pts, min(T[a][2], T[b][2])))
    return lines


def value_noise(x, y, cell, k=0.0):
    x = np.asarray(x, float) / cell; y = np.asarray(y, float) / cell
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    a = hn(i, j, k); b = hn(i + 1, j, k); c = hn(i, j + 1, k); d = hn(i + 1, j + 1, k)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def region_lights(T, L, sea_mask=True):
    """electric light points: (n,2) xy, weight (n,) 0..1, kind (0 town, 1 road, 2 rural).
    A town is a dense core on its own street grid plus sprawl that runs out along the roads that leave it (bands that
    narrow with distance), its edge made ragged by a value-noise mask; villages are small cores; roads carry spaced
    lights; farms are faint points everywhere on land. Every choice is a fixed hash or a stated rule."""
    Ps, Ws, Ks = [], [], []
    P = np.array([(t[0], t[1]) for t in T])
    dirs = {i: [] for i in range(len(T))}
    for (pts, s_) in L:
        a, b = pts[0], pts[-1]
        ia = int(np.argmin(np.hypot(*(P - a).T))); ib = int(np.argmin(np.hypot(*(P - b).T)))
        da = pts[min(6, len(pts) - 1)] - a; db = pts[max(-7, -len(pts))] - b
        dirs[ia].append(math.atan2(da[1], da[0])); dirs[ib].append(math.atan2(db[1], db[0]))
    for i, (x, y, s) in enumerate(T):
        R = 350 + 2300 * s ** 1.2
        n = int(250 + 9000 * s ** 1.5)
        k = np.arange(n)
        u1 = hn(k, i, 1.0); u2 = hn(k, i, 2.0); u3 = hn(k, i, 3.0); u4 = hn(k, i, 4.0)
        core = u1 < 0.5
        # core: gaussian disc on the town's street grid
        rc = R * 0.42 * np.sqrt(-2 * np.log(np.maximum(u2, 1e-4))) * 0.7
        ac = u3 * 2 * math.pi
        cx_, cy_ = rc * np.cos(ac), rc * np.sin(ac)
        blk = 120 + 60 * h(i, 9); rot = h(i, 8) * math.pi / 2
        c_, s_ = math.cos(rot), math.sin(rot)
        uu, vv = c_ * cx_ + s_ * cy_, -s_ * cx_ + c_ * cy_
        snap_u = u4 < 0.5
        uu = np.where(snap_u, np.round(uu / blk) * blk, uu); vv = np.where(~snap_u, np.round(vv / blk) * blk, vv)
        cx_, cy_ = c_ * uu - s_ * vv, s_ * uu + c_ * vv
        # sprawl along the roads that leave the town
        ds = dirs[i] or [h(i, 1) * 6.28, h(i, 1) * 6.28 + 2.1, h(i, 1) * 6.28 + 4.2]
        di = np.array(ds)[(u3 * len(ds)).astype(int) % len(ds)]
        t = u2 ** 0.75
        along = R * (0.3 + 2.1 * t)
        lat = (u4 - 0.5) * 2 * R * 0.22 * (1 - 0.75 * t)
        sx_ = along * np.cos(di) - lat * np.sin(di); sy_ = along * np.sin(di) + lat * np.cos(di)
        X = x + np.where(core, cx_, sx_); Y = y + np.where(core, cy_, sy_)
        # ragged edge: value noise against distance from the centre
        rr = np.hypot(X - x, Y - y) / (R * 2.4)
        keep = value_noise(X, Y, 650.0, i) > 0.25 + 0.55 * rr
        if sea_mask:
            keep &= ~is_sea(X, Y)
        Ps.append(np.stack([X[keep], Y[keep]], 1))
        Ws.append(np.clip(1.0 - 0.75 * rr[keep], 0.2, 1.0) * (0.55 + 0.45 * s))
        Ks.append(np.zeros(keep.sum(), int))
    # villages: small cores on a jittered 5.5 km lattice away from the towns
    gx, gy = np.meshgrid(np.arange(-150000, 10000, 5500.0), np.arange(-110000, 150000, 5500.0))
    gx = gx.ravel() + 4200 * (hn(gx.ravel(), gy.ravel(), 7.0) - 0.5); gy = gy.ravel() + 4200 * (hn(gx, gy.ravel(), 8.0) - 0.5)
    for vi, (vx, vy) in enumerate(zip(gx, gy)):
        if is_sea(vx, vy) or np.min(np.hypot(*(P - (vx, vy)).T)) < 4000 or hn(vx, vy, 9.0) > 0.6:
            continue
        m = int(25 + 110 * hn(vx, vy, 10.0) ** 2)
        k = np.arange(m)
        r = 260 * np.sqrt(hn(k, vi, 11.0)) * (0.6 + 0.8 * hn(vx, vy, 12.0))
        a = hn(k, vi, 13.0) * 6.283
        Ps.append(np.stack([vx + r * np.cos(a), vy + r * np.sin(a) * 0.6], 1)); Ws.append(np.full(m, 0.35)); Ks.append(np.zeros(m, int))
    for (pts, s) in L:
        seg = np.hypot(*(pts[1:] - pts[:-1]).T)
        cum = np.concatenate([[0], np.cumsum(seg)])
        spacing = 160.0
        d = np.arange(0, cum[-1], spacing)
        X = np.interp(d, cum, pts[:, 0]); Y = np.interp(d, cum, pts[:, 1])
        keep = ~is_sea(X, Y) & (hn(X, Y, 5.0) < 0.75)
        Ps.append(np.stack([X[keep], Y[keep]], 1))
        Ws.append(np.full(keep.sum(), 0.2))
        Ks.append(np.ones(keep.sum(), int))
    gx, gy = np.meshgrid(np.arange(-160000, 20000, 900.0), np.arange(-120000, 160000, 900.0))
    gx = gx.ravel() + 700 * (hn(gx.ravel(), gy.ravel(), 1.0) - 0.5); gy = gy.ravel() + 700 * (hn(gx, gy.ravel(), 2.0) - 0.5)
    keep = (~is_sea(gx, gy)) & (hn(gx, gy, 3.0) < 0.45)
    Ps.append(np.stack([gx[keep], gy[keep]], 1)); Ws.append(0.08 + 0.1 * hn(gx[keep], gy[keep], 4.0)); Ks.append(np.full(keep.sum(), 2))
    return np.concatenate(Ps), np.concatenate(Ws), np.concatenate(Ks)


def curv(x, y, cx, cy):
    """earth curvature drop (m) at horizontal distance from the camera"""
    d2 = (np.asarray(x) - cx) ** 2 + (np.asarray(y) - cy) ** 2
    return d2 / (2 * R_EARTH)
