"""Round 2 feasibility of one continuous camera through the key frames, measured in the picture.

Path model: a C1 cubic Hermite through the key positions (time-parameterised). The speed at each key is scale-aware:
its nearest-surface distance (0.5th percentile of the sampled surfaces in view) times the mean log-rate of its two legs,
so that a move away from or toward a surface is exponential (slow near it, fast far from it) and no key is a stop.
Heading and pitch are interpolated the same way (unwrapped angles, Catmull-Rom tangents); the lens on its log.
Per leg, sampled at 30 fps: peak yaw and pitch rates (deg/s), and the image speed of what is in frame: the 95th
percentile, over the sampled surface points inside the frame, of their screen motion (px/s at 1920x1080), and its peak
over the leg. Caps (shot plan 2.5 and review-keyframes-v1 section 7): yaw 8 deg/s design target (10 only for an orbit round
a centred subject); background image speed 700 px/s.
Run: python3 path_check.py  (needs ../measure.json and ../points.npz from export_points.py)
"""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, '..', 'measure.json')))
PTS = np.load(os.path.join(HERE, '..', 'points.npz'))
NO_DECK = set(range(22, 32))           # the rewind: Act 3 and the newborn cloud have no deck
OFFICE = set(range(24, 30)); ROOMS = {1, 11, 12, 13, 14, 34, 35}


def secs(t):
    m, s = t.split(':'); return int(m) * 60 + float(s)


keys = sorted(M, key=lambda k: secs(M[k]['t']))
K = [dict(id=int(k[2:]), t=secs(M[k]['t']), p=np.array(M[k]['pos'], float), yaw=M[k]['bearing'], pitch=M[k]['pitch'], lens=M[k]['lens']) for k in keys]


def fwd(yaw, pitch):
    b, p = math.radians(yaw), math.radians(pitch)
    return np.array([math.cos(p) * math.sin(b), math.cos(p) * math.cos(b), math.sin(p)])


def points_for(ids):
    g = [PTS['city']]
    if not (set(ids) <= NO_DECK):
        g.append(PTS['deck'])
    if set(ids) & ROOMS:
        g.append(PTS['rooms'])
    if set(ids) & OFFICE:
        g.append(PTS['office'])
    return np.concatenate(g)


def project(P, cam, yaw, pitch, lens):
    f = fwd(yaw, pitch)
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = P - cam
    z = d @ f
    x = d @ r; y = d @ u
    fx = 1920 * lens / 36.0
    with np.errstate(divide='ignore', invalid='ignore'):
        sx = 960 + fx * x / z; sy = 540 - fx * y / z
    ok = (z > 0.3) & (sx >= 0) & (sx < 1920) & (sy >= 0) & (sy < 1080)
    return sx, sy, z, ok


def near_scale(k):
    P = points_for([k['id']])
    sx, sy, z, ok = project(P, k['p'], k['yaw'], k['pitch'], k['lens'])
    zz = np.linalg.norm(P[ok] - k['p'], axis=1)
    return float(np.percentile(zz, 0.5)) if len(zz) > 20 else 50.0


for k in K:
    k['s'] = near_scale(k)
# unwrap headings
for a, b in zip(K[:-1], K[1:]):
    d = (b['yaw'] - a['yaw'] + 540) % 360 - 180
    b['yaw_u'] = a.get('yaw_u', a['yaw']) + d
K[0]['yaw_u'] = K[0]['yaw']
# leg rates and key velocities
legs = []
for a, b in zip(K[:-1], K[1:]):
    T = b['t'] - a['t']; L = np.linalg.norm(b['p'] - a['p'])
    ratio = max(a['s'], b['s']) / max(min(a['s'], b['s']), 1e-3)
    rate = abs(math.log(ratio)) / T if ratio > 1.5 else (L / T) / math.sqrt(a['s'] * b['s'])
    legs.append(dict(T=T, L=L, rate=rate))
