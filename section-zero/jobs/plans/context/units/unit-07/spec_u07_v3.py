#!/usr/bin/env python3
"""Unit 7 v3 homes local space (P1-P8). Same seeded data and same equation family as spec_u07_v2.py (cottage = cabin 48 m2 / 75 yr),
changed so the local space opens ALL ROUND in 3D instead of a one-sided forward fan (v2d fresh check risk 1 + task 2026-12-13 10:18):
  d_i = cos(theta_i) F + sin(theta_i) (cos(phi_i) U + sin(phi_i) V)          (V no longer squashed: full circle round F)
  theta_i = TH0 + TH1 * rank(floor area_i)/12                                (v2: 22 + 46 -> v3 wider, so the biggest homes lean past
                                                                             side-on and the bundle opens round the origin, not one way)
  phi_i   = 360 * rank(age_i)/13 + jitter_i        before B068.1 (h=0)
  phi_i   = SECTOR[material] + SPREAD * (rank of age within material - centre)   after B068.1 (h=1)
Bundle still arrives along F from the shared far origin and each arrow bends near the local origin (cubic Bezier, tangent F at L, tangent
d_i at its straight run) -> blender_u07_v3.py. Seeds and camera chosen by search_u07_v3.py (every head fully clear of every other shaft
and head, all tips in frame, no arrow within 32 deg of the view ray, largest angular gap of tips round the origin on screen small).
Parameters are read from chk_u07_v3.json (written by the search) so the spec is reproducible."""
import json, math, os, numpy as np
import spec_u07_v2 as S2
H_ = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H_, 'render_v3')
HOMES, INK, CREAM, F, U, V, RA, RG = S2.HOMES, S2.INK, S2.CREAM, S2.F, S2.U, S2.V, S2.RA, S2.RG
P = json.load(open(os.path.join(H_, 'chk_u07_v3.json'))) if os.path.exists(os.path.join(H_, 'chk_u07_v3.json')) and not os.environ.get('U07V3_P') else json.loads(os.environ.get('U07V3_P', '{}'))
TH0, TH1 = P.get('th0', 30), P.get('th1', 80); SEED = P.get('seed', 1307); LSEED = P.get('lseed', 17); SPREAD = P.get('spread', 30)
SECTOR = P.get('sector', {'wood': 345, 'brick': 95, 'stone': 185})
rng = np.random.default_rng(SEED); JIT = rng.uniform(-12, 12, 13); JIT[8] = JIT[0] + P.get('cott', 30)   # cottage = cabin numbers; seeded turn keeps two visible heads
LEN = list(np.random.default_rng(LSEED).uniform(1.35, 2.0, 13)); LEN[8] = LEN[0]
if 'jit0' in P: JIT = np.array(P['jit0'], float)   # fitted offsets (opt_u07_v3.py), bounded +-24 deg round the age-rank angle
if 'len' in P: LEN = list(P['len'])
JIT1 = np.array(P.get('jit1', [0.0] * 13), float)   # fitted offsets after B068.1, bounded +-14 deg inside each material sector
def phi(i, h):
    if not h: return 360 * RG[i] / 13 + JIT[i]
    m = HOMES[i][3]; same = [j for j in range(13) if HOMES[j][3] == m]; k = sorted(same, key=lambda j: (HOMES[j][2], j)).index(i)
    return SECTOR[m] + SPREAD * (k - (len(same) - 1) / 2) + JIT1[i]
def d3(i, h):
    t = math.radians((TH0 + TH1 * RA[i] / 12) if not h else (P.get('th0b', TH0) + P.get('th1b', TH1) * RA[i] / 12)); p = math.radians(phi(i, h))   # v3b: after B068.1 the lean from 'house' narrows to th0b..th0b+th1b so material (phi) decides the direction
    v = math.cos(t) * F + math.sin(t) * (math.cos(p) * U + math.sin(p) * V); return list(v / np.linalg.norm(v))
def dirs(h): return [d3(i, h) for i in range(13)]
def arrows(n):
    hi = {0, 10} if n in (1, 2) else ({0, 8} if n in (3, 4, 5, 7) else set()); h = 1 if n in (7, 8) else 0; D = dirs(h); arr = []
    for i, (nm, *_, m) in enumerate(HOMES):
        col = INK[m] if n in (6, 7, 8) else CREAM; al = 1.0
        if n in (1, 2, 3, 4, 5): al = 1.6 if i in hi else 1.1
        if n == 7: al = 1.6 if i in hi else 0.6
        if n in (1, 2, 3, 4, 5) and i in hi: col = (255, 232, 186)
        arr.append({'name': nm, 'dir': D[i], 'len': LEN[i], 'col': col, 'alpha': al, 'w': 0.03 if i in hi else 0.024, 'far_off': [float(np.clip(JIT[i], -24, 54)) / 24, 0]})
    return arr
def cam(n):
    key = 'cam1' if n in (7, 8) else 'cam0'; c = dict(P.get(key, S2.CAMJ))
    if n == 2: c['loc'] = list(np.array(c['look']) + (np.array(c['loc']) - np.array(c['look'])) * 0.92)
    return c
def spec(n):
    D = dirs(1 if n in (7, 8) else 0); s = {'arrows': arrows(n), 'cam': cam(n), 'samples': 24, 'bundle': list(F), 'lit': True}
    if n == 5:
        md = np.array(P.get('mat_dir', [-0.5, 0.25, 0.83])); md = md / np.linalg.norm(md)
        s['extra'] = [{'name': 'material', 'from': [0, 0, 0], 'to': list(md * 1.75), 'col': (214, 240, 236), 'w': 0.032, 'head': 0.2}]
    if n == 7 and not P.get('split_marker', False): return s   # v3b: the long split marker crossed the origin and other shafts in the re-fitted space; the cabin/cottage props at opposite ends carry 'pull apart'
    if n == 7:
        A = np.array(D[0]) * LEN[0]; B = np.array(D[8]) * LEN[8]; x = (A + B) / 2 + np.array(P.get('split_off', [0.35, 0, 0]))
        s['extra'] = [{'name': 'split', 'from': list(x + (A - x) * 0.7), 'to': list(x + (B - x) * 0.7), 'col': (240, 240, 246), 'w': 0.014, 'head': 0.13, 'double': True}]
    return s
if __name__ == '__main__':
    os.makedirs(R, exist_ok=True)
    for n in range(1, 9): json.dump(spec(n), open(os.path.join(R, f'spec_p{n:02d}.json'), 'w'))
    print('v3 specs ok', P)
