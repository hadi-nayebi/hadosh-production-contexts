#!/usr/bin/env python3
"""Search seeds + camera for the Unit 7 v3 homes local space (spec_u07_v3.py) on the exact projected Blender geometry (geom_u07_v3.py).
Hard constraints per basis (h=0 for P1-P6, h=1 for P7-P8): every head >= CLEAR px from every foreign shaft edge and foreign head, all heads
inside the frame, no arrow within 32 deg of the view ray; cabin/cottage pair: two heads >= 30 px apart (h=0, 'land close') and >= 150 px
(h=1, 'pull apart'). Score: smallest max angular gap of the tips round the origin (all-round opening) + head clearance.
Writes chk_u07_v3.json."""
import os, sys, json, math, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import geom_u07_v3 as G
CLEAR = float(os.environ.get('CLEAR', 10)); VIEW = float(os.environ.get('VIEW', 30))
def build(p):
    os.environ['U07V3_P'] = json.dumps(p)
    import importlib, spec_u07_v3 as S; importlib.reload(S); return S
def cams(center):
    for az in range(-150, -20, 10):
        for el in (-14, -4, 6, 16, 26):
            for dist in (6.4, 7.4, 8.4):
                a, e = math.radians(az), math.radians(el)
                yield {'loc': list(center + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])), 'look': list(center), 'lens': 32}
def best_cam(S, h, n_rep, pair_min, pair_max):
    arr = S.arrows(n_rep); tips = np.array([np.array(a['dir']) * a['len'] for a in arr]); center = (tips.max(0) + tips.min(0)) / 2 * 0.6
    best = None
    for c in cams(center):
        # cheap prefilter on tips
        tp, z = G.proj(tips, c['loc'], c['look'], c['lens'])
        if (z < 0.5).any() or tp[:, 0].min() < 215 or tp[:, 0].max() > 1215 or tp[:, 1].min() < 72 or tp[:, 1].max() > 652: continue
        pr = np.linalg.norm(tp[0] - tp[8])
        if pr < pair_min or pr > pair_max: continue
        r = G.analyse(arr, c)
        if not r['inframe'] or r['view'] < VIEW or r['head_clear'] < CLEAR or r['tipsep'] < 30: continue
        sc = -r['gap'] + min(r['head_clear'], 30) * 0.8 + min(r['tipsep'], 60) * 0.3
        if best is None or sc > best[0]: best = (sc, c, r)
    return best
if __name__ == '__main__':
    top = None; N = 0
    grid = [(th0, th1, seed, ls, cott) for th0 in (30, 38) for th1 in (72, 86) for seed in range(1300, 1316) for ls in (17, 23, 31) for cott in (28, 40)]
    rng = np.random.default_rng(5); rng.shuffle(grid)
    for th0, th1, seed, ls, cott in grid[:int(os.environ.get('NTRY', 120))]:
        p = {'th0': th0, 'th1': th1, 'seed': seed, 'lseed': ls, 'cott': cott}; S = build(p); N += 1
        b0 = best_cam(S, 0, 1, 30, 110)
        if not b0: continue
        b1 = best_cam(S, 1, 8, 150, 900)
        if not b1: continue
        sc = b0[0] + b1[0]
        if top is None or sc > top[0]:
            top = (sc, p, b0, b1); print(N, round(sc, 1), p, 'h0', {k: b0[2][k] for k in ('gap', 'head_clear', 'worst', 'view', 'tipsep')}, 'h1', {k: b1[2][k] for k in ('gap', 'head_clear', 'worst', 'view', 'tipsep')}, flush=True)
    if top:
        p = dict(top[1]); p['cam0'] = top[2][1]; p['cam1'] = top[3][1]; p['metrics'] = {'h0': {k: top[2][2][k] for k in ('gap', 'head_clear', 'worst', 'view', 'tipsep')}, 'h1': {k: top[3][2][k] for k in ('gap', 'head_clear', 'worst', 'view', 'tipsep')}}
        json.dump(p, open('chk_u07_v3.json', 'w'), indent=1); print('WROTE', p)
    else: print('NO SOLUTION')
