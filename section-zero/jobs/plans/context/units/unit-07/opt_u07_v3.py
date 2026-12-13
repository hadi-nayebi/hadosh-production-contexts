#!/usr/bin/env python3
"""Fit the Unit 7 v3 homes local space so every one of the 13 heads is fully visible and the space opens all round.
Equation fixed (spec_u07_v3.py): theta from floor-area rank (data), phi = age-rank angle + offset (h=0) or material sector + offset (h=1).
Free, bounded: per-home phi offset (+-24 deg h=0, +-14 deg h=1), per-home length 1.35-2.0 (cottage = cabin length, cabin/cottage offsets
coupled: cottage = cabin + COTT so they 'land close'), camera orbit (az/el/dist). Objective on the exact projected Blender geometry
(geom_u07_v3.py): maximise the smallest head clearance (head footprint to every foreign shaft edge and head), subject to: all heads in
frame, no arrow within VIEW deg of the view ray, tips >= 34 px apart, cabin-cottage tips 30-110 px (h=0) / >= 160 px (h=1), max angular gap
of tips round the origin <= GAPMAX deg (all-round). Seeded random local search (rng 7307), reproducible. Writes chk_u07_v3.json."""
import os, sys, json, math, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import geom_u07_v3 as G
VIEW = float(os.environ.get('VIEW', 32)); GAPMAX = float(os.environ.get('GAPMAX', 100)); ITERS = int(os.environ.get('ITERS', 500))
def S_for(p):
    os.environ['U07V3_P'] = json.dumps(p); import importlib, spec_u07_v3 as S; importlib.reload(S); return S
def penal(arr, cam, h):
    r = G.analyse(arr, cam)
    pr = np.linalg.norm(np.array(r['tips']['timber cabin']) - np.array(r['tips']['stone cottage']))
    pen = 0.0
    if not r['inframe']: pen += 40
    pen += max(0, VIEW - r['view']) * 3 + max(0, 34 - r['tipsep']) * 1.5 + max(0, r['gap'] - GAPMAX) * 0.6
    pen += (max(0, 30 - pr) + max(0, pr - 110)) * 1.0 if h == 0 else max(0, 160 - pr) * 0.5
    return min(r['head_clear'], 24) - pen, r, pr
def cam_from(center, az, el, dist, lens=32):
    a, e = math.radians(az), math.radians(el); return {'loc': list(np.array(center) + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])), 'look': list(center), 'lens': lens}
def fit(h, p0, n_rep, start_cam, rng):
    p = json.loads(json.dumps(p0)); key = 'jit0' if h == 0 else 'jit1'; lim = 24 if h == 0 else 14
    S = S_for(p); 
    if key not in p: p[key] = [float(x) for x in (S.JIT if h == 0 else S.JIT1)]
    if 'len' not in p: p['len'] = [float(x) for x in S.LEN]
    az, el, dist = start_cam; center = [0.3, 0.0, 0.0]
    def evalp(pp, az, el, dist):
        S = S_for(pp); return penal(S.arrows(n_rep), cam_from(center, az, el, dist), h)
    cur, r, pr = evalp(p, az, el, dist); best = (cur, json.loads(json.dumps(p)), (az, el, dist), r, pr)
    for it in range(ITERS):
        q = json.loads(json.dumps(p)); a2, e2, d2 = az, el, dist; k = rng.integers(0, 4)
        if k == 0: a2 += rng.normal(0, 6); e2 = float(np.clip(e2 + rng.normal(0, 4), -25, 35)); d2 = float(np.clip(d2 + rng.normal(0, 0.3), 5.8, 9.5))
        else:
            i = int(rng.integers(0, 13))
            if i == 8: i = 0
            if k in (1, 2):
                base = (S_for(p0).JIT if h == 0 else np.zeros(13))[i] if False else 0
                q[key][i] = float(np.clip(q[key][i] + rng.normal(0, 6), -lim if h else -lim, lim if h else lim)) if h else float(np.clip(q[key][i] + rng.normal(0, 6), -lim, lim))
            elif os.environ.get('FIXLEN'): q[key][i] = float(np.clip(q[key][i] + rng.normal(0, 3), -lim, lim))
            else: q['len'][i] = float(np.clip(q['len'][i] + rng.normal(0, 0.12), 1.35, 2.0))
            if h == 0: q['jit0'][8] = q['jit0'][0] + q.get('cott', 30)
            q['len'][8] = q['len'][0]
        v, r2, pr2 = evalp(q, a2, e2, d2)
        if v >= cur or rng.random() < math.exp((v - cur) / max(0.05, 2.0 * (1 - it / ITERS))):
            p, az, el, dist, cur = q, a2, e2, d2, v
            if v > best[0]: best = (v, json.loads(json.dumps(q)), (az, el, dist), r2, pr2); print(h, it, round(v, 2), 'clear', r2['head_clear'], r2['worst'], 'view', r2['view'], 'gap', r2['gap'], 'sep', r2['tipsep'], 'pair', round(pr2), flush=True)
    return best
if __name__ == '__main__':
    rng = np.random.default_rng(7307)
    p = {'th0': 30, 'th1': 80, 'seed': 1307, 'lseed': 17, 'cott': 30}
    S = S_for(p); p['jit0'] = [float(x) for x in S.JIT]; p['len'] = [float(x) for x in S.LEN]; s0, s1 = (-60, 22, 7.4), (-55, -8, 7.4)
    if os.environ.get('CONT') and os.path.exists('chk_u07_v3.json'):   # continue from the last fit (camera recovered from its orbit)
        p = json.load(open('chk_u07_v3.json')); rng = np.random.default_rng(int(os.environ['CONT']))
        def orb(c): v = np.array(c['loc']) - np.array(c['look']); d = np.linalg.norm(v); return (math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(v[2] / d)), d)
        s0, s1 = orb(p.pop('cam0')), orb(p.pop('cam1')); p.pop('metrics', None)
    b0 = fit(0, p, 1, s0, rng); p = b0[1]
    if os.environ.get('ONLY0'): b1 = (0, p, s1, *penal(S_for(p).arrows(8), cam_from([0.3, 0, 0], *s1), 1)[1:])
    else: b1 = fit(1, p, 8, s1, rng)
    p = b1[1]
    p['cam0'] = cam_from([0.3, 0, 0], *b0[2]); p['cam1'] = cam_from([0.3, 0, 0], *b1[2])
    p['metrics'] = {'h0': {k: b0[3][k] for k in ('head_clear', 'worst', 'view', 'gap', 'tipsep')} | {'pair_px': round(float(b0[4]))}, 'h1': {k: b1[3][k] for k in ('head_clear', 'worst', 'view', 'gap', 'tipsep')} | {'pair_px': round(float(b1[4]))}}
    json.dump(p, open('chk_u07_v3.json', 'w'), indent=1); print('WROTE', p['metrics'])
