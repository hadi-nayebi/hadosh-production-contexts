"""Proof KF20 (film 76.4 s, line 25 first half "If the industrial revolution multiplied humanity's physical power,").
The region at night from 7 km over the land: three power stations (ours on the coast south of the harbour, one at the
next river mouth, one inland on the river), each a hot white core with a lit steam plume; from each, its electric web
(the film's blue-white current) runs out over the land to the towns it feeds. Staged on the words: "industrial"
(74.63-75.13 film) the stations flare; through "multiplied" (75.85-76.37) the web brightens outward from each station
and the towns come up behind it; at the key (76.4) the web has reached the last town. Our city glows warmer under the
one cloud (moonlit rim, no glow from below: condition 3), the token source parallel to the stations.
Flat horizon (the earth's drop at 4 R: no fisheye curve), the sea at 20 % of the frame or less, every light at least
2 px with a soft core.
usage: python3.13 p_kf20.py still [pct] [spp] [film_t]"""
import sys
import os
import math
import time
import json
import numpy as np
import bpy
import pkit as K

D, L, A, B, G = K.D, K.L, K.A, K.B, K.G
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
pct = int(sys.argv[2]) if len(sys.argv) > 2 else 100
spp = int(sys.argv[3]) if len(sys.argv) > 3 else 16
TF = float(sys.argv[4]) if len(sys.argv) > 4 else 76.4
t0 = time.time()
sc = K.scene('P_KF20', spp=spp, glossy=1, transparent=8, pct=pct)
CP = np.array([-9000.0, -26000.0, 7000.0])
cam = D.Cam(CP, 355.0, -10.0, 32.0)
D.camera(cam, clip=(10.0, 7.0e5))
R_EFF = 4.0 * L.R_EARTH            # the drop at four earth radii: the horizon reads flat, as from a few km up


def curv(X, Y):
    return ((X - CP[0]) ** 2 + (Y - CP[1]) ** 2) / (2 * R_EFF)


D.world_gradient([(-8, '#2A2440'), (-2.6, '#7A5468'), (-1.4, '#C98A70'), (0.5, '#8E5E6E'), (4, '#43395E'), (12, '#22234A'), (40, '#12142E'), (80, '#0C0E24')],
                 az=(300.0, 2.5, '#E9A070', 0.55))
A.PAL['haze_cool'] = '#1C1D36'
A.PAL['haze_warm'] = '#4E3A4E'
A.GLOW_B = 300.0
A.haze_group(D_m=95000.0, start=0.0, maxf=0.97)

# ---------------------------------------------------------------- terrain (polar grid round the camera)
rs = np.geomspace(6000.0, 420000.0, 640)
az = np.radians(np.linspace(355 - 40, 355 + 40, 900))
R, AZ = np.meshgrid(rs, az, indexing='ij')
X = CP[0] + R * np.sin(AZ); Y = CP[1] + R * np.cos(AZ)
Z = L.terrain(X, Y)
sea = L.is_sea(X, Y)
Z = np.where(sea, -12.0, Z) - curv(X, Y)
nr, na = X.shape
V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
idx = np.arange(nr * na).reshape(nr, na)
Fq = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
dr = np.gradient(R, axis=0); da = R * np.gradient(AZ, axis=1)
sz = Z + curv(X, Y)
dzr = np.gradient(sz, axis=0) / dr; dza = np.gradient(sz, axis=1) / da
nz = 1.0 / np.sqrt(1 + dzr ** 2 + dza ** 2)
facing_glow = np.clip(-(dzr * np.cos(AZ - math.radians(300))) * 6.0, -1, 1)
land = D.lin3('#121119'); landw = D.lin3('#2A2230')
col = land[None] * (0.55 + 0.45 * nz.ravel()[:, None]) + (landw - land)[None] * np.clip(facing_glow.ravel(), 0, 1)[:, None] * 0.8
vn = L.value_noise(X, Y, 4200.0, 2.0) * 0.6 + L.value_noise(X, Y, 1300.0, 3.0) * 0.4
col = col * (0.75 + 0.5 * vn.ravel()[:, None])
col = np.where(sea.ravel()[:, None], D.lin3('#14152A')[None], col)
D.mesh('terrain', V, Fq, mat=A.mat_prelit('terr'), pattrs={'col': col.astype(np.float32)})
sv = V.copy(); sv[:, 2] = -curv(sv[:, 0], sv[:, 1]) + 0.5
keepf = sea.ravel()[Fq].any(1)
D.mesh('sea', sv, Fq[keepf], mat=A.mat_water('sea', tint='#15172C', rough=0.12, mix_e=0.55))
RVt, RFt = [], []
for i in range(len(L.RIVERS)):
    xs = np.linspace(-160000, 2000, 2600)
    ys = L.river_path(i, xs)
    land_ = ~L.is_sea(xs, ys)
    xs, ys = xs[land_], ys[land_]
    if len(xs) < 2:
        continue
    t = np.stack([np.gradient(xs), np.gradient(ys)], 1); t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    dist = np.hypot(xs - CP[0], ys - CP[1])
    wdt = np.maximum(120.0, dist * 2.2 / cam.fpx)                 # at least 2.2 px wide
    zs = L.terrain(xs, ys) - curv(xs, ys) + 3.0
    o = len(RVt)
    for k in range(len(xs)):
        RVt.append((xs[k] - nrm[k, 0] * wdt[k], ys[k] - nrm[k, 1] * wdt[k], zs[k]))
        RVt.append((xs[k] + nrm[k, 0] * wdt[k], ys[k] + nrm[k, 1] * wdt[k], zs[k]))
    for k in range(len(xs) - 1):
        a = o + 2 * k
        RFt.append([a, a + 2, a + 3, a + 1])
