"""Layout camera path (06-layout): one continuous camera through the keys of lw_keys.py, and its measures.

Method (kept from 05-keyframes/path3.py, then extended):
- Space: a C1 cubic through the key positions (centripetal Catmull-Rom tangents, scaled to the shorter neighbouring
  chord so a short leg beside a long one does not overshoot). Heading, pitch and log-lens follow the same leg parameter;
  their tangents are set per pixel of image travel from the neighbouring keys (continuous through each key).
- Time: the camera's progress in image travel (p95 screen motion of the frame's points, summed) is a monotone C1 spline
  (PCHIP) through the keys' times, so speed changes smoothly through every key, never stops, and an approach slows as
  the surface nears.
- Measures per frame at 30 fps (1080p pixels): image speed (p95 of the in-frame points' screen motion, the larger of
  with and without the far region grid), yaw, pitch and zoom rates. Caps: 700 px/s, 8 deg/s yaw, 8 deg/s pitch.
Run: python3 lw_path.py  (writes ../bake/cam.npz and prints the leg table)
"""
import math
import os
import sys
import json
import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lw_keys  # noqa: E402

BAKE = os.path.join(HERE, '..', 'bake')
FPX = 1920 / 36.0
FPS = 30
NF = 4362
CAP_IMG, CAP_YAW, CAP_PITCH = 700.0, 8.0, 8.0


def load_points():
    d = np.load(os.path.join(BAKE, 'points.npz'))
    return {k: d[k] for k in d.files}


def basis(yaw, pitch):
    b, p = math.radians(yaw), math.radians(pitch)
    f = np.array([math.cos(p) * math.sin(b), math.cos(p) * math.cos(b), math.sin(p)])
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return f, r, u


def project(P, cam, yaw, pitch, lens):
    f, r, u = basis(yaw, pitch)
    d = P - cam
    z = d @ f
    fx = FPX * lens
    with np.errstate(divide='ignore', invalid='ignore'):
        sx = 960 + fx * (d @ r) / z
        sy = 540 - fx * (d @ u) / z
    ok = (z > 0.05) & (sx >= 0) & (sx < 1920) & (sy >= 0) & (sy < 1080)
    return sx, sy, ok, z


OFFICE_IDS = set(range(23, 30))


def point_sets(PTS, ids):
    """the surfaces a leg between key ids can see, as separate sets (no cloud in the 2017 room: it is drained). The image
    speed of a step is the largest p95 over the sets with enough points in frame: inside a room the walls 2-4 m away
    are what the viewer sees move, not the city the measure would see through the walls."""
    S = [PTS['city'], PTS['facade'], PTS['house'], PTS['region']]
    if not set(ids) <= OFFICE_IDS:
        S.append(PTS['cloud'])
    if set(ids) & {0, 1, 10, 11, 12, 13, 14, 33, 34, 35, 36, 37}:
        S.append(PTS['rooms'])
    if set(ids) & (OFFICE_IDS | {22, 30}):
        S.append(PTS['office'])
    if set(ids) & {4, 5, 6, 7, 8, 9, 16, 17, 18, 32}:
        S.append(PTS['harbour'])
    return S


def sub(P, n, seed):
    if len(P) <= n:
        return P
    return P[np.random.default_rng(seed).choice(len(P), n, replace=False)]


GX, GY = 64, 36


def img_step(Ps, a, b, full=False):
    """screen motion of what the viewer sees: the points are z-buffered into a 64 x 36 grid of cells (the nearest point
    per cell stands for the visible surface there, so walls hide what is behind them); the step is the p95 of those
    visible points' motion (1080p px). full=True also returns the radial fraction (how much of the motion is expansion
    or contraction about the frame centre: an axial push or pull) and the nearest visible distance."""
    P = Ps if isinstance(Ps, np.ndarray) else np.concatenate(Ps)
    x1, y1, o1, z1 = project(P, *a)
    if o1.sum() < 50:
        return (0.0, 0.0, np.inf) if full else 0.0
    x1, y1, z1, Q = x1[o1], y1[o1], z1[o1], P[o1]
    cell = (np.clip(x1 / 1920 * GX, 0, GX - 1).astype(int) * GY + np.clip(y1 / 1080 * GY, 0, GY - 1).astype(int))
    order = np.lexsort((z1, cell))
    _, first = np.unique(cell[order], return_index=True)
    vis = order[first]
    if len(vis) < 60:
        return (0.0, 0.0, np.inf) if full else 0.0
    x2, y2, o2, _ = project(Q[vis], *b)
    mx, my = x2 - x1[vis], y2 - y1[vis]
    d = np.hypot(mx, my)
    ok = np.isfinite(d)
    if not ok.any():
        return (0.0, 0.0, np.inf) if full else 0.0
    p95 = float(np.percentile(d[ok], 95))
    if not full:
        return p95
    rx, ry = x1[vis] - 960, y1[vis] - 540
    rn = np.hypot(rx, ry) + 1e-6
    rad = np.abs(mx * rx / rn + my * ry / rn)
    rf = float(rad[ok].sum() / max(d[ok].sum(), 1e-9))
    return p95, rf, float(np.min(z1[vis]))


