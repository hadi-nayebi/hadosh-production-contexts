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
        import camfit_u07_v2 as CF   # v2c fresh check: a ghost crossed the 'home' label -> drop ghosts whose screen segment passes within 34 px of a concept label or within 14 px of a concept tip
        def P2(x): return CF.proj(np.atleast_2d(np.array(x, float)), np.array(CAM['loc']), np.array(CAM['look']), CAM['lens'])[0]
        O2 = P2([0, 0, 0]); keep = []
        for a in arr:
            t = P2(np.array(a['dir']) * a['len']); d = (t - O2) / (np.linalg.norm(t - O2) + 1e-6); keep.append(t + d * np.array([44, 24]) * (1.7 if a['name'] in ('floor area', 'speed') else 1.0)); keep.append(t)
        def near(a2, b2):
            for k, q in enumerate(keep):
                tt = np.clip((q - a2) @ (b2 - a2) / ((b2 - a2) @ (b2 - a2) + 1e-9), 0, 1)
                if np.linalg.norm(q - (a2 + tt * (b2 - a2))) < (34 if k % 2 == 0 else 14): return True
            return False
        i = 0
        while i < 44:
            v = g.normal(size=3); v /= np.linalg.norm(v); L = float(g.uniform(0.7, 1.4))
            if near(O2 + (P2(v * L * 0.25) - O2), P2(v * L)): continue
            arr.append({'name': f'ghost{i}', 'dir': list(v), 'len': L, 'col': (120, 140, 160), 'alpha': 0.35, 'w': 0.008, 'head': 0.08}); i += 1
    return {'arrows': arr, 'cam': CAM, 'samples': 16, 'straight': True, 'halo_r': 0.08}
ALL = list(D13)
S = {16: spec(16, new=('size', 'age', 'speed')), 17: spec(17, moved=('wood', 'stone')),
     18: spec(18, moved=('wood', 'stone', 'boat', 'house', 'brick', 'size', 'age', 'speed', 'home')), 19: spec(19, moved=ALL), 20: spec(20, moved=ALL, ghosts=True)}
for n, s in S.items(): json.dump(s, open(f'/home/hatch/workspace/section-zero/polish/plans/context/units/unit-07/render_v2/spec_p{n}.json', 'w'))
print('concept specs ok')
