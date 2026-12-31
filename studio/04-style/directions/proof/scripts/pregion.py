"""Proof v3 region kit (review-proof-v2 KF20 fixes; shared by every region-scale key): organic towns, the power
stations as industrial forms with stacks and broken steam, camera-facing single strokes (power lines, rail), the
moonlit relief, tributary streams, and the region move's camera from the layout's own path.

Every placement is a stated rule or the fixed hash (dlayout's h/hn/value_noise); nothing calls a random generator.
"""
import math
import numpy as np
import pkit as K

D, L, A, B = K.D, K.L, K.A, K.B


# ------------------------------------------------------------------ organic towns (no square lattices)
def organic_town(i, x, y, s, dirs):
    """a town's lights (n,2) and weights (n,): streets, not a grid. Spokes leave the centre along the roads that leave
    the town (plus extra spokes evenly between them), each bending gently (a slow sine on its heading); two or three
    wobbling ring roads cross them; short lanes branch off the spokes in the core. Lights sit along every street,
    closer together in the core (60 m) than at the edge (150 m); the edge is ragged by value noise against radius,
    and the weight falls from the centre."""
    R = 350 + 2300 * s ** 1.2
    base = list(dirs) if dirs else []
    n_sp = 5 + int(7 * s)
    ph0 = L.h(i, 1.3) * 2 * math.pi
    angs = sorted([a % (2 * math.pi) for a in base] + [ph0 + 2 * math.pi * k / n_sp for k in range(n_sp)])
    angs = [a for k, a in enumerate(angs) if k == 0 or a - angs[k - 1] > 0.25]
    P, Wt = [], []

    def lights_along(poly, lat_scatter=18.0, seed=0.0):
        seg = np.hypot(*np.diff(poly, axis=0).T)
        cum = np.concatenate([[0], np.cumsum(seg)])
        d = 0.0
        k = 0
        while d < cum[-1]:
            p = np.array([np.interp(d, cum, poly[:, 0]), np.interp(d, cum, poly[:, 1])])
            r = math.hypot(p[0] - x, p[1] - y) / R
            jit = (L.h(i, k, seed + 2.1) - 0.5) * lat_scatter
            tg = poly[min(int(np.searchsorted(cum, d)), len(poly) - 1)] - poly[max(int(np.searchsorted(cum, d)) - 1, 0)]
            tn = np.hypot(*tg)
            nrm = np.array([-tg[1], tg[0]]) / tn if tn > 1e-6 else np.zeros(2)
            P.append(p + nrm * jit)
            Wt.append(r)
            d += 60.0 + 90.0 * min(r / 1.8, 1.0) + 25.0 * L.h(i, k, seed + 4.4)
            k += 1
    for j, a0 in enumerate(angs):
        ln = R * (1.5 + 0.9 * L.h(i, j, 5.1))
        t = np.linspace(0, 1, 40)
        th = a0 + 0.22 * np.sin(t * 3.0 + L.h(i, j, 6.2) * 6.0) * t
        rr = t * ln
        poly = np.stack([x + rr * np.cos(th), y + rr * np.sin(th)], 1)
        lights_along(poly, seed=j * 1.7)
        # lanes off the spoke in the core: short bent branches either side
        for q in range(int(2 + 5 * s)):
            tq = 0.12 + 0.5 * L.h(i, j, q, 7.3)
            pq = np.array([np.interp(tq, t, poly[:, 0]), np.interp(tq, t, poly[:, 1])])
            side = 1 if L.h(i, j, q, 8.4) < 0.5 else -1
            bl = R * (0.18 + 0.25 * L.h(i, j, q, 9.5))
            b0 = np.interp(tq, t, th) + side * (1.25 + 0.3 * L.h(i, j, q, 1.6))
            tb = np.linspace(0, 1, 10)
            bth = b0 + 0.35 * tb * side
            lights_along(np.stack([pq[0] + tb * bl * np.cos(bth), pq[1] + tb * bl * np.sin(bth)], 1), seed=j * 3.1 + q)
    for q, rf in enumerate((0.28, 0.55, 0.85)[: 2 + int(s > 0.5)]):
        a = np.linspace(0, 2 * math.pi, 120)
        rr = R * rf * (1 + 0.14 * np.sin(3 * a + L.h(i, q, 2.7) * 6) + 0.06 * np.sin(7 * a + q))
        lights_along(np.stack([x + rr * np.cos(a), y + rr * np.sin(a)], 1), seed=20.0 + q)
    P = np.array(P)
    r = np.array(Wt)
    keep = L.value_noise(P[:, 0], P[:, 1], 650.0, i) > 0.18 + 0.45 * (r / 2.0)
    w = np.clip(1.0 - 0.7 * r[keep] / 1.8, 0.22, 1.0) * (0.55 + 0.45 * s)
    return P[keep], w