def cap_for(rf):
    """700 px/s for lateral moves (pans, trucks); up to 900 px/s for a clean axial push or pull (radial fraction 0.9+),
    where the picture grows from the centre and reads much calmer at the same corner speed (review-keyframes-v4 s5)"""
    return CAP_IMG + 200.0 * float(np.clip((rf - 0.6) / 0.3, 0, 1))


def herm(p0, p1, m0, m1, u):
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1
    h10 = u ** 3 - 2 * u ** 2 + u
    h01 = -2 * u ** 3 + 3 * u ** 2
    h11 = u ** 3 - u ** 2
    return h00 * p0 + h10 * m0 + h01 * p1 + h11 * m1


class speed_warp:
    """image travel s(t) whose speed is a quadratic in each leg: speed v_i at each key (the geometric mean of the two
    neighbouring legs' mean speeds), and each leg's bulge set so its area is the leg's travel. Speed is continuous
    through every key (no stop, no step) and its peak stays near the leg's mean (PCHIP let it reach 3x)."""
    def __init__(self, t, s):
        self.t, self.s = np.asarray(t, float), np.asarray(s, float)
        T = np.diff(self.t)
        D = np.diff(self.s)
        m = D / T
        n = len(self.t)
        v = np.zeros(n)
        v[0], v[-1] = m[0], m[-1]
        for i in range(1, n - 1):
            v[i] = math.sqrt(m[i - 1] * m[i])
        # keep every leg's speed positive: a leg whose bulge would dip below 20 % of its mean lowers its end speeds
        def vmin(i):
            c = (D[i] - T[i] * (v[i] + v[i + 1]) / 2) * 1.5 / T[i]
            lo = min(v[i], v[i + 1])
            if c < 0:
                x = 0.5 + (v[i + 1] - v[i]) / (8 * c)
                if 0 < x < 1:
                    lo = min(lo, v[i] + (v[i + 1] - v[i]) * x + 4 * c * x * (1 - x))
            return lo
        for _ in range(200):
            ok = True
            for i in range(n - 1):
                if vmin(i) < 0.35 * m[i]:
                    j = i if v[i] > v[i + 1] else i + 1      # lower the faster end toward this slow leg's mean
                    v[j] = max(m[i], v[j] * 0.92) if v[j] > m[i] else v[j]
                    ok = False
            if ok:
                break
        self.v = v
        self.c = np.array([(D[i] - T[i] * (v[i] + v[i + 1]) / 2) * 1.5 / T[i] for i in range(n - 1)])

    def __call__(self, tt):
        tt = np.asarray(tt, float)
        i = np.clip(np.searchsorted(self.t, tt, side='right') - 1, 0, len(self.t) - 2)
        T = self.t[i + 1] - self.t[i]
        x = (tt - self.t[i]) / T
        v0, v1, c = self.v[i], self.v[i + 1], self.c[i]
        # integral of v0 + (v1 - v0) x + 4 c x (1 - x) over [0, x], times T
        return self.s[i] + T * (v0 * x + (v1 - v0) * x * x / 2 + 4 * c * (x * x / 2 - x ** 3 / 3))


