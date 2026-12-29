"""Direction A, KF20 (1:16.4, line 25 first half "If the industrial revolution multiplied humanity's physical power,").
The region at night from 8 km: the land a dark relief under the last of the afterglow; electric light (blue-white, the
film's colour for current) lies along the coast, the rivers and the roads between the towns; the sea and the rivers
hold the afterglow; our coast's city is a warmer cluster and the one cloud over it a small lantern lit from within.
usage: python3.13 a_kf20.py [pct] [samples]"""
import sys
import os
import math
import time
import numpy as np
import bpy
import dlib as D
import dlayout as L
import dbuild as B
import a_common as A

pct = int(sys.argv[1]) if len(sys.argv) > 1 else 100
spp = int(sys.argv[2]) if len(sys.argv) > 2 else 24
t0 = time.time()
sc = D.scene('A_KF20', samples=spp, diffuse=0, glossy=1, transparent=8)
sc.render.resolution_percentage = pct
CP = np.array([9000.0, -22000.0, 8000.0])
cam = D.Cam(CP, 326.0, -19.0, 20.0)
D.camera(cam, clip=(10.0, 6.0e5))
# night sky: deep blue overhead, the afterglow a low band ahead (north-west)
A.PAL_N = dict(zen='#0E1026', hi='#1A1D3C', mid='#2C2C52', low='#5A4466', hor='#B9786A', glow='#E8A276')
D.world_gradient([(-8, '#2A2440'), (-3.2, '#7A5468'), (-2.0, '#C98A70'), (0.5, '#8E5E6E'), (4, '#43395E'), (12, '#22234A'), (40, '#12142E'), (80, '#0C0E24')],
                 az=(300.0, 2.5, '#E9A070', 0.55))

# haze for the region: the air glows faintly toward the afterglow (warm) and is blue elsewhere
ng = bpy.data.node_groups.new('A_Haze', 'ShaderNodeTree')     # replaces the city haze in this scene (km scale)
bpy.data.node_groups.remove(ng)
A.PAL['haze_cool'] = '#1C1D36'
A.PAL['haze_warm'] = '#4E3A4E'
A.GLOW_B = 300.0
A.haze_group(D_m=95000.0, start=0.0, maxf=0.97)


def curv(X, Y):
    return ((X - CP[0]) ** 2 + (Y - CP[1]) ** 2) / (2 * L.R_EARTH)


# ---------------------------------------------------------------- terrain: a polar grid round the camera (build only what it sees)
rs = np.geomspace(4500.0, 330000.0, 640)
az = np.radians(np.linspace(326 - 60, 326 + 60, 1100))
R, AZ = np.meshgrid(rs, az, indexing='ij')
X = CP[0] + R * np.sin(AZ); Y = CP[1] + R * np.cos(AZ)
Z = L.terrain(X, Y)
sea = L.is_sea(X, Y)
Z = np.where(sea, -12.0, Z) - curv(X, Y)
nr, na = X.shape
V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
idx = np.arange(nr * na).reshape(nr, na)
F = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
# pre-lit land: a faint sky light from above (slopes facing the afterglow a touch warmer), near-black in the valleys
gx = np.gradient(Z + curv(X, Y), axis=0); gy = np.gradient(Z + curv(X, Y), axis=1)
# normals from the grid (radial / azimuthal steps)
dr = np.gradient(R, axis=0); da = R * np.gradient(AZ, axis=1)
sz = (Z + curv(X, Y))
dzr = np.gradient(sz, axis=0) / dr; dza = np.gradient(sz, axis=1) / da
nz = 1.0 / np.sqrt(1 + dzr ** 2 + dza ** 2)
# slope toward the afterglow (bearing 300): radial component along the view
facing_glow = np.clip(-(dzr * np.cos(AZ - math.radians(300))) * 6.0, -1, 1)
land = D.lin3('#1B1A2A')
landw = D.lin3('#3A2E3E')
col = land[None] * (0.55 + 0.45 * nz.ravel()[:, None]) + (landw - land)[None] * np.clip(facing_glow.ravel(), 0, 1)[:, None] * 0.8
# fields and woods: a large-scale value pattern so the land is not one flat tone (darker woods on the hills)
vn = L.value_noise(X, Y, 4200.0, 2.0) * 0.6 + L.value_noise(X, Y, 1300.0, 3.0) * 0.4
col = col * (0.75 + 0.5 * vn.ravel()[:, None])
col = np.where(sea.ravel()[:, None], D.lin3('#14152A')[None], col)
# albedo for direction C (a painted relief model): fields and woods by noise and height, beaches pale
alb = D.lin3('#7E8C5A')[None] * (1 - vn.ravel()[:, None]) + D.lin3('#4E6A3E')[None] * vn.ravel()[:, None]
alb = alb + (D.lin3('#9C8A62') - alb) * np.clip((Z.ravel() + curv(X, Y).ravel() - 120) / 250, 0, 1)[:, None]
alb = np.where(sea.ravel()[:, None], D.lin3('#203A5A')[None], alb)
terr = D.mesh('terrain', V, F, mat=A.mat_prelit('terr'), pattrs={'col': col.astype(np.float32), 'alb': alb.astype(np.float32)})
# the sea and the bay: a dark mirror holding the afterglow (drawn just above the terrain's sea faces)
sv = V.copy(); sv[:, 2] = -curv(sv[:, 0], sv[:, 1]) + 0.5
keepf = sea.ravel()[F].any(1)          # every face touching the sea: the coast is where the land rises through it
seam = A.mat_water('sea', tint='#15172C', rough=0.12, mix_e=0.55)
D.mesh('sea', sv, F[keepf], mat=seam)