def town_dirs(T, RD):
    TP = np.array([(t[0], t[1]) for t in T])
    dirs = {i: [] for i in range(len(T))}
    for (pts, s_) in RD:
        a, b = pts[0], pts[-1]
        ia = int(np.argmin(np.hypot(*(TP - a).T))); ib = int(np.argmin(np.hypot(*(TP - b).T)))
        da = pts[min(6, len(pts) - 1)] - a; db = pts[max(-7, -len(pts))] - b
        dirs[ia].append(math.atan2(da[1], da[0])); dirs[ib].append(math.atan2(db[1], db[0]))
    return dirs


# ------------------------------------------------------------------ camera-facing single strokes
def ribbon(name, P3, cam, px, mat, attrs=None):
    """one stroke per polyline: a flat strip facing the camera, px wide at every point (no tube: no dark twin edge, no
    doubled line). attrs: per-point arrays carried to the shader."""
    P3 = np.asarray(P3, float)
    tg = np.gradient(P3, axis=0)
    tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
    vd = P3 - cam.pos
    z = np.maximum(vd @ cam.fwd, 1.0)
    sd = np.cross(tg, vd)
    sd /= np.maximum(np.linalg.norm(sd, axis=1, keepdims=True), 1e-9)
    hw = (z * px / 2.0 / cam.fpx)[:, None]
    V = np.concatenate([P3 - sd * hw, P3 + sd * hw])
    n = len(P3)
    F = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
    pa = None
    if attrs:
        pa = {k: np.concatenate([np.asarray(v, np.float32)] * 2) for k, v in attrs.items()}
    return D.mesh(name, V, F, mat=mat, pattrs=pa)


# ------------------------------------------------------------------ the power station as an industrial form
def station(si, sx, sy, zg, yaw_deg, cam, wind=(1.0, 0.25)):
    """one station complex at 2.5x real scale so it reads from 25-40 km: a long turbine hall, a tall boiler house, a
    coal store, and three tall stacks on the boiler house's far side; returns (boxes [(centre, size, yaw)], stacks
    [(base, top, r)], window lights (n,3), yard lights (n,3)). The windows run in rows along the hall's and the boiler
    house's long faces (every 45 m, three floors); the yard lights ring the site (a lit works at night)."""
    c, s_ = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    R = lambda u, v: np.array([sx + c * u - s_ * v, sy + s_ * u + c * v])   # noqa: E731
    boxes = []
    hall = (R(0.0, 0.0), (900.0, 260.0, 170.0))
    boil = (R(-120.0, 330.0), (420.0, 300.0, 330.0))
    store = (R(620.0, 380.0), (380.0, 320.0, 70.0))
    for (cc, sz) in (hall, boil, store):
        boxes.append((np.array([cc[0], cc[1], zg + sz[2] / 2]), sz, yaw_deg))
    stacks = []
    for k, u in enumerate((-300.0, -120.0, 60.0)):
        b = R(u, 560.0)
        h = 760.0 + 80.0 * (k == 1)
        stacks.append((np.array([b[0], b[1], zg]), np.array([b[0], b[1], zg + h]), 46.0))
    wins = []
    for (cc, sz) in (hall, boil):
        for fl in range(3):
            zz = zg + sz[2] * (0.25 + 0.25 * fl)
            n = int(sz[0] / 45.0)
            for k in range(n):
                if L.h(si, fl, k, 3.3) > 0.62:
                    continue
                u = -sz[0] / 2 + (k + 0.5) * sz[0] / n
                for sgn in (-1, 1):
                    p = np.array([cc[0], cc[1]]) + np.array([c * u - s_ * (sgn * sz[1] / 2), s_ * u + c * (sgn * sz[1] / 2)])
                    wins.append((p[0], p[1], zz))
    yard = []
    for k in range(36):
        a = 2 * math.pi * k / 36
        p = R(250.0 + 820.0 * math.cos(a), 250.0 + 560.0 * math.sin(a))
        yard.append((p[0], p[1], zg + 25.0))
    return boxes, stacks, np.array(wins), np.array(yard)


