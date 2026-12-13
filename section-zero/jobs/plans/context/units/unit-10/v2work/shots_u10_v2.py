#!/usr/bin/env python3
"""Cameras/states for the 25 Unit 10 v2 panels (one per locked beat, in locked order). Writes shots_u10_v2.json."""
import json, numpy as np
D = json.load(open('data_u10_v2.json')); N = np.array(D['N'])
nd = {k: np.array(v['p']) for k, v in D['nodes'].items()}; L = {l['name']: l for l in D['leaves']}
def hermite(P0, m0, P1, m1, t):
    h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
    return P0 * h00 + m0 * h10 + P1 * h01 + m1 * h11
def curve(name, t):
    l = L[name]; P = nd[l['node']]; a = P - nd[D['nodes'][l['node']]['parent']]; a /= np.linalg.norm(a); d = np.array(l['d']); R = l['R']
    return hermite(P, a * D['k0'] * R, P + d * R, d * D['k1'] * R, t)
c13 = {c['name']: np.array(c['d']) * c['L'] for c in D['concept13']}
bn = c13['boatness']
F = lambda v: [round(float(x), 3) for x in v]
side = np.cross(nd['inventions'] - nd['ideas'], N); side /= np.linalg.norm(side)
FULL_T = np.array([2.8, 0.2, 0.3])
S = [
 dict(panel=1, beat='B087', kind='concept13', eye=[3.4, -4.4, 2.2], target=[0, 0, 0.1]),
 dict(panel=2, beat='B087.1', kind='concept13', eye=F(bn * 0.55 + np.array([1.3, -1.9, 0.9])), target=F(bn * 0.62), strength=0.8, alpha=0.75),
 dict(panel=3, beat='B087.2', kind='concept13', eye=F(bn * 0.4 + np.array([-1.6, -2.4, 1.6])), target=F(bn * 0.45), strength=0.55, alpha=0.6, hi_strength=5),
 dict(panel=4, beat='B087.3', kind='add', boat=F(bn - N * 0.55), ness_len=0.55, eye=F(bn * 0.5 + side * 2.6 + np.array([0, 0, 0.5])), target=F(bn * 0.5)),
 dict(panel=5, beat='B087.4', kind='tokens', eye=[0.4, -5.4, 1.1], target=[0, 0, 0.35], lens=40),
 dict(panel=6, beat='B090', kind='tree', hide=['house', 'car', 'wheel', 'bridge', 'phone', 'lamp'], boatpath=True, eye=F(curve('boat', 1.0) + (curve('boat', 1.0) - curve('boat', 0.92)) / np.linalg.norm(curve('boat', 1.0) - curve('boat', 0.92)) * 1.5 + N * 0.25 + side * 1.58), target=F(curve('boat', 0.15)), ness=['boat'], ness_len=0.3, ness_r=0.014, dim=0.5, lens=24),
 dict(panel=7, beat='B090.1', kind='tree', hide=['house', 'car', 'wheel', 'bridge', 'phone', 'lamp'], eye=F(curve('boat', 0.6) - N * 0.25 - side * 0.85), target=F(nd['inventions']), ness=['boat'], ness_len=0.3, ness_r=0.014, halos=['inventions'], halo_r=0.42, dim=0.5, lens=28, boatpath=True, marks={'mark_boat': F(curve('boat', 0.3))}),
 dict(panel=8, beat='B091', kind='tree', eye=F(nd['inventions'] + np.array([1.6, -2.6, 1.6])), target=F(nd['inventions'] + np.array([0.6, 0.6, 0.2])), halos=['inventions'], halo_r=0.42, hi=['boat'], phantoms=['inventions'], dim=0.55, ness=['boat'], ness_len=0.35, ness_r=0.016, marks={'mark_boat': F(curve('boat', 0.72))}),
 dict(panel=9, beat='B091.1', kind='tree', eye=F(nd['inventions'] + np.array([0.4, -3.0, 2.0])), target=F(nd['inventions'] + np.array([0.7, 0.9, 0.3])), hi=['boat', 'house'], ness=['boat', 'house'], ness_len=0.4, ness_r=0.016, halos=['inventions'], halo_r=0.42, dim=0.45),
 dict(panel=10, beat='B091.2', kind='tree', eye=[7.593, 4.882, 2.448], target=F((nd['inventions'] + np.array(L['boat']['tip']) + np.array(L['house']['tip'])) / 3), hi=['boat', 'house'], ness=['boat', 'house'], ness_len=0.4, ness_r=0.016, ness_nodes=[['inventions', 0.55]], phantoms=['inventions'], dim=0.4),
 dict(panel=11, beat='B091.3', kind='tree', eye=F(nd['inventions'] + (nd['ideas'] - nd['inventions']) * 0.15 - N * 0.2 - side * 0.8), target=F(nd['ideas']), boatpath=True, halos=['ideas'], halo_r=0.5, ness_nodes=[['inventions', 0.5]], dim=0.45, lens=26),
 dict(panel=12, beat='B091.4', kind='tree', eye=[7.266, -2.911, 5.26], target=F((nd['ideas'] + sum(np.array(L[n]['tip']) for n in ['new', 'useful', 'clever']) / 3) / 2), hi=['new', 'useful', 'clever'], ness=['new', 'useful', 'clever'], ness_len=0.4, ness_r=0.016, halos=['ideas'], halo_r=0.42, dim=0.45, lens=32),
 dict(panel=13, beat='B091.5', kind='tree', eye=F(nd['ideas'] + np.array([-1.2, -2.4, 0.9])), target=F(nd['ideas'] + np.array([0.4, 0.2, 0.4])), ness=['new', 'useful', 'clever'], ness_len=0.4, ness_r=0.016, ness_nodes=[['ideas', 0.8], ['inventions', 0.5]], phantoms=['ideas'], boatpath=True, dim=0.4),
 dict(panel=14, beat='B094', kind='tree', eye=F(nd['G'] + np.array([2.6, -1.3, -1.1])), target=F(nd['G'] + N * 2.4 + np.array([0.3, 0, 0])), dim=0.3, dim_alpha=0.5, lens=22,
      ness_center=dict(strength=1.8, arrows=[[0, 0, 3.6], [0.6, 0.6, 2.7], [-0.7, 0.4, 2.2], [0.2, 1.1, 1.7], [-0.3, -0.9, 1.3]], r=0.05, hl=0.4, hr=0.13)),
 dict(panel=15, beat='B094.3', kind='tree', eye=F(np.array([6.2, -6.5, 1.2])), target=F(np.array([6.6, 0.8, 1.2])), ness=['boat', 'house', 'new', 'useful', 'clever'], ness_len=0.9, ness_r=0.026, ness_nodes=[['ideas', 0.9], ['inventions', 0.9]], dim=0.35, show=['ideas', 'inventions', 'G'], lens=32),
 dict(panel=16, beat='B094.2', kind='tree', eye=F(np.array([5.0, -9.0, 3.0])), target=F(np.array([5.5, 0.6, 0.8])), dim=0.4, boatpath=True, show=['ideas', 'inventions', 'G', 'feelings', 'places'], lens=32),
 dict(panel=17, beat='B088', kind='tree', eye=F(np.array([4.0, -12.5, 4.5])), target=F(np.array([4.0, 0.4, 0.5])), dim=0.35, boatpath=True, lens=32),
 dict(panel=18, beat='B088.1', kind='tree', eye=F(np.array([11.5, -8.0, 4.0])), target=F(np.array([4.2, 0.6, 0.6])), dim=0.25, dim_alpha=0.5, boatpath=True, hi_strength=6, lens=30),
 dict(panel=19, beat='B088.2', kind='tree', eye=F(np.array([-2.5, -9.0, 4.5])), target=F(np.array([0.6, 0.2, 0.2])), dim=0.35, g_r=0.22, g_strength=25, ghosts=[0.3, 0.62], lens=30),
 dict(panel=20, beat='B088.3', kind='tree', eye=F(np.array([3.0, -13.0, 6.0])), target=F(FULL_T), dim=0.55, phantoms=list(D['nodes'].keys())[1:], ph_r=0.13, lens=32),
 dict(panel=21, beat='B088.4', kind='tree', eye=[3.649, 0.719, 5.475], target=F(nd['inventions']), dim=0.25, dim_alpha=0.45,
      hi=['boat', 'house', 'car', 'wheel', 'bridge', 'phone', 'lamp'], hi_col='#ffd9a0', hi_strength=3.0, phantoms=['inventions'], ph_r=0.12, lens=32),
 dict(panel=22, beat='B088.5', kind='tree', eye=F(np.array([2.4, -23.0, 6.5])), target=F(np.array([2.8, 0.2, 0.0])), dim=0.9, dim_alpha=1.0, phantoms=list(D['nodes'].keys())[1:], ph_r=0.11, lens=32),
 dict(panel=23, beat='B088.6', kind='tree', eye=F(np.array([3.6, -14.0, 9.5])), target=F(np.array([4.6, 0.6, 0.6])), dim=0.3, dim_alpha=0.55, boatpath=True, straight=True, phantoms=['ideas', 'inventions'], hi_strength=6, lens=32),
 dict(panel=24, beat='B088.7', kind='tree', eye=F(np.array([-6.0, -14.0, 6.5])), target=F(FULL_T), dim=0.7, dim_alpha=0.9, ness=['boat', 'house', 'new', 'useful', 'clever'], ness_len=0.9, ness_r=0.03, phantoms=list(D['nodes'].keys())[1:], lens=30),
 dict(panel=25, beat='B094.1', kind='tree', eye=F(np.array([9.0, -15.0, 3.0])), target=F(FULL_T), dim=0.65, dim_alpha=0.9, phantoms=list(D['nodes'].keys())[1:], lens=30),
]
def frame(sh, pts):
    eye = np.array(sh['eye'], float); f = np.array(sh['target'], float) - eye; f /= np.linalg.norm(f); u = np.array(sh.get('up', (0, 0, 1)), float)
    if abs(f @ u) > 0.95: u = np.array([0, 1, 0.])
    x = np.cross(f, u); x /= np.linalg.norm(x); y = np.cross(x, f); lens = sh.get('lens', 35); out = {}
    for k, p in pts.items():
        v = np.array(p, float) - eye; z = v @ f
        out[k] = (round(0.5 + (v @ x) / z * lens / 36, 3), round(0.5 + (v @ y) / z * lens / 36 * 16 / 9, 3), round(float(z), 2))
    return out
import sys
if len(sys.argv) > 1:
    for sh in S:
        if str(sh['panel']) in sys.argv[1].split(','):
            pts = {nm: L[nm]['tip'] for nm in L}; pts.update({'n_' + k: v for k, v in nd.items()})
            for nm in L: pts['ness_' + nm] = np.array(L[nm]['tip']) + N * sh.get('ness_len', 0.45)
            fr = frame(sh, pts); print(sh['panel'], {k: v for k, v in fr.items() if k in sys.argv[2].split(',')})
json.dump(S, open('shots_u10_v2.json', 'w'), indent=1); print(len(S))
