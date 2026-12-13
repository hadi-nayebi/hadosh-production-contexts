#!/usr/bin/env python3
"""Unit 7 v2 3D panel specs from seeded data (ChatGPT intake home_space.py HOMES; locked B067 -> stone cottage = timber cabin 48 m2 / 75 yr).
Directions are equations of the data: d_i = normalize(0.6*F + 0.55*area_z*E1 + 0.55*age_z*E2 + m_i*E3 + j_i), F = bundle direction
(the shared house direction arriving from the far origin), E1 floor area, E2 age (both in the local floor), E3 = third number
(material: wood +1 / brick 0 / stone -1, scaled by h), j_i = seeded small jitter (other properties). Writes /tmp/u07v2/spec_pNN.json."""
import json, math, os, numpy as np
HOMES = [('timber cabin', 48, 75, 'wood'), ('wood bungalow', 92, 32, 'wood'), ('frame farmhouse', 185, 115, 'wood'), ('timber lodge', 260, 22, 'wood'),
         ('brick terrace', 78, 110, 'brick'), ('brick duplex', 152, 45, 'brick'), ('brick villa', 227, 84, 'brick'), ('brick townhouse', 101, 12, 'brick'),
         ('stone cottage', 48, 75, 'stone'), ('stone farmhouse', 174, 94, 'stone'), ('stone manor', 284, 135, 'stone'), ('stone courtyard house', 135, 56, 'stone'),
         ('brick home 13', 248, 100, 'brick')]
INK = {'wood': (237, 197, 136), 'brick': (227, 146, 170), 'stone': (148, 199, 204)}; CREAM = (226, 196, 146)
F = np.array([1.0, 0, 0]); E3 = np.array([0.15, -0.8, 0.58]); E3 /= np.linalg.norm(E3)   # third number (material) = normal of the local (area, age) floor
E1 = np.array([0, 0, 1.0]) - E3[2] * E3; E1 /= np.linalg.norm(E1); E2 = np.cross(E3, E1)
# v2b: the third number must split pairs in the PICTURE: E3 = screen-up of the fitted camera (cam (3.55,-6.54,1.77) -> look (0.96,0.22,0.23)),
# area/age floor = the two directions orthogonal to it (E1 kept as close as possible to the old one)
_f = np.array([0.96 - 3.55, 0.22 + 6.54, 0.23 - 1.77]); _f /= np.linalg.norm(_f); _r = np.cross(_f, [0, 0, 1]); _r /= np.linalg.norm(_r)
E3 = np.cross(_r, _f); E3 /= np.linalg.norm(E3)
E1 = _r * 0.8 + _f * 0.6; E1 -= (E1 @ E3) * E3; E1 /= np.linalg.norm(E1); E2 = np.cross(E3, E1)
a = np.array([h[1] for h in HOMES], float); g = np.array([h[2] for h in HOMES], float)
az = (a - a[:12].mean()) / a[:12].std(); gz = (g - g[:12].mean()) / g[:12].std()
az, gz = np.tanh(az * 0.8) * 1.4, np.tanh(gz * 0.8) * 1.4   # soft-clip extremes so close homes stay readable
rng = np.random.default_rng(1301); J = rng.normal(0, 0.13, (13, 3)); J[8] = J[0] + E2 * 0.12   # seed/offset chosen by search: min tip gap 22 px, pair 26 px (h=0) -> 310 px (h=1)   # cottage = cabin data; tiny lift so both heads read ("land close together")
LEN = [1.45 + 0.55 * ((i * 5) % 13) / 12 for i in range(13)]; LEN[8] = LEN[0]   # seeded per-home length (price); cottage = cabin
MZ = {'wood': 1, 'brick': 0, 'stone': -1}
CAM = {'loc': [1.3, -5.0, 4.3], 'look': [1.1, 0.15, -0.05], 'lens': 30}
def fwd(v):
    v = np.array(v, float); v[0] = max(v[0], 0.25 * np.linalg.norm(v)); return v   # every home keeps a forward share of the house direction (no arrow turns back)