def steam_puffs(si, top, r0, wind, n=11):
    """broken, billowing steam from one stack: a chain of soft puffs rising and drifting downwind, each larger than the
    last, some skipped and some doubled by the fixed hash (breaks in the column), so it reads as steam, never as a
    smooth cone or a searchlight beam. Returns [(centre, radii (3,), h 0..1)]"""
    wd = np.array([wind[0], wind[1], 0.0]); wd /= np.linalg.norm(wd)
    out = []
    for k in range(n):
        h = k / (n - 1)
        if k > 2 and L.h(si, k, 4.1) < 0.18:
            continue                                     # a break in the column
        rise = 150.0 * k + 70.0 * k ** 1.3
        drift = 60.0 * k ** 1.65
        side = (L.h(si, k, 5.2) - 0.5) * 260.0 * h
        cc = top + np.array([0, 0, rise]) + wd * drift + np.array([-wd[1], wd[0], 0]) * side
        rad = r0 * (1.9 + 1.75 * k ** 0.95) * (0.70 + 0.6 * L.h(si, k, 6.3))
        out.append((cc, np.array([rad * 1.15, rad * 1.0, rad * 0.78]), h))
        if 1 < k < n - 1 and L.h(si, k, 7.4) > 0.35:     # a second lobe beside it (the column billows)
            cc2 = cc + np.array([-wd[1], wd[0], 0]) * rad * 0.9 * (1 if L.h(si, k, 8.5) > 0.5 else -1) + np.array([0, 0, rad * 0.3])
            out.append((cc2, np.array([rad * 0.8, rad * 0.75, rad * 0.6]), h))
    return out


def ellipsoid_mesh(C, Rr, seg=14, rings=9):
    V, F = [], []
    o = 0
    for (c, r) in zip(C, Rr):
        o = len(V)
        V.append(c + np.array([0, 0, -r[2]]))
        for k in range(1, rings):
            ph = -math.pi / 2 + math.pi * k / rings
            for q in range(seg):
                a = 2 * math.pi * q / seg
                V.append(c + np.array([r[0] * math.cos(ph) * math.cos(a), r[1] * math.cos(ph) * math.sin(a), r[2] * math.sin(ph)]))
        V.append(c + np.array([0, 0, r[2]]))
        top = len(V) - 1
        for q in range(seg):
            F.append([o, o + 1 + (q + 1) % seg, o + 1 + q])
        for k in range(rings - 2):
            for q in range(seg):
                a0 = o + 1 + k * seg
                F.append([a0 + q, a0 + (q + 1) % seg, a0 + seg + (q + 1) % seg, a0 + seg + q])
        a0 = o + 1 + (rings - 2) * seg
        for q in range(seg):
            F.append([a0 + q, a0 + (q + 1) % seg, top])
    return np.array(V), F


# ------------------------------------------------------------------ tributary streams for the near land
# two stated streams through the land the region keys look across (x, y in km; joined to the river system by rule):
# each a smooth polyline, widening downstream, catching the sky
TRIBS = [
    [(-40.0, -6.0), (-35.0, -9.5), (-30.5, -11.0), (-26.0, -13.5), (-22.0, -17.0), (-19.0, -21.5), (-17.5, -26.0)],
]
# proof v4 (review-proof-v3 KF20 fix 3: "a stray blue stroke"): v3's second stream began in open land at full width and
# ran out of frame (no source, no mouth). It is replaced by the Brook, a stated river through the near land the region
# keys look across: it rises in the hills south-west of the inland station (a spring: width 0), gathers eastward, south
# of the towns, and widens to 420 m at its mouth on the open coast north of the south-coast town; it holds the sky's
# value (lighter than the land), so the lower frame has one broad, readable shape with a source and a mouth
BROOK = [(-21.5, -15.5), (-19.0, -14.3), (-16.4, -12.9), (-13.4, -12.4), (-10.6, -11.5), (-7.8, -10.6), (-5.2, -9.7), (-3.3, -9.3), (-1.6, -9.15)]