for i, k in enumerate(K):
    rs = [legs[j]['rate'] for j in (i - 1, i) if 0 <= j < len(legs)]
    vmax = max(legs[j]['L'] / legs[j]['T'] for j in (i - 1, i) if 0 <= j < len(legs))
    if 0 < i < len(K) - 1:
        dvec = K[i + 1]['p'] - K[i - 1]['p']
    elif i == 0:
        dvec = K[1]['p'] - K[0]['p']
    else:
        dvec = K[-1]['p'] - K[-2]['p']
    n = np.linalg.norm(dvec)
    k['v'] = (dvec / n if n > 1e-6 else np.zeros(3)) * min(k['s'] * np.mean(rs), 1.5 * vmax)
    for q in ('yaw_u', 'pitch'):
        if 0 < i < len(K) - 1:
            k['d' + q] = (K[i + 1][q] - K[i - 1][q]) / (K[i + 1]['t'] - K[i - 1]['t'])
        else:
            j = 1 if i == 0 else len(K) - 1
            k['d' + q] = (K[j][q] - K[j - 1][q]) / (K[j]['t'] - K[j - 1]['t'])
    k['dlog'] = 0.0


def herm(p0, p1, m0, m1, u):
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return h00 * p0 + h10 * m0 + h01 * p1 + h11 * m1


rows = []
for li, (a, b) in enumerate(zip(K[:-1], K[1:])):
    T = legs[li]['T']; L = legs[li]['L']
    m0 = a['v'] * T; m1 = b['v'] * T
    for m in (m0, m1):
        nm = np.linalg.norm(m)
        if nm > 2.0 * L and nm > 0:
            m *= 2.0 * L / nm
    P = points_for([a['id'], b['id']])
    n = max(2, int(round(T * 30)))
    us = np.linspace(0, 1, n + 1)
    st = []
    for u in us:
        st.append(dict(p=herm(a['p'], b['p'], m0, m1, u), yaw=herm(a['yaw_u'], b['yaw_u'], a['dyaw_u'] * T, b['dyaw_u'] * T, u),
                       pitch=herm(a['pitch'], b['pitch'], a['dpitch'] * T, b['dpitch'] * T, u),
                       lens=math.exp((1 - (3 * u * u - 2 * u ** 3)) * math.log(a['lens']) + (3 * u * u - 2 * u ** 3) * math.log(b['lens']))))
    dt = T / n
    yr = max(abs(s2['yaw'] - s1['yaw']) / dt for s1, s2 in zip(st[:-1], st[1:]))
    pr = max(abs(s2['pitch'] - s1['pitch']) / dt for s1, s2 in zip(st[:-1], st[1:]))
    vmax = max(np.linalg.norm(s2['p'] - s1['p']) / dt for s1, s2 in zip(st[:-1], st[1:]))
    sub = P[np.random.default_rng(li).choice(len(P), min(len(P), 30000), replace=False)]
    sp = []
    for s1, s2 in zip(st[:-1:2], st[1::2]):
        x1, y1, z1, ok1 = project(sub, s1['p'], s1['yaw'], s1['pitch'], s1['lens'])
        x2, y2, z2, ok2 = project(sub, s2['p'], s2['yaw'], s2['pitch'], s2['lens'])
        ok = ok1 & ok2
        if ok.sum() < 20:
            continue
        v = np.hypot(x2[ok] - x1[ok], y2[ok] - y1[ok]) / dt
        sp.append(float(np.percentile(v, 95)))
    img = max(sp) if sp else float('nan')
    flag = []
    if yr > 8.0:
        flag.append('yaw')
    if img > 700:
        flag.append('img')
    rows.append(('KF%02d->KF%02d' % (a['id'], b['id']), T, L, vmax, a['s'], b['s'], yr, pr, img, ' '.join(flag) or 'ok'))
print('| Leg | dt s | travel m | peak m/s | near A m | near B m | peak yaw deg/s | peak pitch deg/s | image speed p95 px/s (peak) | flag |')
print('|---|---|---|---|---|---|---|---|---|---|')
for r in rows:
    print('| %s | %.1f | %.0f | %.0f | %.1f | %.1f | %.1f | %.1f | %.0f | %s |' % r)
