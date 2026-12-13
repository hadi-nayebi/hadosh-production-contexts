#!/usr/bin/env python3
"""Unit 7 v2 3D local-space specs from seeded data (ChatGPT intake home_space.py HOMES; locked B067 'Same size, same age' -> stone cottage =
timber cabin 48 m2 / 75 yr). Each home's direction is an equation of its numbers, around the house direction F (the bundle arrives along F
from the shared far origin, then each arrow bends near the local origin into its own 3D direction):
  d_i = cos(theta_i) F + sin(theta_i) (cos(phi_i) U + 0.75 sin(phi_i) V)
  theta_i = 22 deg + 46 deg * rank(floor area_i)/12                  (bigger homes lean further from plain 'house')
  phi_i   = 360 deg * rank(age_i)/13 + jitter_i            before B068.1 (h=0)
  phi_i   = SECTOR[material_i] + 33 deg * (rank of age within material - centre) after B068.1 (h=1): the third number, material, turns
            wood / brick / stone into three sectors, so the cabin and cottage pull apart and same-material homes point together.
U = up, V = depth (squashed 0.75 so no arrow points at the camera). Cottage = cabin data: at h=0 it differs only by a 9 deg seeded nudge."""
import json, math, os, numpy as np
HOMES = [('timber cabin', 48, 75, 'wood'), ('wood bungalow', 92, 32, 'wood'), ('frame farmhouse', 185, 115, 'wood'), ('timber lodge', 260, 22, 'wood'),
         ('brick terrace', 78, 110, 'brick'), ('brick duplex', 152, 45, 'brick'), ('brick villa', 227, 84, 'brick'), ('brick townhouse', 101, 12, 'brick'),
         ('stone cottage', 48, 75, 'stone'), ('stone farmhouse', 174, 94, 'stone'), ('stone manor', 284, 135, 'stone'), ('stone courtyard house', 135, 56, 'stone'),
         ('brick home 13', 248, 100, 'brick')]
INK = {'wood': (237, 197, 136), 'brick': (227, 146, 170), 'stone': (148, 199, 204)}; CREAM = (226, 196, 146)
F = np.array([1.0, 0, 0]); U = np.array([0, 0, 1.0]); V = np.array([0, 1.0, 0])
def rank(vals): o = sorted(range(len(vals)), key=lambda i: (vals[i], i)); r = [0] * len(vals); [r.__setitem__(i, k) for k, i in enumerate(o)]; return r
RA = rank([h[1] for h in HOMES]); RG = rank([h[2] for h in HOMES]); RA[8] = RA[0]; RG[8] = RG[0]
rng = np.random.default_rng(1307); JIT = rng.uniform(-9, 9, 13); JIT[8] = JIT[0] + 30   # cottage turns 30 deg from the cabin: same numbers land close, but two visible heads (v2 fresh check: 19 px read as one)
SECTOR = {'wood': 345, 'brick': 95, 'stone': 185}   # wood up, brick into depth, stone down (none toward the camera)
def phi(i, h):
    if not h: return 360 * RG[i] / 13 + JIT[i]
    m = HOMES[i][3]; same = [j for j in range(13) if HOMES[j][3] == m]; k = sorted(same, key=lambda j: (HOMES[j][2], j)).index(i)
    return SECTOR[m] + 33 * (k - (len(same) - 1) / 2)
def d3(i, h):
    t = math.radians(22 + 46 * RA[i] / 12); p = math.radians(phi(i, h))
    v = math.cos(t) * F + math.sin(t) * (math.cos(p) * U + 0.75 * math.sin(p) * V); return list(v / np.linalg.norm(v))
def dirs(h): return [d3(i, h) for i in range(13)]
LEN = list(np.random.default_rng(17).uniform(1.35, 2.05, 13)); LEN[8] = LEN[0]   # seeded per-home length (other numbers); seed 17 chosen by search: every two tips >= 41 px apart, no arrow within 36 deg of the view ray, pair 19 px -> 255 px on screen at h=0 and h=1
CAMJ = {'loc': [3.289356577417524, -6.015207759589101, 1.128713154835047], 'look': [1.1, 0.0, 0.0], 'lens': 32}   # az -70, el 10, dist 6.5; no arrow within 34 deg of the view ray
def spec(n):
    hi = {0, 10} if n in (1, 2) else ({0, 8} if n in (3, 4, 5, 7) else set()); h = 1 if n in (7, 8) else 0; D = dirs(h)
    arr = []
    for i, (nm, *_, m) in enumerate(HOMES):
        col = INK[m] if n in (6, 7, 8) else CREAM; al = 1.0
        if n in (1, 2, 3, 4, 5): al = 1.6 if i in hi else 1.1
        if n == 7: al = 1.6 if i in hi else 0.6
        if n in (1, 2, 3, 4, 5) and i in hi: col = (255, 232, 186)
        arr.append({'name': nm, 'dir': D[i], 'len': LEN[i], 'col': col, 'alpha': al, 'w': 0.03 if i in hi else 0.024, 'far_off': [float(JIT[i]) / 9, 0]})
    cam = dict(CAMJ)
    if n == 8: cam['loc'] = [4.147, -4.962, 0.419]; cam['look'] = [0.8, 0.0, 0.0]   # v2c fresh check: a brick head hid behind a stone shaft (3 px); search over orbit (az -56, el 4): every head >=11 px off every shaft, tips >=26 px apart, material centres >=181 px apart
    if n == -8: cam['loc'] = [6.217, -2.954, 1.042]   # camera orbits ~40 deg (az -30, el 10) so the three material sectors separate on screen (centres >=225 px apart, no arrow within 30 deg of the view ray)
    if n == 7: cam['loc'] = [2.126, -5.819, -1.042]   # v2b: view from slightly below (az -80, el -10) so no head sits on another shaft (search: tips >=26 px apart, >=15 px off every shaft; was 4 px)
    if n == 2: cam['loc'] = list(np.array(cam['look']) + (np.array(cam['loc']) - np.array(cam['look'])) * 0.9)
    s = {'arrows': arr, 'cam': cam, 'samples': 16, 'bundle': list(F)}
    if n == 5: s['extra'] = [{'name': 'material', 'from': [0, 0, 0], 'to': list(np.array([-0.5, 0.25, 0.83]) * 1.75), 'col': (214, 240, 236), 'w': 0.032, 'head': 0.2}]
    if n == 7:
        A = np.array(D[0]) * LEN[0]; B = np.array(D[8]) * LEN[8]; x = (A + B) / 2 + np.array([0.35, 0, 0])
        s['extra'] = [{'name': 'split', 'from': list(x + (A - x) * 0.7), 'to': list(x + (B - x) * 0.7), 'col': (240, 240, 246), 'w': 0.014, 'head': 0.13, 'double': True}]
    return s
if __name__ == '__main__':
    os.makedirs('/home/hatch/workspace/section-zero/polish/plans/context/units/unit-07/render_v2', exist_ok=True)
    for n in (1, 2, 3, 4, 5, 6, 7, 8): json.dump(spec(n), open(f'/home/hatch/workspace/section-zero/polish/plans/context/units/unit-07/render_v2/spec_p{n:02d}.json', 'w'))
    print('specs ok')
