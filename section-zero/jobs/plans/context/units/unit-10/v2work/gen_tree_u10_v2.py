#!/usr/bin/env python3
"""Unit 10 v2 seeded data (v2 2026-12-13: inventions family spreads as a 3D BALL around its phantom origin — fresh check v1 P21 OFF, wedge read as a fan)
Unit 10 v1 seeded data (no image generation; real 3D geometry rendered in Blender by scene_u10_v1.py).
Hadi 2026-12-13 03:47 rules: tubes+cones, no 2D fans, no planes, local-origin bending by equations, film style (Unit 5 P10-P12).

CONCEPT13 (P1-P5): the 13 anchor directions Unit 7 ends on (B078/B081/B082/B079): wood, stone (nature); boatness, houseness,
bricks (things people make); size, age, speed (how we describe them); patrol, sport, transport (things people do); + steel,
home (unlabelled fillers to reach 13, never labelled). Directions = family centroid + seeded jitter (rng seed 1010).

TREE (P6-P25): one global origin G; phantom origins = family nodes. Stems are straight tubes node->child node.
Every leaf leaving a node bends near that node by a cubic Hermite (same equation as Unit 5 v4 P17):
  p(t) = h00 P0 + h10 (k0 R a) + h01 P1 + h11 (k1 R d),  P0 = node, P1 = node + R d, a = incoming stem direction,
  k0 = 0.35, k1 = 0.9  -> tangent a at the node (continuous with the stem), tangent d at the tip; curvature concentrated
  just after the node: lines run together, then bend near the local (phantom) origin.
LEAVES = 50 exactly (asserted): inventions 7, ideas 5 (+ inventions stem), six other families 7+7+6+6+6+6 = 38.
That is the number of directions on screen in the full view -> B088.5 'about fifty' = 50 (counter shows 50).
NESS = one constant direction N everywhere (the point of B094.3)."""
import json, math, random
import numpy as np
rng = np.random.default_rng(1010)
def nrm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def around(u, lo, hi):
    u = nrm(u); t = nrm(np.cross(u, [0.3, 0.7, 0.2])); b = np.cross(u, t)
    ang = math.radians(rng.uniform(lo, hi)); az = rng.uniform(0, 2 * math.pi)
    return nrm(math.cos(ang) * u + math.sin(ang) * (math.cos(az) * t + math.sin(az) * b))
N = nrm([0.05, -0.15, 1.0])
# concept13
fam13 = {'nature': ([-0.6, 0.6, 0.35], '#8fe39a', ['wood', 'stone', 'steel']),
         'made': ([0.75, 0.25, 0.15], '#ffc46b', ['boatness', 'houseness', 'bricks', 'home']),
         'describe': ([-0.2, -0.85, 0.3], '#8fb8ff', ['size', 'age', 'speed']),
         'do': ([0.25, -0.2, -0.9], '#ff9cc4', ['patrol', 'sport', 'transport'])}
c13 = []
for f, (u, col, names) in fam13.items():
    for n in names:
        d = around(u, 12, 34); c13.append(dict(name=n, fam=f, col=col, d=list(d), L=float(rng.uniform(1.7, 2.2)),
                                             label=n not in ('steel', 'home')))
assert len(c13) == 13
# tree
G = np.zeros(3)
O2 = G + nrm([1, 0.05, 0.12]) * 4.6      # ideas
O1 = O2 + nrm([0.85, 0.45, 0.1]) * 3.2    # inventions
nodes = {'G': dict(p=list(G), parent=None, name='center'), 'ideas': dict(p=list(O2), parent='G', name='ideas', col='#ffd27a'),
         'inventions': dict(p=list(O1), parent='ideas', name='inventions', col='#ffc46b')}
others = [('nature', [-0.55, 0.75, 0.35], '#8fe39a', 7), ('people', [-0.45, -0.8, 0.25], '#c9a8ff', 7),
          ('places', [0.15, 0.95, -0.35], '#7fe6e0', 6), ('actions', [0.05, -0.7, -0.75], '#ff9cc4', 6),
          ('time', [-0.95, 0.05, -0.35], '#9dc0ff', 6), ('feelings', [0.35, 0.25, 0.95], '#ffa78a', 6)]
leaves = []
def addleaves(node, names, R, lo, hi, col, force=None):
    P = np.array(nodes[node]['p']); par = nodes[node]['parent']; a = nrm(P - np.array(nodes[par]['p']))
    for n in names:
        d0 = around(a, lo, hi) if not (force and n in ('boat', 'house')) else None; d = force.get(n) if force and n in force else d0
        leaves.append(dict(name=n, node=node, col=col, d=list(nrm(d)), R=R, tip=list(P + nrm(d) * R)))
for name, u, col, k in others:
    nodes[name] = dict(p=list(G + nrm(u) * 4.2), parent='G', name=name, col=col)
    addleaves(name, [f'{name}{i}' for i in range(k)], 2.3, 25, 62, col)
aI = nrm(O1 - O2)
# v2 BALL: the 5 non-route siblings get evenly spaced azimuths around the incoming stem and polar angles 55-105 deg
# (some forward, some sideways, some back-down), so the family surrounds the origin in 3D instead of a one-sided wedge.
# rng is still consumed by addleaves() exactly as in v1 (around() is called, then overridden) so every other family is unchanged.
tI = nrm(np.cross(aI, N)); bI = np.cross(aI, tI)
ball = {}
for k, (nm, pol) in enumerate([('car', 62), ('wheel', 98), ('bridge', 78), ('phone', 105), ('lamp', 70)]):
    az = math.radians(70 + k * 72); p = math.radians(pol)
    ball[nm] = nrm(math.cos(p) * aI + math.sin(p) * (math.cos(az) * tI + math.sin(az) * bI))
ball['boat'] = nrm(aI + 0.55 * tI + 0.15 * N); ball['house'] = nrm(aI - 0.6 * tI + 0.1 * N)
addleaves('inventions', ['boat', 'house', 'car', 'wheel', 'bridge', 'phone', 'lamp'], 2.3, 25, 60, '#ffc46b', force=ball)
addleaves('ideas', ['new', 'useful', 'clever', 'simple', 'strange'], 2.4, 35, 65, '#ffd27a')
assert len(leaves) == 50, len(leaves)
for l in leaves: l['label'] = l['name'] in ('boat', 'house', 'new', 'useful', 'clever')
json.dump(dict(readme=__doc__, N=list(N), concept13=c13, nodes=nodes, leaves=leaves, k0=0.35, k1=0.9, n_leaves=len(leaves)),
          open('data_u10_v2.json', 'w'), indent=1)
print('leaves', len(leaves), 'nodes', len(nodes))
