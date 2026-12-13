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
F = np.array([1.0, 0, 0]); E1 = np.array([0.45, -0.89, 0]); E2 = np.array([0.89, 0.45, 0]); E3 = np.array([0, 0, 1.0])
a = np.array([h[1] for h in HOMES], float); g = np.array([h[2] for h in HOMES], float)
az = (a - a[:12].mean()) / a[:12].std(); gz = (g - g[:12].mean()) / g[:12].std()
rng = np.random.default_rng(1307); J = rng.normal(0, 0.07, (13, 3)); J[8] = J[0] + [0, 0, 0.13]   # cottage = cabin data; tiny lift so both heads read ("land close together")
MZ = {'wood': 1, 'brick': 0, 'stone': -1}
CAM = {'loc': [1.3, -5.0, 4.3], 'look': [1.1, 0.15, -0.05], 'lens': 38}
def fwd(v):
    v = np.array(v, float); v[0] = max(v[0], 0.25 * np.linalg.norm(v)); return v   # every home keeps a forward share of the house direction (no arrow turns back)
def dirs(h):
    return [list(fwd(0.6 * F + 0.55 * az[i] * E1 + 0.55 * gz[i] * E2 + MZ[HOMES[i][3]] * h * 0.62 * E3 + J[i])) for i in range(13)]
def spec(n):
    hi = {0, 8}; h = {3: 0, 4: 0, 5: 0, 7: 1, 8: 1}[n]; D = dirs(h)
    if n == 7:   # B068.1: only the pair lifts first (the others already tinted, dim)
        pass
    arr = []
    for i, (nm, *_ , m) in enumerate(HOMES):
        col = INK[m] if n in (7, 8) else CREAM
        al = 1.0
        if n in (3, 4): al = 1.45 if i in hi else 0.75
        if n == 7: al = 1.6 if i in hi else 0.6
        if n in (3, 4, 7) and i in hi: col = (255, 232, 186) if n != 7 else col
        arr.append({'name': nm, 'dir': D[i], 'len': 1.75 + 0.12 * math.tanh(az[i]), 'col': col, 'alpha': al, 'w': 0.03 if i in hi else 0.024,
                    'far_off': [float(J[i][1]) * 4, float(J[i][2]) * 4]})
    tips = np.array([np.array(D[i]) / np.linalg.norm(D[i]) * arr[i]['len'] for i in range(13)]); c = (tips.max(0) + tips.min(0)) / 2; c[0] -= 0.35
    cam = dict(CAM, look=list(c), loc=list(c + np.array([0.3, -5.6, 2.1])))
    s = {'arrows': arr, 'cam': cam, 'samples': 28, 'bundle': list(F)}
    if n == 5: s['extra'] = [{'name': 'material', 'from': [0, 0, 0], 'to': [0, 0, 1.25], 'col': (214, 232, 228), 'w': 0.02, 'head': 0.15}]
    if n == 7:
        A = np.array(D[0]); A = A / np.linalg.norm(A) * arr[0]['len']; B = np.array(D[8]); B = B / np.linalg.norm(B) * arr[8]['len']
        x = (A + B) / 2 + np.array([-0.25, -0.1, 0]); s['extra'] = [{'name': 'split', 'from': list(x + [0, 0, (B - A)[2] / 2 * 0.8]), 'to': list(x - [0, 0, (B - A)[2] / 2 * 0.8]) , 'col': (240, 240, 246), 'w': 0.009, 'head': 0.09, 'double': True}]
    return s
os.makedirs('/tmp/u07v2', exist_ok=True)
for n in (3, 4, 5, 7, 8): json.dump(spec(n), open(f'/tmp/u07v2/spec_p{n:02d}.json', 'w'))
print('specs ok')
