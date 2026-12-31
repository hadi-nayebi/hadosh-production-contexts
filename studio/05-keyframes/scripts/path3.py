"""Round 3 path measure: can one continuous camera pass through the round-3 keys (keys3.py) under the caps?

What changed from path_check.py (round 2), and why:
- Geometry and timing are separated. The camera's path in space is a C1 cubic through the key positions (centripetal
  Catmull-Rom tangents); heading, pitch and log-lens follow the same parameter. The TIMING along that path is chosen
  the way a layout artist keys a move: by how fast the picture moves, not by metres. For every leg the "image travel"
  (px) is measured: the 95th percentile, over the sampled world surfaces inside the frame, of their screen motion,
  summed along the leg. The camera's progress in image travel is then a monotone C1 spline in time (PCHIP) through
  the keys' times, so speed changes smoothly through every key (no stop, no step) and an approach automatically
  slows as the surface nears (exponential in distance).
- Reported per leg: dt, image travel (px), mean image speed (travel / dt: no timing can beat it), the peak image speed
  of the C1 timing (what the shot would show), peak yaw and pitch rates of that timing, nearest surface at each end.
Caps: image speed 700 px/s (p95 of the frame's points), yaw 8 deg/s (10 only for an orbit round a centred subject).
Run: python3 path3.py [--legs]   (needs ../points.npz from export_points.py)
"""
import math, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import keys3
import importlib
# R4: --keys <module> measures another key table (keys4: the round-4 camera pass). With keys4 the cloud's points are
# the proof's one cloud (bake/cloud_v4.npz, the same mesh, size and place in every frame), absent in the 2017 frames
KEYMOD = importlib.import_module(sys.argv[sys.argv.index('--keys') + 1]) if '--keys' in sys.argv else keys3
R4 = KEYMOD is not keys3
PTS = np.load(os.path.join(HERE, '..', 'points.npz'))
# region-scale ground: a sparse grid (sea and land read alike to the measure) out to 120 km, plus the city's points
gx = np.linspace(-120000, 120000, 241)
GX, GY = np.meshgrid(gx, gx)
REGION = np.stack([GX.ravel(), GY.ravel(), np.zeros(GX.size)], 1)
NO_DECK = set(range(22, 32))
HERO = np.load(os.path.join(HERE, '..', 'bake', 'hero_cloud.npz'))['pts'] if not R4 else \
    np.load('/home/claude/q4/wt/studio/04-style/directions/proof/bake/cloud_v4.npz')['V']
NO_CLOUD4 = set(range(23, 30))
# R4: the 2017 office as built in round 4 (r4office.py): room x -1358..-1349.5, y -8..-0.9, floor 7.0, ceiling 9.9,
# sampled by area at 0.2 m, plus the reader's desk top and page (z 7.76) and the house's south front (the lane side)
def _office4():
    P = []
    a = np.arange
    for x in a(-1358.0, -1349.5, 0.2):
        for z in a(7.0, 9.9, 0.2):
            P += [(x, -0.9, z)]
        for y in a(-8.0, -0.9, 0.2):
            P += [(x, y, 7.0), (x, y, 9.9)]
    for y in a(-8.0, -0.9, 0.2):
        for z in a(7.0, 9.9, 0.2):
            P += [(-1358.0, y, z), (-1349.5, y, z)]
    for x in a(-1352.5, -1352.0, 0.01):         # the printout he holds (0.21 x 0.30 m, tilted 45 deg)
        for k in a(0.0, 0.30, 0.01):
            P += [(x + 0.25 - k * 0.6, -7.2, 7.85 + k * 0.7)]
    for x in a(-1353.5, -1350.0, 0.1):           # the window desk and the floor near him
        for y in a(-7.7, -6.0, 0.1):
            P += [(x, y, 7.76)]
    for x in a(-1363.0, -1337.0, 0.25):
        for z in a(0.0, 14.2, 0.25):
            if not (7.9 < z < 9.4 and (-1355.7 < x < -1354.5 or -1352.1 < x < -1350.9)):
                P += [(x, -8.0, z)]
    return np.array(P)
OFFICE4 = _office4()
# her block's south facade sampled by area (0.5 m), not by vertex: a flat facade has few vertices, so the room keys'
# nearest surface (the facade 12-13 m off) went unmeasured once the 85 mm lens cropped the layout rooms' points out
_fx, _fz = np.meshgrid(np.arange(-26.0, 29.0, 0.5), np.arange(0.0, 24.4, 0.5))
FACADE = np.stack([_fx.ravel(), np.full(_fx.size, 55.0), _fz.ravel()], 1)
OFFICE = set(range(23, 30)); ROOMS = {1, 11, 12, 13, 14, 34, 35}
FPX = 1920 / 36.0
STRICT = '--loose' not in sys.argv


