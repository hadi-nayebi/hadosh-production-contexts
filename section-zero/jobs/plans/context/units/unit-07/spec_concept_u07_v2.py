#!/usr/bin/env python3
"""Unit 7 v2 concept space (B078/B081/B082/B079) as REAL 3D arrows: 13 directions from one origin, each d = (cos a, depth, sin a),
a = the v1 layout angle (L0 before regroup, L1 after), depth = seeded +-1.0 so the star is a 3D sphere sector, not a 2D fan.
Concept directions are straight from the shared origin (they ARE the concept space; local spaces bend, the concept space does not).
P20 adds 44 thin dim 'room for many more' arrows on seeded sphere directions. Writes /home/hatch/workspace/section-zero/polish/plans/context/units/unit-07/render_v2/spec_p16..20.json."""
import json, math, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from newvis_u07 import D13
rng = np.random.default_rng(67); DEPTH = {k: float(v) for k, v in zip(D13, rng.uniform(-1.0, 1.0, len(D13)))}   # seed 67 + camera chosen by search over P16-P20 layouts: no direction within 35 deg of the view ray, tips >= 87 px apart
DEPTH['speed'] = -0.75; LMUL = {'speed': 1.3}   # v2b fresh check: speed head hid behind age at depth 0.63; re-aimed by search (head >=52 px clear of every other tip and shaft in P16-P20)
CAM = {'loc': [-1.006, -5.708, 1.553], 'look': [0.0, 0.0, 0.0], 'lens': 34}   # az -100, el 15, dist 6
def d3(name, lay):
    c, a0, a1, L = D13[name]; a = math.radians(a1 if lay else a0); v = np.array([math.cos(a), DEPTH[name], math.sin(a)]); return list(v / np.linalg.norm(v)), L / 215 * 1.45 * LMUL.get(name, 1.0)
def spec(n, moved=(), new=(), ghosts=False):
    arr = []
    for name in D13:
        d, L = d3(name, name in moved); arr.append({'name': name, 'dir': d, 'len': L, 'col': D13[name][0], 'alpha': 1.5 if name in new else 1.0, 'w': 0.03 if name in new else 0.024, 'head': 0.15})
    if ghosts:
        g = np.random.default_rng(79)
        for i in range(44):
            v = g.normal(size=3); v /= np.linalg.norm(v); arr.append({'name': f'ghost{i}', 'dir': list(v), 'len': float(g.uniform(0.7, 1.4)), 'col': (120, 140, 160), 'alpha': 0.35, 'w': 0.008, 'head': 0.08})
    return {'arrows': arr, 'cam': CAM, 'samples': 16, 'straight': True, 'halo_r': 0.08}
ALL = list(D13)
S = {16: spec(16, new=('size', 'age', 'speed')), 17: spec(17, moved=('wood', 'stone')),
     18: spec(18, moved=('wood', 'stone', 'boat', 'house', 'brick', 'size', 'age', 'speed', 'home')), 19: spec(19, moved=ALL), 20: spec(20, moved=ALL, ghosts=True)}
for n, s in S.items(): json.dump(s, open(f'/home/hatch/workspace/section-zero/polish/plans/context/units/unit-07/render_v2/spec_p{n}.json', 'w'))
print('concept specs ok')