D.mesh('rivers', np.array(RVt), RFt, mat=A.mat_water('riverw', tint='#2A2440', rough=0.1, mix_e=0.4))

# ---------------------------------------------------------------- the stations and their webs (the "industrial")
T = L.towns()
TP = np.array([(t[0], t[1]) for t in T]); TS = np.array([t[2] for t in T])
STATIONS = [(-90.0, -806.0), (float(L.coast_x(-31000.0)) - 2600.0, -33500.0), (-27000.0, float(L.river_path(0, -27000.0)) - 1500.0)]
T_IND, T_MUL0, T_MUL1 = 74.63, 75.85, 76.37
WAVE_V = 52000.0                    # m/s along the web: from a station to its farthest town in about 0.9 s
web_t = max(0.0, TF - (T_IND + 0.35))     # the web starts as "industrial" ends
# towns fed by each station: the nearest station (Voronoi cells); towns of size >= 0.22 only
owner = np.argmin(np.stack([np.hypot(TP[:, 0] - sx, TP[:, 1] - sy) for (sx, sy) in STATIONS], 1), 1)
edges = []                          # (A xy, B xy, net distance at A, at B)
for si, (sx, sy) in enumerate(STATIONS):
    ids = [i for i in range(len(T)) if owner[i] == si and TS[i] >= 0.22 and not L.is_sea(TP[i, 0], TP[i, 1])]
    P = np.array([(sx, sy)] + [tuple(TP[i]) for i in ids])
    n = len(P)
    Dm = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
    inT = np.zeros(n, bool); inT[0] = True
    best = Dm[0].copy(); par = np.zeros(n, int)
    net = np.zeros(n)
    for _ in range(n - 1):
        best[inT] = np.inf
        j = int(np.argmin(best))
        inT[j] = True
        net[j] = net[par[j]] + Dm[par[j], j]
        edges.append((P[par[j]], P[j], net[par[j]], net[j]))
        upd = Dm[j] < best
        best[upd] = Dm[j][upd]; par[upd] = j