def points_for(ids, region=True):
    g = [PTS['city']] + ([REGION] if region else [])
    if R4:
        if not (set(ids) <= NO_CLOUD4):
            g.append(HERO)
    elif not (set(ids) <= NO_DECK):
        # Revision 8.4: Acts 1-3 (keys up to KF30) see the hero cloud (its baked mesh's points), Act 4 the deck
        g.append(HERO if max(ids) <= 30 else PTS['deck'])
    if set(ids) & ROOMS:
        g.append(PTS['rooms'])
    if set(ids) & (ROOMS | {2, 10, 15, 33, 36}):
        g.append(FACADE)
    if set(ids) & OFFICE:
        g.append(OFFICE4 if R4 else PTS['office'])
    return np.concatenate(g)


def basis(yaw, pitch):
    b, p = math.radians(yaw), math.radians(pitch)
    f = np.array([math.cos(p) * math.sin(b), math.cos(p) * math.cos(b), math.sin(p)])
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    return f, r, u


def project(P, cam, yaw, pitch, lens):
    f, r, u = basis(yaw, pitch)
    d = P - cam
    z = d @ f
    fx = FPX * lens
    with np.errstate(divide='ignore', invalid='ignore'):
        sx = 960 + fx * (d @ r) / z; sy = 540 - fx * (d @ u) / z
    ok = (z > 0.05) & (sx >= 0) & (sx < 1920) & (sy >= 0) & (sy < 1080)
    return sx, sy, ok


def nearest(P, k):
    sx, sy, ok = project(P, np.array(k['pos']), k['bearing'], k['pitch'], k['lens'])
    zz = np.linalg.norm(P[ok] - np.array(k['pos']), axis=1)
    return float(np.percentile(zz, 0.5)) if len(zz) > 20 else float('nan')