def solve(keys, PTS, n_per_leg=80, passes=3, verbose=True):
    K = sorted(keys, key=lambda k: k['t'])
    n = len(K)
    pos = np.array([k['pos'] for k in K])
    yaw = np.array([k['bearing'] for k in K], float)
    for i in range(1, n):
        yaw[i] = yaw[i - 1] + ((yaw[i] - yaw[i - 1] + 540) % 360 - 180)
    pit = np.array([k['pitch'] for k in K], float)
    lln = np.log([k['lens'] for k in K])
    t = np.array([k['t'] for k in K])

    def ptang(i):
        if i == 0:
            return pos[1] - pos[0]
        if i == n - 1:
            return pos[-1] - pos[-2]
        a, b, c = pos[i - 1], pos[i], pos[i + 1]
        d0 = max(np.linalg.norm(b - a), 1e-3)
        d1 = max(np.linalg.norm(c - b), 1e-3)
        dv = (c - b) / d1 + (b - a) / d0
        nn = np.linalg.norm(dv)
        dv = dv / nn if nn > 1e-9 else dv
        return dv * min(d0, d1)

    # angles follow time (PCHIP through the keys); positions follow image-travel timing. The image travel of each leg is
    # measured with the angles the camera will really have at that point, i.e. at the time the previous pass's warp
    # gives it (pass 0: time linear in the leg parameter), three passes
    AY, AP, AL = PchipInterpolator(t, yaw), PchipInterpolator(t, pit), PchipInterpolator(t, lln)
    prev = None
    for ps in range(passes):
        samples = []
        s_tot = [0.0]
        legs = []
        su_all = []
        if prev is not None:
            tq = np.linspace(t[0], t[-1], 40000)
            sq = prev(tq)
        for i in range(n - 1):
            Ps = np.concatenate([sub(P_, 60000, i + 17 * j) for j, P_ in enumerate(point_sets(PTS, [K[i]['id'], K[i + 1]['id']]))])
            us = np.linspace(0, 1, n_per_leg + 1)
            if prev is None:
                tu = t[i] + us * (t[i + 1] - t[i])
            else:
                s_leg = s_prev[i]
                tu = np.interp(s_leg, sq, tq)
                tu = np.clip(tu, t[i], t[i + 1])
            st = []
            for u, tv in zip(us, tu):
                p = herm(pos[i], pos[i + 1], ptang(i), ptang(i + 1), u)
                st.append((p, float(AY(tv)), float(AP(tv)), math.exp(float(AL(tv)))))
            g = []
            for a_, b_ in zip(st[:-1], st[1:]):
                p95, rf, _ = img_step(Ps, a_, b_, full=True)
                g.append(max(p95 * CAP_IMG / cap_for(rf), 1e-3))
            g = np.array(g)
            cs = s_tot[-1] + np.concatenate([[0], np.cumsum(g)])
            su_all.append(cs)
            for j in range(len(us)):
                samples.append((cs[j], st[j]))
            legs.append(dict(a=K[i]['id'], b=K[i + 1]['id'], T=t[i + 1] - t[i], travel=cs[-1] - s_tot[-1]))
            s_tot.append(cs[-1])
        s_prev = su_all
        prev = speed_warp(t, np.array(s_tot))
    s = np.array(s_tot)
    warp = prev
    S = np.array([q[0] for q in samples])
    keep = np.concatenate([[True], np.diff(S) > 0])
    S = S[keep]
    ST = [q[1] for q, k in zip(samples, keep) if k]
    P = np.array([q[0] for q in ST])
    Y = np.array([q[1] for q in ST])
    Q = np.array([q[2] for q in ST])
    L = np.array([q[3] for q in ST])
    tt = np.arange(NF) / FPS
    ss = warp(np.clip(tt, t[0], t[-1]))
    # heading, pitch and lens follow TIME (monotone C1 through the keys, PCHIP: no overshoot past a key's framing), so
    # their rates are spread over each leg's duration; the position keeps the image-travel timing
    tc = np.clip(tt, t[0], t[-1])
    cam = dict(t=tt, pos=np.stack([np.interp(ss, S, P[:, k]) for k in range(3)], 1), yaw=PchipInterpolator(t, yaw)(tc),
               pitch=PchipInterpolator(t, pit)(tc), lens=np.exp(PchipInterpolator(t, lln)(tc)), key_t=t,
               key_id=np.array([k['id'] for k in K]))
    return cam, legs


