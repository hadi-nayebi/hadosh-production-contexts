"""Direction A, KF02 (0:05.6, line 2 "Three point two quadrillion tokens are processed every month.").
Rising from her window toward the one cloud standing over the city up the river; her question leaves her window as
the hero line while every lit window sends its own thread of grains up to the same cloud.
usage: python3.13 a_kf02.py [pct] [samples]"""
import sys
import math
import time
import numpy as np
import bpy
import dlib as D
import dlayout as L
import dbuild as B
import a_common as A
G = L.G

pct = int(sys.argv[1]) if len(sys.argv) > 1 else 100
spp = int(sys.argv[2]) if len(sys.argv) > 2 else 24
t_build = time.time()
sc = D.scene('A_KF02', samples=spp, diffuse=0, glossy=1, transparent=10)
sc.render.resolution_percentage = pct
cam = D.Cam((52.0, 10.0, 30.0), 297.0, 7.0, 24.0)
D.camera(cam, clip=(0.5, 3.0e4))
A.sky()

# ---------------------------------------------------------------- city (pre-lit faces)
blds = L.city(xmin=-5200.0, emax=2600.0) + L.towers()
cen = np.array([((b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, b['h'] / 2) for b in blds])
keep = B.frustum_keep(cam, cen, margin=0.15, maxd=9000)
blds = [b for b, k in zip(blds, keep) if k]
her = L.her_block()
blds_all = blds + [her]
V, F, K, I = B.city_arrays(blds_all)
FN, FC = B.face_normals(V, F)
S = A.sun_vec()
pal = np.array([b['pal'] for b in blds_all])[I]
shade = np.array([D.lin3(h) for h in A.PAL['shade']])[pal]
sunl = np.array([D.lin3(h) for h in A.PAL['sunlit']])[pal]
lam = np.clip((FN @ S - 0.35) / 0.5, 0, 1)
lam = lam * lam * (3 - 2 * lam)
is_roof = np.array([k.startswith('roof') for k in K])
roofc = np.where(np.array([k in ('roof_s', 'roof_n', 'roof_e', 'roof_w') for k in K])[:, None],
                 D.lin3(A.PAL['roof_gable'])[None], D.lin3(A.PAL['roof'])[None])
fc = shade * (1 - lam[:, None]) + sunl * lam[:, None]
# sloped roofs facing the sun catch it; flat roofs mirror the sky
lam_r = np.clip(FN @ S, 0, 1)
fc = np.where(is_roof[:, None], roofc * (0.85 + 0.25 * FN[:, 2:3]) * (1 - lam_r[:, None]) + sunl * 0.9 * lam_r[:, None], fc)
# per corner: ground occlusion (walls darker at the foot), so blocks stand on the street
Tri, Src = B.tri_faces(F)
corner_col = np.zeros((len(V), 3), np.float32)
for j, f in enumerate(F):
    for vi in f:
        z = V[vi, 2]
        ao = 0.62 + 0.38 * min(1.0, z / 14.0) if not is_roof[j] else 1.0
        corner_col[vi] = fc[j] * ao
# albedo (used only by direction C, which lights the set physically): facade families and roof materials
ALB_F = np.array([D.lin3(h) for h in ('#E8D9BE', '#D9A788', '#C9CDB0', '#E6C27E', '#B9C4CF')])
ALB_R = {'roof': D.lin3('#8A8F98'), 'gable': D.lin3('#B5624A'), 'mansard': D.lin3('#5E6A80'), 'tower': D.lin3('#9A9EA6')}
falb = ALB_F[pal].copy()
roofk = np.array([blds_all[i]['roof'] for i in I])
for j in range(len(F)):
    if is_roof[j]:
        falb[j] = ALB_R['gable'] if roofk[j] == 'gable' and K[j] != 'roof' else (ALB_R['mansard'] if roofk[j] == 'mansard' and K[j] != 'roof' else ALB_R['roof'])
corner_alb = np.zeros((len(V), 3), np.float32)
for j, f in enumerate(F):
    corner_alb[f] = falb[j]
cityo = D.mesh('city', V, Tri, mat=A.mat_prelit('city'), pattrs={'col': corner_col, 'alb': corner_alb})

B.landmark_objs(A.mat_prelit('lm_body', const=A.PAL['shade'][0]), A.mat_prelit('lm_roof', const='#5E5878'))

# ---------------------------------------------------------------- windows: few, warm, in clusters (lit flats)
WV, WF, WC = [], [], []
lit_fac = []
for bi, b in enumerate(blds_all):
    dist = np.linalg.norm(cen[0] * 0 + np.array([(b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, 10]) - cam.pos)
    if dist > 2600 or b is her:
        continue
    lit = 0.10 if dist < 1200 else 0.07
    for (c, n, ww, wh, on, warm) in L.windows(b, faces=('wall_s', 'wall_e'), lit=lit):
        if not on:
            continue
        sc_ = 1.0 if dist < 900 else 1.4          # far windows a touch larger so they read as a point, not a hair
        c = np.array(c)
        if n[1] != 0:
            du = np.array([ww / 2 * sc_, 0, 0])
        else:
            du = np.array([0, ww / 2 * sc_, 0])
        dv = np.array([0, 0, wh / 2 * sc_])
        o = len(WV)
        WV += [c - du - dv, c + du - dv, c + du + dv, c - du + dv]
        WF.append([o, o + 1, o + 2, o + 3])
        col = D.lin3(A.PAL['win']) if warm < 0.7 else (D.lin3(A.PAL['win2']) if warm < 0.93 else D.lin3(A.PAL['win_tv']))
        WC += [col] * 4
        lit_fac.append((c, n, dist))
D.mesh('windows', np.array(WV), WF, mat=A.mat_prelit('win', strength=2.2, haze_scale=1.6), pattrs={'col': np.array(WC)})

# ---------------------------------------------------------------- ground, river, quays, sea
gm = A.mat_prelit('ground', const=A.PAL['ground'])
D.mesh('ground', np.array([[-9000, -6000, 0], [40, -6000, 0], [40, 6000, 0], [-9000, 6000, 0]]), [[0, 1, 2, 3]], mat=gm)
xs = np.arange(-7000, 41, 20.0)
RV, RF = [], []
for i, x in enumerate(xs):
    RV += [(x, G.river_y(x) - G.river_w(x), 0.4), (x, G.river_y(x) + G.river_w(x), 0.4)]
    if i:
        RF.append([2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1])
wat = A.mat_water('water')
D.mesh('river', np.array(RV), RF, mat=wat)
D.mesh('sea', np.array([[40, -8000, 0.4], [9000, -8000, 0.4], [9000, 9000, 0.4], [40, 9000, 0.4]]), [[0, 1, 2, 3]], mat=wat)
# quay tops and walls (the embankment's lit edge is the line that draws the river)
QV, QF, QC = [], [], []
for side in (1, -1):
    for i, x in enumerate(xs[:-1]):
        x1 = xs[i + 1]
        ya0 = G.river_y(x) + side * G.river_w(x); ya1 = G.river_y(x1) + side * G.river_w(x1)
        yb0 = G.bank_line(x, side); yb1 = G.bank_line(x1, side)
        o = len(QV)
        QV += [(x, ya0, 3.0), (x1, ya1, 3.0), (x1, yb1, 3.0), (x, yb0, 3.0)]
        QF.append([o, o + 1, o + 2, o + 3])
        QC += [D.lin3('#433D58')] * 4
        o = len(QV)
        QV += [(x, ya0, 0.4), (x1, ya1, 0.4), (x1, ya1, 3.0), (x, ya0, 3.0)]
        QF.append([o, o + 1, o + 2, o + 3])
        # the river wall facing the sun-side (south wall faces north, catching the afterglow)
        QC += [D.lin3('#6D5D78') if side < 0 else D.lin3('#3A3550')] * 4
D.mesh('quays', np.array(QV), QF, mat=A.mat_prelit('quay'), pattrs={'col': np.array(QC)})

# ---------------------------------------------------------------- embankment trees (in pairs at street mouths) + lamps
TS, LP = [], []
for side in (1, -1):
    x = -2400.0
    k = 0
    while x < 20:
        yb = G.bank_line(x, side) - side * 6.0
        if not any(abs(x - bx) < 35 for bx in G.BRIDGES) and not (side > 0 and -30 < x < 32):
            for dx in (0.0, 9.0):          # a pair
                r = 3.4 + 0.5 * L.h(x, side, dx)
                TS.append((x + dx, yb, 3.0 + 2.6 + r * 0.9, r))
                TS.append((x + dx + 0.8, yb + 0.6 * side, 3.0 + 2.6 + r * 1.5, r * 0.75))
        LP.append((x + 22.0, G.river_y(x + 22) + side * (G.river_w(x + 22) + 1.2), 7.5))
        x += 46.0
        k += 1
TS = np.array(TS)
tk = B.frustum_keep(cam, TS[:, :3], 0.1, 4000)
TS = TS[tk]
tv, tf, tc = [], [], []
# trees as smooth low-poly spheres, pre-lit: dark with a warm rim toward the sun
uv = [(th, ph) for th in np.linspace(0, math.pi, 7) for ph in np.linspace(0, 2 * math.pi, 11)[:-1]]
for (x, y, z, r) in TS:
    o = len(tv)
    for (th, ph) in uv:
        n = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
        tv.append((x + r * n[0], y + r * n[1], z + r * 0.85 * n[2]))
        lt = max(0.0, float(n @ S)) ** 1.5
        tc.append(D.lin3('#2F3442') * (0.8 + 0.3 * n[2]) * (1 - lt) + D.lin3('#B98A6A') * lt)
    for i in range(6):
        for j in range(10):
            a = o + i * 10 + j; b = o + i * 10 + (j + 1) % 10
            tf.append([a, a + 10, b + 10, b])          # outward winding
D.mesh('trees', np.array(tv), tf, mat=A.mat_prelit('trees'), pattrs={'col': np.array(tc)}, smooth=True)
LP = np.array(LP)
LP = LP[B.frustum_keep(cam, LP, 0.1, 3000)]
dl = np.linalg.norm(LP - cam.pos, axis=1)
D.points('lamps', LP, np.clip(dl * 0.0016, 0.25, 4.0), A.mat_glow('lamp', '#FFD28C', strength=6.0, haze_scale=1.5))

# ---------------------------------------------------------------- her block: open window, her room, her
x0, x1, y0, y1, hp = G.BLOCK
room_col = D.lin3('#E8A866')
# the open window: a lit interior box behind the opening
ox0, ox1, oz0, oz1 = -0.85, 0.85, G.HER_SILL, G.HER_HEAD
iv = np.array([[ox0 - 1.4, y0 + 0.02, oz0 - 0.9], [ox1 + 1.4, y0 + 0.02, oz0 - 0.9], [ox1 + 1.4, y0 + 4.5, oz0 - 0.9], [ox0 - 1.4, y0 + 4.5, oz0 - 0.9],
               [ox0 - 1.4, y0 + 0.02, oz1 + 0.5], [ox1 + 1.4, y0 + 0.02, oz1 + 0.5], [ox1 + 1.4, y0 + 4.5, oz1 + 0.5], [ox0 - 1.4, y0 + 4.5, oz1 + 0.5]])
ic = [D.lin3('#B86E40'), D.lin3('#B86E40'), D.lin3('#E9A866'), D.lin3('#E9A866'),
      D.lin3('#7A4A40'), D.lin3('#7A4A40'), D.lin3('#F2BE7C'), D.lin3('#F2BE7C')]
D.mesh('her_room', iv, [[0, 1, 2, 3], [3, 2, 6, 7], [0, 3, 7, 4], [1, 5, 6, 2], [4, 7, 6, 5]], mat=A.mat_prelit('room', strength=1.4), pattrs={'col': np.array(ic)})
# cut the facade: her block was drawn whole above; a dark reveal frame + a lit opening quad in front of the wall
fr = A.mat_prelit('reveal', const='#2C2840')
for (a0, a1, b0, b1) in ((ox0 - 0.18, ox0, oz0 - 0.1, oz1 + 0.2), (ox1, ox1 + 0.18, oz0 - 0.1, oz1 + 0.2), (ox0 - 0.18, ox1 + 0.18, oz1, oz1 + 0.2)):
    D.mesh('rv', np.array([[a0, y0 - 0.06, b0], [a1, y0 - 0.06, b0], [a1, y0 - 0.06, b1], [a0, y0 - 0.06, b1]]), [[0, 1, 2, 3]], mat=fr)
D.mesh('opening', np.array([[ox0, y0 - 0.03, oz0], [ox1, y0 - 0.03, oz0], [ox1, y0 - 0.03, oz1], [ox0, y0 - 0.03, oz1]]), [[0, 1, 2, 3]],
       mat=A.mat_prelit('opening', strength=1.5), pattrs={'col': np.array([D.lin3('#C87A48'), D.lin3('#C87A48'), D.lin3('#F2C07C'), D.lin3('#F2C07C')])})
# her: a silhouette at the desk inside the light (a backlit shape, 0.6 m in)
body, hair, phone, mouth = L.figure('sit', at=(0.25, y0 + 1.25, G.HER_FLOOR), facing=-90.0)
fo = B.figure_obj('her', np.concatenate([body, hair]), voxel=0.012, mat=A.mat_prelit('her', const='#2A2236'))
# her other windows on this facade: a few lit, most dark glass (the near facade has the most detail in the frame)
GV, GF, GC = [], [], []
for fl in range(1, 7):
    for k in range(-7, 9):
        cx = k * 3.4
        if abs(cx) < 1.5 and fl == 6:
            continue
        z = fl * L.STOREY + 1.55
        on = L.h(k // 2, fl, 9.1) < 0.14
        col = D.lin3('#F7BC72') if on else D.lin3('#3B3450')
        o = len(GV)
        GV += [(cx - 0.68, y0 - 0.04, z - 0.9), (cx + 0.68, y0 - 0.04, z - 0.9), (cx + 0.68, y0 - 0.04, z + 0.9), (cx - 0.68, y0 - 0.04, z + 0.9)]
        GF.append([o, o + 1, o + 2, o + 3])
        GC += [col * (0.85 if on else 1.0)] * 2 + [col] * 2
D.mesh('her_wins', np.array(GV), GF, mat=A.mat_prelit('herwins', strength=1.6), pattrs={'col': np.array(GC)})

# ---------------------------------------------------------------- the hero cloud
CC = (-3150.0, 900.0)
heads = L.cloud(centre=CC, base=420.0, scale=0.95, gens=2)
import os as _o
cl = B.cloud_obj('cloud', heads, 420.0, voxel=11.0, fillet=0, mat=A.mat_cloud('cloud') if not _o.environ.get('CPLAIN') else A.mat_prelit('cl2', haze_scale=2.2))
CV, CT, CN = D.mesh_arrays(cl)
pools = [(CC[0], CC[1], 480.0, 0.8), (CC[0] + 330, CC[1] + 140, 260.0, 0.5), (CC[0] - 300, CC[1] - 150, 280.0, 0.45)]
D.set_pattr(cl, 'col', A.cloud_light(CV, CN, heads, 420.0, pools))

# ---------------------------------------------------------------- streams: grains rising from lit windows to the cloud
# the flow: embers of light rising from the lit windows under the cloud into its base (a soft rising rain of sparks,
# not lines): every mote belongs to one window's path (window at its foot, the base at its head); the paths lean a
# quarter of the way toward the cloud's heart, all alike, so the columns never cross; a mote's place along its path
# and its small sideways drift come from the hash; motes brighten and grow as they near the cloud (the words gather)
far = []
for (c, n, dist) in lit_fac:
    c = np.asarray(c, float)
    if np.hypot(c[0] - CC[0], c[1] - CC[1]) < 1150 and dist > 1300 and L.h(c[0], c[1], 6.6) < 0.12:
        far.append(c)
nC = len(far)
mote_P, mote_R, mote_W = [], [], []
for i, c in enumerate(far):
    tgt = np.array([c[0] + 0.25 * (CC[0] - c[0]), c[1] + 0.25 * (CC[1] - c[1]), 430.0])
    for k in range(10):
        t = (k + L.h(i, k, 0.7)) / 10.0
        p_ = c + (tgt - c) * np.array([t ** 2, t ** 2, t])
        sw = 18.0 * t
        p_ = p_ + np.array([(L.h(i, k, 1.9) - 0.5) * sw, (L.h(i, k, 3.1) - 0.5) * sw, 0.0])
        z = cam.cam(p_)[2]
        mote_P.append(p_); mote_R.append(z * (0.8 + 0.9 * t) * (0.8 + 0.4 * L.h(i, k, 4.4)) / cam.fpx); mote_W.append((0.35 + 0.65 * t) * (1.0 - min(1.0, max(0.0, (t - 0.55) / 0.4)) ** 1.2))
D.points('motes', np.array(mote_P), np.array(mote_R), A.mat_glow_w('mote', A.PAL['honey_hi'], strength=4.5, haze_scale=5.0), attrs={'w': np.array(mote_W)})
# ---------------------------------------------------------------- her line: "hamburger near me?" + its trail
win = np.array([0.0, y0 - 0.2, (G.HER_SILL + G.HER_HEAD) / 2])
txt_loc = np.array([-6.0, y0 - 15.0, 26.6])
tob, em_m = B.text_aligned('line', 'hamburger near me?', cam, txt_loc, 70.0, D.mat_emit('cream', A.PAL['cream'], 1.0))
trail = B.bezier(win, win + np.array([-1.0, -4.0, 3.0]), txt_loc + np.array([4.0, 2.0, -5.0]), txt_loc + np.array([0.5, 0.5, -1.4]), 60)
zt = cam.cam(trail)[:, 2]
tt = np.linspace(0, 1, len(trail))
tr_ob = B.tube('trail', trail, zt * (1.0 + 2.2 * tt) / cam.fpx, A.mat_thread('trailm', A.PAL['honey_hi'], strength=3.0), seg=8)
D.set_pattr(tr_ob, 't', np.repeat(tt, 8) * 0.6 + 0.4)
D.bloom(threshold=0.9, size=7, glare='BLOOM', strength=0.6)
t_build = time.time() - t_build
import os as _os
out = f'{D.DIR}/renders/A_KF02.png' if pct == 100 else f'/tmp/dirs/A_KF02_{pct}_' + _os.environ.get('TAG', 'x') + '.png'
import os
os.makedirs('/tmp/dirs', exist_ok=True)
tm = D.render(out)
u, v, z = cam.px(txt_loc)
wu, wv, _ = cam.px(win)
info = dict(text_box=B.text_bbox(cam, tob), win_px=[round(float(wu)), round(float(wv))], build_s=round(t_build, 1), render=tm, spp=spp, text_em_px=round(D.em_px(cam, txt_loc, em_m), 1), text_centre_px=[round(float(u)), round(float(v))],
            n_buildings=len(blds_all), n_motes=len(mote_P), n_streams=nC)
print('INFO', info)
if pct == 100:
    D.log(f'{D.DIR}/renders/timings.json', {'A_KF02': info})
    D.save_blend(f'{D.DIR}/A_KF02.blend')