def run(keys, verbose=True, n_per_leg=90, travel=None):
    K = sorted(keys, key=lambda k: k['t'])
    pos = np.array([k['pos'] for k in K])
    yaw = np.array([k['bearing'] for k in K], float)
    for i in range(1, len(yaw)):
        yaw[i] = yaw[i - 1] + ((yaw[i] - yaw[i - 1] + 540) % 360 - 180)
    pit = np.array([k['pitch'] for k in K]); lln = np.log([k['lens'] for k in K])
    n = len(K)

    # centripetal Catmull-Rom tangents for position (per leg Hermite), uniform tangents for angles and lens
    def tang(arr, i, leg=None):
        # per unit of the leg's parameter. With the image travel known (second pass), the angle's rate is set per px of
        # image travel from the neighbouring keys and scaled to this leg's travel, so it is continuous through the key
        if travel is None or leg is None:
            if i == 0:
                return arr[1] - arr[0]
            if i == n - 1:
                return arr[-1] - arr[-2]
            return 0.5 * (arr[i + 1] - arr[i - 1])
        if i == 0:
            r = (arr[1] - arr[0]) / max(travel[0], 1)
        elif i == n - 1:
            r = (arr[-1] - arr[-2]) / max(travel[-1], 1)
        else:
            r = (arr[i + 1] - arr[i - 1]) / max(travel[i - 1] + travel[i], 1)
        return r * travel[leg]

    def ptang(i):
        if i == 0 or i == n - 1:
            return tang(pos, i)
        a, b, c = pos[i - 1], pos[i], pos[i + 1]
        d0 = max(np.linalg.norm(b - a), 1e-3); d1 = max(np.linalg.norm(c - b), 1e-3)
        # tangent scaled to the shorter neighbouring chord, so a short leg next to a long one does not overshoot
        dirv = (c - b) / d1 + (b - a) / d0
        nn = np.linalg.norm(dirv)
        dirv = dirv / nn if nn > 1e-9 else dirv
        return dirv * min(d0, d1)

    def herm(p0, p1, m0, m1, u):
        h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
        return h00 * p0 + h10 * m0 + h01 * p1 + h11 * m1

    legs = []
    s_total = [0.0]
    samples = []           # (global s, yaw, pitch) along the whole path
    for i in range(n - 1):
        P = points_for([K[i]['id'], K[i + 1]['id']])
        sub = P[np.random.default_rng(i).choice(len(P), min(len(P), 24000), replace=False)]
        # strict (R3 check): the sparse region grid adds many slow far points that can lower a p95; the step's image
        # motion is the larger of the p95 with and without it (so this measure is at least as strict as path_check.py)
        P2 = points_for([K[i]['id'], K[i + 1]['id']], region=False)
        sub2 = P2[np.random.default_rng(i).choice(len(P2), min(len(P2), 30000), replace=False)]
        us = np.linspace(0, 1, n_per_leg + 1)
        st = []
        for u in us:
            p = herm(pos[i], pos[i + 1], ptang(i), ptang(i + 1), u)
            y = herm(yaw[i], yaw[i + 1], tang(yaw, i, i), tang(yaw, i + 1, i), u)
            pt = herm(pit[i], pit[i + 1], tang(pit, i, i), tang(pit, i + 1, i), u)
            ln = herm(lln[i], lln[i + 1], 0.0, 0.0, u)
            st.append((p, y, pt, math.exp(ln)))
        g = []
        for (p1, y1, q1, l1), (p2, y2, q2, l2) in zip(st[:-1], st[1:]):
            x1, yy1, ok1 = project(sub, p1, y1, q1, l1)
            x2, yy2, ok2 = project(sub, p2, y2, q2, l2)
            ok = ok1 & ok2
            v1 = float(np.percentile(np.hypot(x2[ok] - x1[ok], yy2[ok] - yy1[ok]), 95)) if ok.sum() > 20 else 0.0
            x1, yy1, ok1 = project(sub2, p1, y1, q1, l1)
            x2, yy2, ok2 = project(sub2, p2, y2, q2, l2)
            ok = ok1 & ok2
            v2 = float(np.percentile(np.hypot(x2[ok] - x1[ok], yy2[ok] - yy1[ok]), 95)) if ok.sum() > 20 else 0.0
            g.append(max(v1, v2) if STRICT else v1)
        g = np.array(g)
        s0 = s_total[-1]
        cs = s0 + np.concatenate([[0], np.cumsum(g)])
        for j in range(len(us)):
            samples.append((cs[j], st[j][1], st[j][2], i))
        s_total.append(cs[-1])
        legs.append(dict(a=K[i]['id'], b=K[i + 1]['id'], T=K[i + 1]['t'] - K[i]['t'], travel=cs[-1] - s0,
                         L=float(np.linalg.norm(pos[i + 1] - pos[i])), na=nearest(P, K[i]), nb=nearest(P, K[i + 1])))
    t = np.array([k['t'] for k in K]); s = np.array(s_total)
    # C1 monotone timing of image travel through the keys
    warp = PchipInterpolator(t, s)
    dwarp = warp.derivative()
    S = np.array([q[0] for q in samples]); Y = np.array([q[1] for q in samples]); Pq = np.array([q[2] for q in samples]); LI = np.array([q[3] for q in samples])
    tt = np.arange(t[0], t[-1], 1 / 30.0)
    ss = warp(tt)
    speed = dwarp(tt)
    yy = np.interp(ss, S, Y); pp = np.interp(ss, S, Pq)
    yr = np.abs(np.gradient(yy, tt)); pr = np.abs(np.gradient(pp, tt))
    rows = []
    for li, L in enumerate(legs):
        m = (tt >= t[li]) & (tt < t[li + 1])
        L['mean'] = L['travel'] / L['T']
        L['peak'] = float(speed[m].max()) if m.any() else float('nan')
        L['yaw'] = float(yr[m].max()) if m.any() else 0.0
        L['pitch'] = float(pr[m].max()) if m.any() else 0.0
        fl = []
        if L['peak'] > 700:
            fl.append('img')
        if L['yaw'] > 8.0:
            fl.append('yaw')
        L['flag'] = ' '.join(fl) or 'ok'
        rows.append(L)
    if verbose:
        print('| Leg | dt s | travel m | near A m | near B m | image travel px | mean px/s | peak px/s | peak yaw deg/s | peak pitch deg/s | flag |')
        print('|---|---|---|---|---|---|---|---|---|---|---|')
        for L in rows:
            print('| KF%02d->KF%02d | %.1f | %.0f | %.1f | %.1f | %.0f | %.0f | %.0f | %.1f | %.1f | %s |' % (
                L['a'], L['b'], L['T'], L['L'], L['na'], L['nb'], L['travel'], L['mean'], L['peak'], L['yaw'], L['pitch'], L['flag']))
        bad = [L for L in rows if L['flag'] != 'ok']
        print('legs %d, passing %d, failing %d' % (len(rows), len(rows) - len(bad), len(bad)))
    return rows


def run2(keys, verbose=True):
    r1 = run(keys, verbose=False)
    return run(keys, verbose=verbose, travel=[L['travel'] for L in r1])


if __name__ == '__main__':
    run2(KEYMOD.KEYS)