def brook_polyline(n=420):
    """the Brook's centreline (n,2) in metres, source to mouth, and its half-width (n,) in metres: 0 at the spring,
    easing up to 425 m (850 m wide, its estuary) at the mouth"""
    from scipy.interpolate import CubicSpline
    P = np.array(BROOK, float) * 1000.0
    t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); t /= t[-1]
    cs = CubicSpline(t, P, axis=0)
    tt = np.linspace(0, 1, n)
    C = cs(tt)
    # meanders: two lateral swings of unrelated wavelength (3.3 km at 300 m and 1.45 km at 160 m), so the bends vary in
    # size and spacing like a river's (one sine reads as a drawn snake); easing in from the spring and out toward the
    # estuary; never a road or a power line
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
    arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
    sw = 300.0 * np.sin(arc / 3300.0 * 2 * np.pi + 0.4) + 160.0 * np.sin(arc / 1450.0 * 2 * np.pi + 1.9)
    C = C + nr * (sw * np.clip((1.0 - tt) / 0.22, 0, 1) * np.clip(tt / 0.12, 0, 1))[:, None]
    hw = 45.0 + 380.0 * tt ** 1.5
    hw *= np.clip(tt / 0.06, 0, 1) ** 0.7                 # the spring: from nothing over its first 6 %
    return C, hw


def trib_polylines():
    out = []
    for tr in TRIBS:
        P = np.array(tr, float) * 1000.0
        t = np.linspace(0, 1, len(P))
        tt = np.linspace(0, 1, 260)
        from scipy.interpolate import CubicSpline
        cs = CubicSpline(t, P, axis=0)
        out.append(cs(tt))
    return out


