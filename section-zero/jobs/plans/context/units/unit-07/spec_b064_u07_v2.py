#!/usr/bin/env python3
"""Unit 7 v2 P9-P15 (B071 / B076 / B073 / B075.1 / B072) as REAL 3D arrows (Hadi 03:47: no flat diagrams, no shaded areas).
Shared-origin view in the B064 film layout: thick house arrow rising up-left of the boat bundle (boatness, boats, houseboat), all straight
from the one global origin (the global view does not bend; local spaces do). Small 'steps' are short 3D arrows leaving a tip:
materials (wood / brick / stone) off the house tip, purposes (home / patrol / sport / transport) off the boat tips (purpose_return.py groups).
No haze, no planes: grouping is shown by brightness + word labels only. Writes render_v2/spec_p09..15.json."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from newvis_u07 import INK
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render_v2')
def u(v): v = np.array(v, float); return v / np.linalg.norm(v)
YEL, GRN, PNK, WHT, BLU, GLD, ORG = (246, 207, 117), (120, 214, 150), (232, 140, 182), (236, 236, 244), (110, 172, 232), (240, 190, 90), (244, 160, 92)
HOUSE = (u([0.42, 0.18, 0.89]), 2.35)
BOATS = [('boatness', u([1, 0.0, 0.03]), 3.65, GRN, 0.036), ('sport boat', u([1, 0.07, 0.09]), 3.25, PNK, 0.02), ('fishing boat', u([1, -0.06, 0.1]), 3.35, PNK, 0.02),
         ('ferry', u([1, 0.03, 0.12]), 3.4, PNK, 0.02), ('boat', u([1, -0.02, 0.15]), 3.35, WHT, 0.024), ('cutter', u([1, 0.06, 0.22]), 3.3, BLU, 0.022),
         ('houseboat', u([1, -0.05, 0.26]), 3.5, GLD, 0.03)]
def tip(name):
    if name == 'house': return HOUSE[0] * HOUSE[1]
    for n, d, L, c, w in BOATS:
        if n == name: return d * L
MAT = {'wood': u([-0.95, -0.1, 0.12]), 'brick': u([0.1, -0.1, 0.99]), 'stone': u([0.6, -0.1, -0.8])}   # left / up / down-right: none along the view depth, none back along the house shaft
PUR = {'home': ('houseboat', u([-0.1, -0.45, 0.85]), ORG), 'patrol': ('cutter', u([0.1, 0.3, 0.95]), BLU),
       'sport': ('sport boat', u([0.2, 0.2, -0.95]), PNK), 'transport': ('boatness', u([0.85, -0.3, -0.4]), GRN)}
def base(house_w=0.045, alpha_boats=1.0):
    arr = [{'name': 'house', 'dir': list(HOUSE[0]), 'len': HOUSE[1], 'col': YEL, 'w': house_w, 'head': 0.2}]
    for n, d, L, c, w in BOATS: arr.append({'name': n, 'dir': list(d), 'len': L, 'col': c, 'w': w, 'head': 0.17, 'alpha': alpha_boats})
    return arr
def matsteps(sub=False, at_origin=False, dim=False):
    ex = []; H = tip('house'); g = np.random.default_rng(71)
    for m, d in MAT.items():
        for k in range(3 if sub else 1):
            dd = u(d + (g.normal(size=3) * 0.2 if sub else 0)); ex.append({'name': m if k == 0 else f'{m}{k}', 'from': list(H), 'to': list(H + dd * 0.75), 'col': INK[m], 'w': 0.012 if dim else 0.016, 'head': 0.1})
        if at_origin: ex.append({'name': f'{m}@o', 'from': [0, 0, 0], 'to': list(d * 0.8), 'col': INK[m], 'w': 0.02, 'head': 0.11})
    return ex
def pursteps(which, strong=()):
    ex = []
    for p in which:
        b, d, c = PUR[p]; T = tip(b); s = p in strong
        ex.append({'name': p, 'from': list(T), 'to': list(T + d * (0.6 if s else 0.5)), 'col': c, 'w': 0.02 if s else 0.014, 'head': 0.12})
    return ex
CAM = {'loc': [1.45, -7.2, 1.4], 'look': [1.45, 0.0, 1.05], 'lens': 33}
def spec(arr, ex, halo=0.09): return {'arrows': arr, 'extra': ex, 'cam': CAM, 'samples': 16, 'straight': True, 'halo_r': halo}
def p09():
    arr = base(house_w=0.05); g = np.random.default_rng(709)   # 13 faint home shafts drawing together into the one house arrow
    for i in range(13):
        d = u(HOUSE[0] + g.normal(size=3) * 0.07); arr.append({'name': f'home{i}', 'dir': list(d), 'len': HOUSE[1] * g.uniform(0.9, 1.0), 'col': (226, 200, 150), 'w': 0.008, 'head': 0.07, 'alpha': 0.45})
    return spec(arr, [])
S = {9: p09(), 10: spec(base(), matsteps(sub=True)), 11: spec(base(), matsteps(at_origin=True, dim=True)),
     12: spec(base(), matsteps(dim=True) + pursteps(['home'], strong=['home'])),
     13: spec(base(), matsteps(dim=True) + pursteps(['home', 'patrol', 'sport', 'transport'], strong=['patrol', 'sport', 'transport'])),
     14: dict(spec(base(alpha_boats=0.4), matsteps(sub=True) + pursteps(['home', 'patrol', 'sport', 'transport'], strong=['home', 'patrol', 'sport', 'transport'])), cam={'loc': [2.45, -7.1, 1.55], 'look': [2.45, 0.0, 1.38], 'lens': 36}),   # B075.1: closer on the small steps, big arrows dimmed: kinds inside a category
     15: spec(base(), matsteps() + pursteps(['home', 'patrol', 'sport', 'transport']), halo=0.16)}
if __name__ == '__main__':
    os.makedirs(R, exist_ok=True)
    for n, s in S.items(): json.dump(s, open(f'{R}/spec_p{n:02d}.json', 'w'))
    print('b064 specs ok')