def seg_x(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


# streams never cross: drop the longer of any two crossing edges (only possible across cell boundaries)
drop = set()
for i in range(len(edges)):
    for j in range(i + 1, len(edges)):
        if seg_x(edges[i][0], edges[i][1], edges[j][0], edges[j][1]):
            li = np.hypot(*(edges[i][1] - edges[i][0])); lj = np.hypot(*(edges[j][1] - edges[j][0]))
            drop.add(i if li > lj else j)
edges = [e for k, e in enumerate(edges) if k not in drop]
# the web as tubes: width 2.6 px, brightness by the wave front (net distance against WAVE_V * web_t)
WV, WF, WW = [], [], []
seg = 6
for (a, b, na_, nb_) in edges:
    L_ = float(np.hypot(*(b - a)))
    n = max(6, int(L_ / 250.0))
    tt = np.linspace(0, 1, n)
    xy = a[None] + (b - a)[None] * tt[:, None]
    zz = L.terrain(xy[:, 0], xy[:, 1]) - curv(xy[:, 0], xy[:, 1]) + 40.0
    P3 = np.concatenate([xy, zz[:, None]], 1)
    netd = na_ + (nb_ - na_) * tt
    front = WAVE_V * web_t
    w = np.clip((front - netd) / 6000.0 + 0.0, 0, 1)
    w = w * (0.55 + 0.45 * np.exp(-netd / 40000.0))
    z = cam.cam(P3)[:, 2]
    r = np.maximum(z, 1.0) * 1.05 / cam.fpx
    Tn = np.gradient(P3, axis=0); Tn /= np.maximum(np.linalg.norm(Tn, axis=1, keepdims=True), 1e-9)
    o0 = len(WV)
    for i in range(n):
        q = np.cross(Tn[i], (0, 0, 1.0)); q /= max(np.linalg.norm(q), 1e-9); q2 = np.cross(Tn[i], q)
        for k in range(seg):
            ang = 2 * math.pi * k / seg
            WV.append(P3[i] + r[i] * (math.cos(ang) * q + math.sin(ang) * q2)); WW.append(w[i])
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            WF.append([o0 + i * seg + k, o0 + i * seg + k2, o0 + (i + 1) * seg + k2, o0 + (i + 1) * seg + k])
mw = bpy.data.materials.new('web')
nt = D.nodes(mw); N_ = nt.nodes; Lk = nt.links.new
aw = N_.new('ShaderNodeAttribute'); aw.attribute_name = 'w'
hz = N_.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']
rgb = N_.new('ShaderNodeRGB'); rgb.outputs[0].default_value = D.lin('#BFD8FF'); Lk(rgb.outputs[0], hz.inputs['Color'])
sm = N_.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = 1.6; Lk(aw.outputs['Fac'], sm.inputs[0])
e = N_.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color']); Lk(sm.outputs[0], e.inputs['Strength'])
tr = N_.new('ShaderNodeBsdfTransparent')
mx = N_.new('ShaderNodeMixShader'); cl = N_.new('ShaderNodeMath'); cl.operation = 'MULTIPLY'; cl.inputs[1].default_value = 0.45; cl.use_clamp = True
Lk(aw.outputs['Fac'], cl.inputs[0]); Lk(cl.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
o = N_.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
D.mesh('web', np.array(WV), WF, mat=mw, pattrs={'w': np.array(WW, np.float32)}, smooth=True)
# the stations: a hot core (dense white lights), two stacks with red tips, a steam plume lit from below by the works
flare = np.clip((TF - T_IND) / 0.4, 0, 1)
SP, SW, SC = [], [], []
PL_V, PL_F, PL_C = [], [], []
for si, (sx, sy) in enumerate(STATIONS):
    zg = float(L.terrain(np.array([sx]), np.array([sy]))[0]) - float(curv(sx, sy))
    k = np.arange(420)
    rr = 380.0 * np.sqrt(L.hn(k, si, 1.0)); aa = L.hn(k, si, 2.0) * 6.283
    for i in range(len(k)):
        SP.append((sx + rr[i] * math.cos(aa[i]), sy + rr[i] * math.sin(aa[i]) * 0.6, zg + 20.0)); SW.append(1.0); SC.append(D.lin3('#FFF2DC'))
    for (dx, dy) in ((-120.0, 0.0), (-120.0, 60.0)):
        SP.append((sx + dx, sy + dy, zg + 150.0)); SW.append(1.2); SC.append(D.lin3('#FF5A48'))
    # plume: a leaning column of soft rings rising 700 m, lit warm-white near the stacks, fading up
    o0 = len(PL_V)
    nring, seg_ = 14, 12
    for j in range(nring):
        h = j / (nring - 1)
        c = np.array([sx - 120 + 260 * h ** 1.4, sy + 30 + 90 * h, zg + 150 + 700 * h])
        rad = 30 + 120 * h ** 0.8
        for q in range(seg_):
            ang = 2 * math.pi * q / seg_
            PL_V.append(c + rad * np.array([math.cos(ang), math.sin(ang), 0.15 * math.sin(3 * ang + j)]))
            PL_C.append(D.lin3('#E8DCCC') * (0.42 * (1 - h) ** 2.0 + 0.03) * (0.5 + 0.5 * flare))
    for j in range(nring - 1):
        for q in range(seg_):
            q2 = (q + 1) % seg_
            PL_F.append([o0 + j * seg_ + q, o0 + j * seg_ + q2, o0 + (j + 1) * seg_ + q2, o0 + (j + 1) * seg_ + q])
D.mesh('plumes', np.array(PL_V), PL_F, mat=A.mat_prelit('plume', strength=1.6, haze_scale=1.0), pattrs={'col': np.array(PL_C, np.float32)}, smooth=True)


def mat_soft_lights(name, strength):
    """a light point with a soft core: emission falls off toward the sphere's silhouette (facing), so a 2-3 px light
    has a bright centre and soft edge (no hard speck to shimmer)"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N_ = nt.nodes; Lk = nt.links.new
    at = N_.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    aw = N_.new('ShaderNodeAttribute'); aw.attribute_name = 'w'
    hz = N_.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']; Lk(at.outputs['Color'], hz.inputs['Color'])
    lw = N_.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5
    inv = N_.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk(lw.outputs['Facing'], inv.inputs[1])
    Lk(inv.outputs[0], pw.inputs[0])
    sm = N_.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = strength; Lk(aw.outputs['Fac'], sm.inputs[0])
    sm2 = N_.new('ShaderNodeMath'); sm2.operation = 'MULTIPLY'; Lk(sm.outputs[0], sm2.inputs[0]); Lk(pw.outputs[0], sm2.inputs[1])
    e = N_.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color']); Lk(sm2.outputs[0], e.inputs['Strength'])
    tr = N_.new('ShaderNodeBsdfTransparent')
    mx = N_.new('ShaderNodeMixShader'); Lk(pw.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N_.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


P = np.array(SP); dsp = np.linalg.norm(P - CP, axis=1)
D.points('station_lights', P, np.maximum(dsp * 1.6 / cam.fpx, 6.0), mat_soft_lights('stl', 6.0 * (0.6 + 0.4 * flare)), attrs={'col': np.array(SC), 'w': np.array(SW)})

# ---------------------------------------------------------------- the towns' lights (come up behind the web)
RD = L.roads(T)
P2, Wt, Kd = L.region_lights(T, RD)
Pz = L.terrain(P2[:, 0], P2[:, 1]) - curv(P2[:, 0], P2[:, 1]) + 4.0
P3 = np.concatenate([P2, Pz[:, None]], 1)
k = B.frustum_keep(cam, P3, margin=0.02, maxd=6.0e5)
P3, Wt, Kd, P2 = P3[k], Wt[k], Kd[k], P2[k]
dist = np.linalg.norm(P3 - CP, axis=1)
# far rural points thinned with distance (the carpet would merge at 2 px): keep a fraction by the fixed hash
keep = ~((Kd == 2) & (L.hn(P2[:, 0], P2[:, 1], 9.9) > np.clip(90000.0 / dist, 0.15, 1.0)))
P3, Wt, Kd, P2, dist = P3[keep], Wt[keep], Kd[keep], P2[keep], dist[keep]
rad = dist * 1.15 / cam.fpx                            # 2.3 px across
warm = (L.hn(P3[:, 0], P3[:, 1], 3.0) < 0.06) & (Kd == 0)
colp = np.where(warm[:, None], D.lin3('#FFD7A0')[None], D.lin3('#D6E6FF')[None])
ours = np.hypot(P3[:, 0] + 700, P3[:, 1] - 200) < 4200
colp = np.where(ours[:, None], D.lin3('#FFE6C4')[None], colp)
# each light's network distance ~ its distance to its station: towns come up as the wave reaches them
own = np.argmin(np.stack([np.hypot(P2[:, 0] - sx, P2[:, 1] - sy) for (sx, sy) in STATIONS], 1), 1)
dn = np.hypot(P2[:, 0] - np.array(STATIONS)[own, 0], P2[:, 1] - np.array(STATIONS)[own, 1]) * 1.15
up = np.clip((WAVE_V * web_t - dn) / 9000.0 + 0.35, 0.35, 1.0)        # dim before the wave, full after
up = np.where(ours, 1.0, up)
Wt = np.where(Kd == 2, Wt * 1.6, np.where(Kd == 1, Wt * 1.8, Wt))
D.points('lights', P3, rad, mat_soft_lights('lights', 4.0), attrs={'col': colp, 'w': Wt * up})

# ---------------------------------------------------------------- the one cloud, at night: moonlit rim, no underglow
off = np.array([0.0, 0.0, -float(curv(K.CC[0], K.CC[1]))])
cl, H = K.cloud_object(A.mat_prelit('cloudn', haze_scale=1.0), offset=off)
CV, CT, CN = D.mesh_arrays(cl)
hgt = np.clip((CV[:, 2] - off[2] - K.CBASE) / 800.0, 0, 1)
moon = np.array([math.sin(math.radians(120)) * 0.6, math.cos(math.radians(120)) * 0.6, 0.8]); moon /= np.linalg.norm(moon)
big = H[H[:, 4] == 0]
dd = np.linalg.norm((CV - off)[:, None, :] - big[None, :, :3], axis=-1)
sd = (dd - big[None, :, 3]) / big[None, :, 3]
wgt = np.exp(-4.0 * (sd - sd.min(1, keepdims=True)))
dirs = ((CV - off)[:, None, :] - big[None, :, :3]) / np.maximum(dd[..., None], 1e-6)
nb = (wgt[..., None] * dirs).sum(1); nb /= np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-6)
nsoft = 0.8 * nb + 0.2 * CN; nsoft /= np.maximum(np.linalg.norm(nsoft, axis=1, keepdims=True), 1e-6)
lam = np.clip((nsoft @ moon + 0.3) / 1.3, 0, 1)
body = D.lin3('#24223E')[None] * (1 - hgt[:, None]) + D.lin3('#3E3C66')[None] * hgt[:, None]
body = body + D.lin3('#A8B2DC')[None] * (lam ** 1.6 * 0.70)[:, None]
# the silver rim: where the surface turns away from the camera on the moon side
vd = CV - CP; vd /= np.linalg.norm(vd, axis=1, keepdims=True)
edge = np.clip(1.0 - np.abs(np.sum(nsoft * vd, 1)), 0, 1) ** 2.5
body = body + D.lin3('#D8E0FF')[None] * (edge * np.clip(nsoft @ moon + 0.4, 0, 1) * 0.7)[:, None]
D.set_pattr(cl, 'col', body.astype(np.float32))
D.bloom(threshold=0.6, size=7, glare='BLOOM', strength=0.8)


def sea_fraction(c, step=8):
    """the fraction of the frame that shows sea (rays against the flat sea level, then the coast rule)"""
    us = np.arange(step / 2, D.W, step); vs = np.arange(step / 2, D.H, step)
    tot, n_sea = 0, 0
    for v in vs:
        for u in us:
            r = c.ray(u, v)
            tot += 1
            if r[2] >= -1e-4:
                continue
            tt = -c.pos[2] / r[2]
            x, y = c.pos[0] + r[0] * tt, c.pos[1] + r[1] * tt
            if np.hypot(x - c.pos[0], y - c.pos[1]) < 400000 and L.is_sea(x, y):
                n_sea += 1
    return n_sea / tot


cu, cvv, cz = cam.px(np.array([K.CC[0], K.CC[1], K.CBASE + 400 + off[2]]))
Vc = np.array([v.co for v in cl.data.vertices])
uu, vv_, _ = cam.px(Vc)
info = dict(build_s=round(time.time() - t0, 1), spp=spp, film_t=TF, n_lights=int(len(P3)), n_web_edges=len(edges), web_dropped=len(drop),
            cloud_px=[round(float(cu)), round(float(cvv))], cloud_width_px=round(float(uu.max() - uu.min()), 1), cloud_dist_km=round(float(cz) / 1000, 1),
            sea_fraction=round(sea_fraction(cam), 3), light_diam_px=2.3)
print('INFO', info)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    out = f'{OUT}/P_KF20.png' if pct == 100 else f'/tmp/pf/P_KF20_{pct}.png'
    info['render'] = D.render(out)
    print('RENDER', info['render'])
    if pct == 100:
        K.views(out)
        K.log(f'{OUT}/timings.json', {'P_KF20': info})
        K.save_blend(f'{K.PROOF}/P_KF20.blend')