# ------------------------------------------------------------------ the region move's camera from the layout
def layout_region_cams(times, key_cam):
    """the layout's own camera for the KF19 -> KF20 -> KF21 legs (keys3 positions, bearings, pitches, lenses; path3's
    centripetal Hermite path and its PCHIP image-travel timing through the keys, recomputed here on keys 17-23), at the
    given film times, re-anchored on the proof's KF20 framing: every offset from the layout's KF20 key (position,
    rotated by the bearing difference; bearing; pitch; log lens) is applied to the proof's key camera, so speed,
    climb, turn and zoom are the layout's, frame by frame. Returns [(pos, bearing, pitch, lens)]"""
    import sys
    sys.path.insert(0, K.STUDIO + '/05-keyframes/scripts')
    import keys3
    import path3 as P3
    keys = [k for k in keys3.KEYS if 17 <= k['id'] <= 23]
    Ks = sorted(keys, key=lambda k: k['t'])
    r1 = P3.run(Ks, verbose=False)
    travel = [Lg['travel'] for Lg in r1]
    # re-run path3's sampling (the same code path as run(), second pass) to get (s, pos, yaw, pitch, lens) samples
    pos = np.array([k['pos'] for k in Ks], float)
    yaw = np.array([k['bearing'] for k in Ks], float)
    for i in range(1, len(yaw)):
        yaw[i] = yaw[i - 1] + ((yaw[i] - yaw[i - 1] + 540) % 360 - 180)
    pit = np.array([k['pitch'] for k in Ks], float); lln = np.log([k['lens'] for k in Ks])
    n = len(Ks)

    def tang(arr, i, leg):
        if i == 0:
            r = (arr[1] - arr[0]) / max(travel[0], 1)
        elif i == n - 1:
            r = (arr[-1] - arr[-2]) / max(travel[-1], 1)
        else:
            r = (arr[i + 1] - arr[i - 1]) / max(travel[i - 1] + travel[i], 1)
        return r * travel[leg]

    def ptang(i):
        if i == 0:
            return pos[1] - pos[0]
        if i == n - 1:
            return pos[-1] - pos[-2]
        a, b, c = pos[i - 1], pos[i], pos[i + 1]
        d0 = max(np.linalg.norm(b - a), 1e-3); d1 = max(np.linalg.norm(c - b), 1e-3)
        dirv = (c - b) / d1 + (b - a) / d0
        nn = np.linalg.norm(dirv)
        return (dirv / nn if nn > 1e-9 else dirv) * min(d0, d1)

    def herm(p0, p1, m0, m1, u):
        return (2 * u ** 3 - 3 * u ** 2 + 1) * p0 + (u ** 3 - 2 * u ** 2 + u) * m0 + (-2 * u ** 3 + 3 * u ** 2) * p1 + (u ** 3 - u ** 2) * m1
    r2 = P3.run(Ks, verbose=False, travel=travel)
    t_k = np.array([k['t'] for k in Ks])
    s_k = np.concatenate([[0], np.cumsum([Lg['travel'] for Lg in r2])])
    from scipy.interpolate import PchipInterpolator
    warp = PchipInterpolator(t_k, s_k)
    # s -> (leg, u): each leg's cumulative image travel sampled exactly as path3 does (90 steps of the Hermite
    # parameter, the p95 screen motion of the leg's world points per step, the larger of with and without the region
    # grid), so the frame-by-frame speed is the layout's
    CS = []
    for i in range(n - 1):
        Pp = P3.points_for([Ks[i]['id'], Ks[i + 1]['id']])
        sub = Pp[np.random.default_rng(i).choice(len(Pp), min(len(Pp), 24000), replace=False)]
        Pq = P3.points_for([Ks[i]['id'], Ks[i + 1]['id']], region=False)
        sub2 = Pq[np.random.default_rng(i).choice(len(Pq), min(len(Pq), 30000), replace=False)]
        us = np.linspace(0, 1, 91)
        st = [(herm(pos[i], pos[i + 1], ptang(i), ptang(i + 1), u), herm(yaw[i], yaw[i + 1], tang(yaw, i, i), tang(yaw, i + 1, i), u),
               herm(pit[i], pit[i + 1], tang(pit, i, i), tang(pit, i + 1, i), u), math.exp(herm(lln[i], lln[i + 1], 0.0, 0.0, u))) for u in us]
        g = []
        for (a1, b1, c1, d1), (a2, b2, c2, d2) in zip(st[:-1], st[1:]):
            vv = []
            for S_ in (sub, sub2):
                x1, y1, ok1 = P3.project(S_, a1, b1, c1, d1)
                x2, y2, ok2 = P3.project(S_, a2, b2, c2, d2)
                ok = ok1 & ok2
                vv.append(float(np.percentile(np.hypot(x2[ok] - x1[ok], y2[ok] - y1[ok]), 95)) if ok.sum() > 20 else 0.0)
            g.append(max(vv))
        cs = np.concatenate([[0], np.cumsum(g)])
        CS.append((us, cs / max(cs[-1], 1e-9)))
    out = []
    i20 = [k['id'] for k in Ks].index(20)
    kp, kb, kpt, kl = pos[i20], yaw[i20], pit[i20], math.log(Ks[i20]['lens'])
    db = math.radians(key_cam['bearing'] - kb)
    Rz = np.array([[math.cos(db), math.sin(db), 0], [-math.sin(db), math.cos(db), 0], [0, 0, 1.0]])
    for t in times:
        s = float(warp(t))
        leg = int(np.clip(np.searchsorted(s_k, s) - 1, 0, n - 2))
        fr = (s - s_k[leg]) / max(s_k[leg + 1] - s_k[leg], 1e-9)
        u = float(np.interp(fr, CS[leg][1], CS[leg][0]))
        p = herm(pos[leg], pos[leg + 1], ptang(leg), ptang(leg + 1), u)
        y = herm(yaw[leg], yaw[leg + 1], tang(yaw, leg, leg), tang(yaw, leg + 1, leg), u)
        q = herm(pit[leg], pit[leg + 1], tang(pit, leg, leg), tang(pit, leg + 1, leg), u)
        ll = herm(lln[leg], lln[leg + 1], 0.0, 0.0, u)
        p2 = np.asarray(key_cam['pos'], float) + Rz @ (p - kp)
        out.append((p2, key_cam['bearing'] + (y - kb), key_cam['pitch'] + (q - kpt), key_cam['lens'] * math.exp(ll - kl)))
    return out
