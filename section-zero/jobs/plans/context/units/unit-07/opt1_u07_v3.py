#!/usr/bin/env python3
"""Unit 7 v3b: re-fit the AFTER-B068.1 homes space (P7/P8) after fresh_check_v3.md (P7/P8 OFF: one-sided 0.42, brick/stone mixed).
Free (bounded): the three material sector angles phi_m, the in-material spread, per-home offsets (+-10 deg), camera orbit. Equation as
spec_u07_v3.py. Objective on exact projected geometry (geom_u07_v3.py): heads >= 12 px clear of every foreign shaft/head, all in frame,
view >= 35 deg, cabin-cottage >= 160 px; screen one-sidedness |mean unit(tip - origin)| <= 0.22; each material's tips form one screen
cluster (max angular spread within a material <= 70 deg) and the three clusters do not interleave. Seeded rng 9307."""
import os, sys, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import geom_u07_v3 as G
MAT = ['wood'] * 4 + ['brick'] * 4 + ['stone'] * 4 + ['brick']
def S_for(p):
    os.environ['U07V3_P'] = json.dumps(p); import importlib, spec_u07_v3 as S; importlib.reload(S); return S
def cam_from(az, el, dist, center=(0.3, 0, 0)):
    a, e = math.radians(az), math.radians(el); return {'loc': list(np.array(center) + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])), 'look': list(center), 'lens': 32}
def score(p, c):
    S = S_for(p); arr = S.arrows(8); r = G.analyse(arr, cam_from(*c)); O = np.array(r['origin'])
    T = np.array([r['tips'][a['name']] for a in arr]); U = (T - O) / np.linalg.norm(T - O, axis=1)[:, None]
    side = float(np.linalg.norm(U.mean(0))); ang = np.degrees(np.arctan2(-U[:, 1], U[:, 0]))
    spread = 0.0; cen = {}
    for m in ('wood', 'brick', 'stone'):
        idx = [i for i in range(13) if MAT[i] == m]; v = U[idx].mean(0); cen[m] = math.degrees(math.atan2(-v[1], v[0]))
        d = [abs((ang[i] - cen[m] + 180) % 360 - 180) for i in idx]; spread = max(spread, max(d) * 2)
    # interleave: every tip nearer (angle) to its own centre than to another material's centre
    inter = sum(1 for i in range(13) if min(abs((ang[i] - cen[m] + 180) % 360 - 180) for m in cen) < abs((ang[i] - cen[MAT[i]] + 180) % 360 - 180) - 1e-6)
    pr = np.linalg.norm(T[0] - T[8]); pen = (40 if not r['inframe'] else 0) + max(0, 35 - r['view']) * 3 + max(0, 34 - r['tipsep']) * 1.5
    pen += max(0, side - 0.22) * 120 + max(0, spread - 70) * 0.5 + inter * 15 + max(0, 160 - pr) * 0.5
    return min(r['head_clear'], 20) - pen, dict(clear=r['head_clear'], worst=r['worst'], view=r['view'], sep=r['tipsep'], side=round(side, 3), spread=round(spread), inter=inter, pair=round(float(pr)))
if __name__ == '__main__':
    rng = np.random.default_rng(9307); p = json.load(open('chk_u07_v3.json')); cam1 = p['cam1']
    v = np.array(cam1['loc']) - np.array(cam1['look']); d = np.linalg.norm(v); c = [math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(v[2] / d)), d]
    p['sector'] = {'wood': 345, 'brick': 95, 'stone': 185}; p['jit1'] = [0.0] * 13; p['spread'] = 24; p['th0b'] = 60.0; p['th1b'] = 35.0
    cur, info = score(p, c); best = (cur, json.loads(json.dumps(p)), list(c), info); N = int(os.environ.get('ITERS', 600))
    for it in range(N):
        q = json.loads(json.dumps(p)); c2 = list(c); k = rng.integers(0, 4)
        if k == 0: c2[0] += rng.normal(0, 8); c2[1] = float(np.clip(c2[1] + rng.normal(0, 5), -30, 35)); c2[2] = float(np.clip(c2[2] + rng.normal(0, .3), 5.8, 9.5))
        elif k == 1: m = ['wood', 'brick', 'stone'][rng.integers(0, 3)]; q['sector'][m] = float((q['sector'][m] + rng.normal(0, 15)) % 360)
        elif k == 2:
            if rng.random() < .5: q['spread'] = float(np.clip(q['spread'] + rng.normal(0, 3), 14, 34))
            else: q['th0b'] = float(np.clip(q['th0b'] + rng.normal(0, 4), 45, 80)); q['th1b'] = float(np.clip(q['th1b'] + rng.normal(0, 4), 15, 50))
        else: i = int(rng.integers(0, 13)); q['jit1'][i] = float(np.clip(q['jit1'][i] + rng.normal(0, 4), -10, 10))
        val, inf = score(q, c2)
        if val >= cur or rng.random() < math.exp((val - cur) / max(.05, 3 * (1 - it / N))):
            p, c, cur = q, c2, val
            if val > best[0]: best = (val, json.loads(json.dumps(q)), list(c2), inf); print(it, round(val, 2), inf, flush=True)
    p = best[1]; p['cam1'] = cam_from(*best[2]); p.setdefault('metrics', {})['h1'] = best[3]
    json.dump(p, open('chk_u07_v3.json', 'w'), indent=1); print('WROTE', best[3], p['sector'], p['spread'])