def measure(cam, PTS):
    """per frame: image speed (p95 of visible points, px/s at 1080p), its cap (700, or up to 900 on an axial move),
    radial fraction, nearest visible surface (m), clearance to any surface point (m), yaw / pitch rates (deg/s) and zoom
    rate (e-folds of focal length per s)"""
    from scipy.spatial import cKDTree
    tt = cam['t']
    n = len(tt)
    kt, kid = cam['key_t'], cam['key_id']
    img, rf, near, cap = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    ALL = np.concatenate([PTS[k] for k in ('city', 'facade', 'rooms', 'house', 'office', 'harbour', 'cloud')])
    tree = cKDTree(ALL)
    clear = tree.query(cam['pos'])[0]
    cache = {}
    for f in range(n - 1):
        li = int(np.clip(np.searchsorted(kt, tt[f], side='right') - 1, 0, len(kt) - 2))
        if li not in cache:
            cache = {li: np.concatenate([sub(P_, 60000, li + 17 * j) for j, P_ in enumerate(point_sets(PTS, [int(kid[li]), int(kid[li + 1])]))])}
        a = (cam['pos'][f], cam['yaw'][f], cam['pitch'][f], cam['lens'][f])
        b = (cam['pos'][f + 1], cam['yaw'][f + 1], cam['pitch'][f + 1], cam['lens'][f + 1])
        p, r, z = img_step(cache[li], a, b, full=True)
        img[f], rf[f], near[f] = p * FPS, r, z
        cap[f] = cap_for(r)
    img[-1], rf[-1], near[-1], cap[-1] = img[-2], rf[-2], near[-2], cap[-2]
    yr = np.abs(np.gradient(cam['yaw'], tt))
    pr = np.abs(np.gradient(cam['pitch'], tt))
    zr = np.abs(np.gradient(np.log(cam['lens']), tt))
    return dict(img=img, cap=cap, rf=rf, near=near, clear=clear, yaw=yr, pitch=pr, zoom=zr)


def table(cam, M, legs):
    kt = cam['key_t']
    rows = []
    for i, L in enumerate(legs):
        m = (cam['t'] >= kt[i]) & (cam['t'] < kt[i + 1])
        over = M['img'][m] / M['cap'][m]
        j = int(np.argmax(over))
        r = dict(leg='K%02d->K%02d' % (L['a'], L['b']), t0=float(kt[i]), t1=float(kt[i + 1]), travel=float(L['travel']),
                 img=float(M['img'][m][j]), cap=float(M['cap'][m][j]), img_min=float(M['img'][m].min()),
                 yaw=float(M['yaw'][m].max()), pitch=float(M['pitch'][m].max()), zoom=float(M['zoom'][m].max()),
                 clear=float(M['clear'][m].min()))
        fl = []
        if over.max() > 1.0:
            fl.append('img')
        if r['img_min'] < 25:
            fl.append('slow')
        if r['yaw'] > CAP_YAW:
            fl.append('yaw')
        if r['pitch'] > CAP_PITCH:
            fl.append('pitch')
        if r['clear'] < 0.3:
            fl.append('clear')
        r['flag'] = ' '.join(fl) or 'ok'
        rows.append(r)
    return rows


def print_table(rows):
    print('| Leg | t0-t1 s | peak px/s (cap) | min px/s | peak yaw deg/s | peak pitch deg/s | peak zoom e/s | clearance m | flag |')
    print('|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        print('| %s | %.1f-%.1f | %.0f (%.0f) | %.0f | %.1f | %.1f | %.2f | %.1f | %s |' % (
            r['leg'], r['t0'], r['t1'], r['img'], r['cap'], r['img_min'], r['yaw'], r['pitch'], r['zoom'], r['clear'], r['flag']))
    bad = [r for r in rows if r['flag'] != 'ok']
    print('legs %d, passing %d, failing %d' % (len(rows), len(rows) - len(bad), len(bad)))


if __name__ == '__main__':
    PTS = load_points()
    cam, legs = solve(lw_keys.KEYS, PTS)
    M = measure(cam, PTS)
    rows = table(cam, M, legs)
    print_table(rows)
    np.savez(os.path.join(BAKE, 'cam.npz'), **cam, **{'m_' + k: v for k, v in M.items()})
    json.dump(rows, open(os.path.join(BAKE, 'path_rows.json'), 'w'), indent=1)