# rivers: ribbons that hold the sky (150 m, so they read from 8 km)
RVt, RFt = [], []
for i in range(len(L.RIVERS)):
    xs = np.linspace(-140000, 2000, 2400)
    ys = L.river_path(i, xs)
    land_ = ~L.is_sea(xs, ys)
    xs, ys = xs[land_], ys[land_]
    if len(xs) < 2:
        continue
    t = np.stack([np.gradient(xs), np.gradient(ys)], 1); t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    wdt = 90 + 60 * np.clip(-xs / 40000, 0, 1) * 0 + 60
    zs = L.terrain(xs, ys) - curv(xs, ys) + 3.0
    o = len(RVt)
    for k in range(len(xs)):
        RVt.append((xs[k] - nrm[k, 0] * wdt[k], ys[k] - nrm[k, 1] * wdt[k], zs[k]))
        RVt.append((xs[k] + nrm[k, 0] * wdt[k], ys[k] + nrm[k, 1] * wdt[k], zs[k]))
    for k in range(len(xs) - 1):
        a = o + 2 * k
        RFt.append([a, a + 2, a + 3, a + 1])
D.mesh('rivers', np.array(RVt), RFt, mat=A.mat_water('riverw', tint='#2A2440', rough=0.1, mix_e=0.4))

# ---------------------------------------------------------------- electric light
T = L.towns()
RD = L.roads(T)
P2, Wt, Kd = L.region_lights(T, RD)
Pz = L.terrain(P2[:, 0], P2[:, 1]) - curv(P2[:, 0], P2[:, 1]) + 4.0
P3 = np.concatenate([P2, Pz[:, None]], 1)
k = B.frustum_keep(cam, P3, margin=0.02, maxd=5.0e5)
P3, Wt, Kd = P3[k], Wt[k], Kd[k]
dist = np.linalg.norm(P3 - CP, axis=1)
rad = dist * 0.55 / cam.fpx
# colour: blue-white electric (the film's colour for current); a few sodium-warm in the town cores (5 %)
warm = (L.hn(P3[:, 0], P3[:, 1], 3.0) < 0.06) & (Kd == 0)
colp = np.where(warm[:, None], D.lin3('#FFD7A0')[None], D.lin3('#D6E6FF')[None])
# our own city is the token city: its core warmer (the honey thread's home)
ours = np.hypot(P3[:, 0] + 700, P3[:, 1] - 200) < 4200
colp = np.where(ours[:, None], D.lin3('#FFE6C4')[None], colp)
m = bpy.data.materials.new('lights')
nt = D.nodes(m); N_ = nt.nodes; Lk = nt.links.new
at = N_.new('ShaderNodeAttribute'); at.attribute_name = 'col'
aw = N_.new('ShaderNodeAttribute'); aw.attribute_name = 'w'
hz = N_.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']
Lk(at.outputs['Color'], hz.inputs['Color'])
sm = N_.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = 3.2
Lk(aw.outputs['Fac'], sm.inputs[0])
e = N_.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color']); Lk(sm.outputs[0], e.inputs['Strength'])
o = N_.new('ShaderNodeOutputMaterial'); Lk(e.outputs[0], o.inputs['Surface'])
D.points('lights', P3, rad, m, attrs={'col': colp, 'w': Wt})

# ---------------------------------------------------------------- the one cloud over our city: a small lantern lit from within
CC = (-3150.0, 900.0)
heads = L.cloud(centre=CC, base=420.0, scale=0.95, gens=2)
for hh in heads:
    hh[2] -= curv(hh[0], hh[1])
cl = B.cloud_obj('cloud', heads, 420.0 - curv(CC[0], CC[1]), voxel=14.0, mat=A.mat_prelit('cloudn', haze_scale=1.0))
CV, CT, CN = D.mesh_arrays(cl)
base = 420.0 - curv(CC[0], CC[1])
hgt = np.clip((CV[:, 2] - base) / 800.0, 0, 1)
body = D.lin3('#2A2648')[None] * (1 - hgt[:, None]) + D.lin3('#4A4070')[None] * hgt[:, None]
# the afterglow catches its north-west shoulders
gdir = np.array([math.sin(math.radians(300)), math.cos(math.radians(300)), 0.25]); gdir /= np.linalg.norm(gdir)
body = body + D.lin3('#6A4A68')[None] * (np.clip(CN[:, 2], 0, 1) ** 2 * 0.5)[:, None]
glow = np.exp(-((np.hypot(CV[:, 0] - CC[0], CV[:, 1] - CC[1]) / 800.0) ** 2)) * np.exp(-np.clip(CV[:, 2] - base, 0, None) / 140.0)
body = body * 0.8 + D.lin3('#F6A848')[None] * (glow * 2.2)[:, None]
D.set_pattr(cl, 'col', body.astype(np.float32))

D.bloom(threshold=0.6, size=7, glare='BLOOM', strength=0.9)
tb = time.time() - t0
out = f'{D.DIR}/renders/A_KF20.png' if pct == 100 else f'/tmp/dirs/A_KF20_{pct}_' + os.environ.get('TAG', 'x') + '.png'
tm = D.render(out)
cu, cv, cz = cam.px(np.array([CC[0], CC[1], 700.0]))
info = dict(build_s=round(tb, 1), render=tm, spp=spp, n_lights=int(len(P3)), cloud_px=[round(float(cu)), round(float(cv))], cloud_dist_km=round(float(cz) / 1000, 1))
print('INFO', info)
if pct == 100:
    D.log(f'{D.DIR}/renders/timings.json', {'A_KF20': info})
    D.save_blend(f'{D.DIR}/A_KF20.blend')