def dirs(h):
    return [list(fwd(0.75 * F + 0.7 * az[i] * E1 + 0.7 * gz[i] * E2 + MZ[HOMES[i][3]] * h * 0.6 * E3 + J[i])) for i in range(13)]
def spec(n):
    hi = {0, 10} if n in (1, 2) else ({0, 8} if n in (3, 4, 5, 7) else set()); h = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 1, 8: 1}[n]; D = dirs(h)
    if n == 7:   # B068.1: only the pair lifts first (the others already tinted, dim)
        pass
    arr = []
    for i, (nm, *_ , m) in enumerate(HOMES):
        col = INK[m] if n in (6, 7, 8) else CREAM
        al = 1.0
        if n in (1, 2, 3, 4, 5): al = 1.45 if i in hi else 0.8
        if n == 7: al = 1.6 if i in hi else 0.6
        if n in (1, 2, 3, 4, 5) and i in hi: col = (255, 232, 186)
        arr.append({'name': nm, 'dir': D[i], 'len': LEN[i], 'col': col, 'alpha': al, 'w': 0.03 if i in hi else 0.024,
                    'far_off': [float(J[i][1]) * 4, float(J[i][2]) * 4]})
    cam = CAMJ
    if n == 2: cam = dict(cam, loc=list(np.array(cam['look']) + (np.array(cam['loc']) - np.array(cam['look'])) * 0.88))
    s = {'arrows': arr, 'cam': cam, 'samples': 28, 'bundle': list(F)}
    if n == 5: s['extra'] = [{'name': 'material', 'from': [0, 0, 0], 'to': list(E3 * 1.3), 'col': (214, 232, 228), 'w': 0.02, 'head': 0.15}]
    if n == 7:
        A = np.array(D[0]); A = A / np.linalg.norm(A) * arr[0]['len']; B = np.array(D[8]); B = B / np.linalg.norm(B) * arr[8]['len']
        x = (A + B) / 2 + np.array([-0.25, -0.1, 0]); s['extra'] = [{'name': 'split', 'from': list(x + (B - A) / 2 * 0.8), 'to': list(x - (B - A) / 2 * 0.8), 'col': (240, 240, 246), 'w': 0.009, 'head': 0.09, 'double': True}]
    return s
import camfit_u07_v2 as CF
def joint():
    L = LEN; D0 = [np.array(x) for x in dirs(0)]; D1 = [np.array(x) for x in dirs(1)]
    tips = np.array([d / np.linalg.norm(d) * l for d, l in zip(D0 + D1, L + L)]); c = (tips.max(0) + tips.min(0)) / 2 * 0.8; best = (-9, None)
    for azd in range(-125, -54, 7):
        for el in range(-20, 56, 8):
            for dist in (4.2, 4.8, 5.6, 6.4, 7.4):
                for lens in (32, 38, 46, 54):
                    a, e = np.radians(azd), np.radians(el); loc = c + dist * np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
                    s0, _ = CF.score(D0, L, lens, loc, c, [list(E3 * 1.3)]); s1, _ = CF.score(D1, L, lens, loc, c)
                    if min(s0, s1) > best[0]: best = (min(s0, s1), dict(loc=list(loc), look=list(c), lens=lens))
    print('joint camfit', round(best[0], 3)); return best[1]
CAMJ = {'loc': [3.5532968041590998, -6.540237283564164, 1.7714674578627658], 'look': [0.9593248539546446, 0.2172906780359159, 0.2329209458113465], 'lens': 32}   # v2b: fixed (joint() result before the E3 change)
os.makedirs('/tmp/u07v2', exist_ok=True)
for n in (1, 2, 3, 4, 5, 6, 7, 8): json.dump(spec(n), open(f'/tmp/u07v2/spec_p{n:02d}.json', 'w'))
print('specs ok')
