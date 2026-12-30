"""Proof KF02 (film 5.6 s, line 2 "Three point two quadrillion tokens are processed every month.").
Rising away from her window: her question leaves her window as the hero line and its tokens rise to the one cloud
standing over the city up the river, joining the flow that rises from lit windows along the river under it.
The move (for the type check and the moving test): 2 s through the key, a crane up and back with a 15 deg turn
toward the cloud (frames 1-60, the key at frame 46).
usage: python3.13 p_kf02.py still [pct] [spp]
       python3.13 p_kf02.py move  [pct] [spp] [first last]   (frames under frames/kf02/, timings logged)
       python3.13 p_kf02.py typecrop [spp]                   (every frame, cropped to the line, for the type check)"""
import sys
import os
import math
import time
import json
import numpy as np
import bpy
import pkit as K
import pfacade as F
import ptowers as T

D, L, A, B, G = K.D, K.L, K.A, K.B, K.G
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
pct = int(sys.argv[2]) if len(sys.argv) > 2 and MODE != 'typecrop' else 100
spp = int(sys.argv[3]) if len(sys.argv) > 3 and MODE != 'typecrop' else (int(sys.argv[2]) if MODE == 'typecrop' and len(sys.argv) > 2 else 24)
KEY_T = 5.6
F_KEY = 46
NF = 60
t_build = time.time()
sc = K.scene('P_KF02', spp=spp, glossy=1, transparent=12, blur=(MODE == 'move'), pct=pct)
sc.frame_start, sc.frame_end = 1, NF
sc.frame_set(F_KEY)

# ---------------------------------------------------------------- the camera move: a steady pull back through the key
# (4 m/s back along the view, 0.6 m/s up, turning 2 deg/s toward the cloud): the line stays over the roof mass on every
# frame and never leaves the frame (the first plan, a crane up from her window, put the line on the sky: 0.6:1)
KPOS = np.array([52.0, 9.5, 31.0]); KB, KP = 296.0, 7.0


def cam_at(f):
    t = (f - F_KEY) / K.FPS
    c0 = D.Cam(KPOS, KB, KP, 24.0)
    fh = np.array([c0.fwd[0], c0.fwd[1], 0.0]); fh /= np.linalg.norm(fh)
    return D.Cam(KPOS - fh * 4.0 * t + np.array([0, 0, 0.6 * t]), KB - 2.0 * t, KP + 0.3 * t, 24.0)


cam = cam_at(F_KEY)
co = D.camera(cam, clip=(0.3, 3.0e4))
for f in range(1, NF + 1):
    c = cam_at(f)
    R, U, Fw, p = c.right, c.up, c.fwd, c.pos
    from mathutils import Matrix
    co.matrix_world = Matrix(((R[0], U[0], -Fw[0], p[0]), (R[1], U[1], -Fw[1], p[1]), (R[2], U[2], -Fw[2], p[2]), (0, 0, 0, 1)))
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
sc.frame_set(F_KEY)
A.sky()
CAMS = [cam_at(f) for f in range(1, NF + 1)]

# ---------------------------------------------------------------- generic city (A's pre-lit rule; haze and silhouette)
quay = F.quay_blocks()
qkey = set((round(b['x0'], 2), round(b['y0'], 2)) for b in quay)
blds = [b for b in L.city(xmin=-5200.0, emax=2600.0) if (round(b['x0'], 2), round(b['y0'], 2)) not in qkey]
cen = np.array([((b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, b['h'] / 2) for b in blds])
keep = np.zeros(len(blds), bool)
for c in CAMS[::10] + [CAMS[-1]]:
    keep |= B.frustum_keep(c, cen, margin=0.15, maxd=9000)
blds = [b for b, k in zip(blds, keep) if k]
V, Fc, Kd, I = B.city_arrays(blds)
FN, FC = B.face_normals(V, Fc)
S = A.sun_vec()
pal = np.array([b['pal'] for b in blds])[I]
shade = np.array([D.lin3(h) for h in A.PAL['shade']])[pal]
sunl = np.array([D.lin3(h) for h in A.PAL['sunlit']])[pal]
lam = np.clip((FN @ S - 0.35) / 0.5, 0, 1); lam = lam * lam * (3 - 2 * lam)
is_roof = np.array([k.startswith('roof') for k in Kd])
roofc = np.where(np.array([k in ('roof_s', 'roof_n', 'roof_e', 'roof_w') for k in Kd])[:, None], D.lin3(A.PAL['roof_gable'])[None], D.lin3(A.PAL['roof'])[None])
fc = shade * (1 - lam[:, None]) + sunl * lam[:, None]
lam_r = np.clip(FN @ S, 0, 1)
fc = np.where(is_roof[:, None], roofc * (0.85 + 0.25 * FN[:, 2:3]) * (1 - lam_r[:, None]) + sunl * 0.9 * lam_r[:, None], fc)
Tri, Src = B.tri_faces(Fc)
corner_col = np.zeros((len(V), 3), np.float32)
for j, f in enumerate(Fc):
    for vi in f:
        ao = 0.62 + 0.38 * min(1.0, V[vi, 2] / 14.0) if not is_roof[j] else 1.0
        corner_col[vi] = fc[j] * ao
D.mesh('city', V, Tri, mat=A.mat_prelit('city'), pattrs={'col': corner_col})
B.landmark_objs(A.mat_prelit('lm_body', const=A.PAL['shade'][0]), A.mat_prelit('lm_roof', const='#5E5878'))
# lit windows of the generic city: few, warm, in clusters, at least 2 px
WV, WF, WC, lit_fac = [], [], [], []
for b in blds:
    dist = float(np.linalg.norm(np.array([(b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, 10]) - cam.pos))
    if dist > 3200:
        continue
    for (c, n, ww, wh, on, warm) in L.windows(b, faces=('wall_s', 'wall_e', 'wall_n'), lit=0.10 if dist < 1200 else 0.07):
        if not on:
            continue
        sc_ = max(1.0, (2.2 * dist / cam.fpx) / ww)
        c = np.array(c)
        du = np.array([ww / 2 * sc_, 0, 0]) if n[1] != 0 else np.array([0, ww / 2 * sc_, 0])
        dv = np.array([0, 0, wh / 2 * max(1.0, sc_ * 0.8)])
        o = len(WV)
        WV += [c - du - dv, c + du - dv, c + du + dv, c - du + dv]
        WF.append([o, o + 1, o + 2, o + 3])
        col = D.lin3(A.PAL['win']) if warm < 0.7 else (D.lin3(A.PAL['win2']) if warm < 0.93 else D.lin3(A.PAL['win_tv']))
        WC += [col] * 4
        lit_fac.append((c, np.array(n, float), dist, b))
D.mesh('windows', np.array(WV), WF, mat=A.mat_prelit('win', strength=2.2, haze_scale=1.6), pattrs={'col': np.array(WC)})

# ---------------------------------------------------------------- the towers (three archetypes)
T.build(cam, A.mat_prelit('towers'), A.mat_prelit('twin', strength=2.2, haze_scale=1.6))

# ---------------------------------------------------------------- her block and the quay neighbours (baked skin)
F.load_baked(K.BAKE + '/blocks_baked.blend', tint={'quay': 0.42})
Mtmp = F.painted_mats()
objs, recs = F.build_block(lambda n: Mtmp[n])
for ob in objs.values():
    bpy.data.objects.remove(ob)
F.windows_mesh(recs)
F.quay_windows(quay)
F.balconies(A.mat_prelit('bslab', const='#5A4E6A', haze_scale=8), A.mat_prelit('brail', const='#1E1A28', haze_scale=8))

# ---------------------------------------------------------------- ground, river, quays, trees, lamps (A)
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
QV, QF, QC = [], [], []
for side in (1, -1):
    for i, x in enumerate(xs[:-1]):
        x1 = xs[i + 1]
        ya0 = G.river_y(x) + side * G.river_w(x); ya1 = G.river_y(x1) + side * G.river_w(x1)
        yb0 = G.bank_line(x, side); yb1 = G.bank_line(x1, side)
        o = len(QV)
        QV += [(x, ya0, 3.0), (x1, ya1, 3.0), (x1, yb1, 3.0), (x, yb0, 3.0)]
        QF.append([o, o + 1, o + 2, o + 3]); QC += [D.lin3('#433D58')] * 4
        o = len(QV)
        QV += [(x, ya0, 0.4), (x1, ya1, 0.4), (x1, ya1, 3.0), (x, ya0, 3.0)]
        QF.append([o, o + 1, o + 2, o + 3]); QC += [D.lin3('#6D5D78') if side < 0 else D.lin3('#3A3550')] * 4
D.mesh('quays', np.array(QV), QF, mat=A.mat_prelit('quay'), pattrs={'col': np.array(QC)})
TS, LP = [], []
for side in (1, -1):
    x = -2400.0
    while x < 20:
        yb = G.bank_line(x, side) - side * 6.0
        if not any(abs(x - bx) < 35 for bx in G.BRIDGES) and not (side > 0 and -30 < x < 32):
            for dx in (0.0, 9.0):
                r = 3.4 + 0.5 * L.h(x, side, dx)
                TS.append((x + dx, yb, 3.0 + 2.6 + r * 0.9, r))
                TS.append((x + dx + 0.8, yb + 0.6 * side, 3.0 + 2.6 + r * 1.5, r * 0.75))
        LP.append((x + 22.0, G.river_y(x + 22) + side * (G.river_w(x + 22) + 1.2), 7.5))
        x += 46.0
TS = np.array(TS)
TS = TS[B.frustum_keep(cam, TS[:, :3], 0.2, 4000)]
tv, tf, tc = [], [], []
uvs = [(th, ph) for th in np.linspace(0, math.pi, 7) for ph in np.linspace(0, 2 * math.pi, 11)[:-1]]
for (x, y, z, r) in TS:
    o = len(tv)
    for (th, ph) in uvs:
        n = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
        # a lumpy crown (three soft lobes by the hash), not a ball
        rr = r * (1.0 + 0.12 * math.sin(3 * ph + L.h(x, y, 1.0) * 6) * math.sin(th))
        tv.append((x + rr * n[0], y + rr * n[1], z + rr * 0.85 * n[2]))
        lt = max(0.0, float(n @ S)) ** 1.5
        tc.append(D.lin3('#3A3E4C') * (0.8 + 0.3 * n[2]) * (1 - lt) + D.lin3('#B98A6A') * lt)
    for i in range(6):
        for j in range(10):
            a = o + i * 10 + j; b_ = o + i * 10 + (j + 1) % 10
            tf.append([a, a + 10, b_ + 10, b_])
D.mesh('trees', np.array(tv), tf, mat=A.mat_prelit('trees'), pattrs={'col': np.array(tc)}, smooth=True)
LP = np.array(LP)
LP = LP[B.frustum_keep(cam, LP, 0.2, 3000)]
dl = np.linalg.norm(LP - cam.pos, axis=1)
D.points('lamps', LP, np.clip(dl * 1.2 / cam.fpx, 0.25, 4.0), A.mat_glow('lamp', '#FFD28C', strength=5.0, haze_scale=1.5))

# ---------------------------------------------------------------- her room, her (lit face), the neighbour's lit room
x0b, x1b, y0, y1b, hp = G.BLOCK
FL = G.HER_FLOOR
LAMP = np.array([-1.3, y0 + 2.6, FL + 1.55])
HER_AT = np.array([0.35, y0 + 1.9, FL]); HER_YAW = -17.5
_fw = np.array([math.sin(math.radians(HER_YAW)), -math.cos(math.radians(HER_YAW)), 0.0])
SCREEN = HER_AT + _fw * 0.60 + np.array([0, 0, 0.98])


def room(name, xc, depth, lp, lc, k, amb, z0=FL, z1=FL + 2.95, w=4.3):
    RV, RF, RC = [], [], []
    xa, xb = xc - w / 2, xc + w / 2
    faces = [(np.array([0, -1.0, 0]), [(xa, y0 + depth, z0), (xb, y0 + depth, z0), (xb, y0 + depth, z1), (xa, y0 + depth, z1)]),
             (np.array([0, 0, 1.0]), [(xa, y0 + 0.28, z0), (xb, y0 + 0.28, z0), (xb, y0 + depth, z0), (xa, y0 + depth, z0)]),
             (np.array([0, 0, -1.0]), [(xa, y0 + depth, z1), (xb, y0 + depth, z1), (xb, y0 + 0.28, z1), (xa, y0 + 0.28, z1)]),
             (np.array([1.0, 0, 0]), [(xa, y0 + 0.28, z0), (xa, y0 + depth, z0), (xa, y0 + depth, z1), (xa, y0 + 0.28, z1)]),
             (np.array([-1.0, 0, 0]), [(xb, y0 + depth, z0), (xb, y0 + 0.28, z0), (xb, y0 + 0.28, z1), (xb, y0 + depth, z1)])]
    for (n, P) in faces:
        P = np.array(P, float); a, b_, c4 = P[0], P[1], P[3]
        base = len(RV)
        for j in range(9):
            for i in range(9):
                p = a + (b_ - a) * i / 8 + (c4 - a) * j / 8
                v = lp - p; dd = np.linalg.norm(v)
                RV.append(p); RC.append(amb + lc * k * max(0.0, float(n @ (v / dd))) / (1 + (dd / 2.2) ** 2))
        for j in range(8):
            for i in range(8):
                q = base + j * 9 + i
                RF.append([q, q + 1, q + 10, q + 9])
    return D.mesh(name, np.array(RV), RF, mat=A.mat_prelit(name + '_m', haze_scale=8), pattrs={'col': np.array(RC, np.float32)})


room('her_room', 0.0, 4.2, LAMP, D.lin3('#FFC27A'), 2.4, D.lin3('#4A3440'))
room('nb_room', -4.5, 4.2, np.array([-5.2, y0 + 2.8, FL + 1.6]), D.lin3('#FFC27A'), 2.8, D.lin3('#4A3440'))
B.box('desk', (0.35, y0 + 1.05, FL + 0.74), (1.4, 0.65, 0.04), mat=A.mat_prelit('desk', const='#3A2A2A', haze_scale=8))
lamps_her = [(SCREEN, '#CFE0F6', 1.6, 0.55, 0.3), (LAMP, '#FFC27A', 1.2, 1.4, 0.5)]
B.box('chair', tuple(HER_AT - _fw * 0.05 + np.array([0, 0, 0.47])), (0.45, 0.45, 0.06), mat=A.mat_prelit('chair', const='#2E2430', haze_scale=8))
K.person_lit('her', 'typing', 'focused', tuple(HER_AT), HER_YAW, lamps_her, amb=('#6A5A78', 0.5),
             rim=((-0.6, -0.4, 0.5), '#FFC79A', 0.25), tag='her', haze=8.0, screen_col='#DCE8F6')

# ---------------------------------------------------------------- the one cloud
cm_ = A.mat_cloud('cloud')
for n_ in cm_.node_tree.nodes:
    if n_.bl_idname == 'ShaderNodeGroup':
        n_.inputs['Scale'].default_value = 6.0          # less air on the hero cloud: its value design survives at 3 km
cl, H = K.cloud_object(cm_)
K.cloud_dusk_colours(cl, H)

# ---------------------------------------------------------------- her line, her thread and the token flow
win = np.array([0.0, y0 - 0.25, (G.HER_SILL + G.HER_HEAD) / 2 + 0.2])
# the line: centred on screen at (960, 772), at the depth where it stands in the open air over the quay road (y 24),
# so its whole plane is in front of her block's facade
_r = cam.ray(960.0, 772.0)
txt_loc = cam.pos + _r * ((24.0 - cam.pos[1]) / _r[1])
tob, em_m = B.text_aligned('line', 'hamburger near me?', cam, txt_loc, 74.0, D.mat_emit('cream', A.PAL['cream'], 1.0))
gbox = B.text_bbox(cam, tob)
# the thread: her window -> the line's last letter's foot (8 px wide, a little thinner at the window)
right_end = txt_loc + cam.right * (em_m * 5.30) + cam.up * (em_m * 0.62)
thread = B.bezier(win, win + np.array([-0.5, -4.0, 2.2]), right_end + np.array([3.5, 1.0, -2.6]), right_end, 70)
tt = np.linspace(0, 1, len(thread))
th_ob = K.tube_px('thread', thread, cam, 8.0, A.mat_thread('thm', A.PAL['honey_hi'], strength=3.0), taper=0.65 + 0.35 * np.clip(tt / 0.3, 0, 1))
D.set_pattr(th_ob, 't', np.repeat(0.45 + 0.55 * tt, 10))

# sources: lit windows on the river fronts the camera sees (generic city and quay blocks), one per screen bin
dg = bpy.context.evaluated_depsgraph_get()
cand = []
qlit = []
for b_ in quay:
    faces = ('wall_s', 'wall_e') if b_['side'] > 0 else ('wall_n', 'wall_e')
    for (c, n, ww, wh, on, warm) in L.windows(b_, faces=faces, lit=0.12):
        if on:
            qlit.append((np.array(c) + np.array(n) * 0.02, np.array(n, float), 0.0, b_))
for (c, n, dist, b_) in lit_fac + qlit:
    if not (-1300 < c[0] < -60):
        continue
    p = c + n * 0.6
    u_, v_, z_ = cam.px(p)
    if not (40 < u_ < 900 and 640 < v_ < 1000):
        continue
    vis = True
    for cc in (CAMS[0], cam, CAMS[-1]):
        dv = p - cc.pos
        ln = float(np.linalg.norm(dv))
        hit = sc.ray_cast(dg, tuple(cc.pos), tuple(dv / ln), distance=ln - 1.0)
        if hit[0]:
            vis = False
            break
    if vis:
        cand.append((p, u_, z_))
src = []
for u0 in np.arange(40, 900, 64.0):
    sub = [c for c in cand if u0 <= c[1] < u0 + 64]
    if sub:
        src.append(min(sub, key=lambda c: c[2])[0])          # the nearest window in the bin (largest on screen)
src = np.array(src)
CCx, CCy = K.CC
us, _, _ = cam.px(src)
order = np.argsort(us)
n_s = len(src)
paths = []
# destinations under the cloud's heart along the camera's right axis (narrower than the sources: the column narrows),
# assigned in screen order; the right-most is her stream's
dest_u = np.linspace(-430, 260, n_s + 1)
_fh = np.array([cam.fwd[0], cam.fwd[1], 0.0]); _fh /= np.linalg.norm(_fh)
DC = np.array([CCx, CCy, K.CBASE - 165.0]) - _fh * 380.0          # under the front half of the base: the fade is seen in open sky
for rank, si in enumerate(order):
    s_ = src[si]
    d = DC + np.array([cam.right[0], cam.right[1], 0]) * dest_u[rank]
    rise = d[2] - s_[2]
    P = K.bezier_pts(s_, s_ + (d - s_) * 0.30 + np.array([0, 0, rise * 0.14]), s_ + (d - s_) * 0.70 + np.array([0, 0, rise * 0.05]), d, 64)
    paths.append(P)
def build_paths(assign):
    out = []
    for rank, si in enumerate(order):
        s_ = src[si]
        d = DC + np.array([cam.right[0], cam.right[1], 0]) * dest_u[assign[rank]]
        rise = d[2] - s_[2]
        out.append(K.bezier_pts(s_, s_ + (d - s_) * 0.30 + np.array([0, 0, rise * 0.14]), s_ + (d - s_) * 0.70 + np.array([0, 0, rise * 0.05]), d, 64))
    return out


assign = list(range(n_s))
for it in range(40):
    paths = build_paths(assign)
    bad = set()
    for cc in (cam, CAMS[0], CAMS[-1]):
        bad |= set(K.streams_crossings(cc, paths, cut=(0.0, 0.9)))
    if not bad:
        break
    i, j = sorted(bad)[0]
    assign[i], assign[j] = assign[j], assign[i]
d_her = DC + np.array([cam.right[0], cam.right[1], 0]) * dest_u[-1]
right_end2 = right_end + cam.right * em_m * 0.05
rise_h = d_her[2] - right_end2[2]
P_her = K.bezier_pts(right_end2, right_end2 + (d_her - right_end2) / 3 + np.array([0, 0, rise_h * 0.03]), right_end2 + (d_her - right_end2) * 2 / 3 + np.array([0, 0, rise_h * 0.015]), d_her, 160)
paths_all = paths + [P_her]
cross = K.streams_crossings(cam, paths_all, cut=(0.0, 0.9))
per = [22] * len(paths) + [46]
spd = [0.055] * len(paths) + [0.035]
spx = [2.6] * len(paths) + [3.4]
lpx = [42.0] * len(paths) + [46.0]
br = [0.85] * len(paths) + [1.0]
ZF = (K.CBASE - 360.0, K.CBASE - 182.0)         # every token and thread is gone 170 m under the base (below the pouches)
tok, po = K.token_system('tokens', paths_all, per, co, cam.fpx, K.mat_token('tokm', A.PAL['honey_hi'], strength=5.0, haze_scale=5.0),
                         spx=spx, lpx=lpx, spd=spd, br=br, fade=(0.97, 0.99), t0=KEY_T - F_KEY / K.FPS, zfade=ZF)
smat = K.mat_stream('streamm', A.PAL['honey_hi'], strength=2.2, alpha=0.13)
for i, P in enumerate(paths):
    K.stream_thread(f'stream{i}', P, cam, 2.2, 2.0, smat, ZF)
K.stream_thread('her_stream', P_her, cam, 7.0, 2.4, K.mat_stream('herstreamm', A.PAL['honey_hi'], strength=3.0, alpha=0.85), ZF, fin=0.002)

D.bloom(threshold=0.9, size=7, glare='BLOOM', strength=0.55)
t_build = time.time() - t_build
info = dict(build_s=round(t_build, 1), spp=spp, n_buildings=len(blds), n_quay=len(quay), n_sources=n_s, crossings=cross,
            text_em_px=round(float(D.em_px(cam, txt_loc, em_m)), 1), text_box=gbox)
print('INFO', info)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    out = f'{OUT}/P_KF02.png' if pct == 100 else f'/tmp/pf/P_KF02_{pct}.png'
    tm = D.render(out)
    info['render'] = tm
    print('RENDER', tm)
    if pct == 100:
        K.views(out)
        K.log(f'{OUT}/timings.json', {'P_KF02': info})
        K.save_blend(f'{K.PROOF}/P_KF02.blend')
elif MODE == 'move':
    fr = [int(v) for v in sys.argv[4:6]] if len(sys.argv) > 5 else [1, NF]
    fdir = f'{K.PROOF}/frames/kf02'
    os.makedirs(fdir, exist_ok=True)
    times = {}
    for f in range(fr[0], fr[1] + 1):
        sc.frame_set(f)
        sc.render.filepath = f'{fdir}/f{f:03d}.png'
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        times[f] = round(time.time() - t0, 2)
        print('FRAME', f, times[f], flush=True)
        K.log(f'{fdir}/times.json', {str(f): times[f]})
    # each frame's text box and em (geometry) for the type check
    boxes = {}
    for f in range(1, NF + 1):
        c = CAMS[f - 1]
        dg2 = bpy.context.evaluated_depsgraph_get()
        me = tob.evaluated_get(dg2).to_mesh()
        P = np.array([tob.matrix_world @ v.co for v in me.vertices])
        tob.evaluated_get(dg2).to_mesh_clear()
        u, v, z = c.px(P)
        boxes[f] = dict(box=[int(u.min()), int(v.min()), int(u.max()) + 1, int(v.max()) + 1], em=round(float(D.em_px(c, txt_loc, em_m)), 1),
                        crossings=K.streams_crossings(c, paths_all, cut=(0.0, 0.9)))
    json.dump(boxes, open(f'{fdir}/text_geo.json', 'w'), indent=1)
elif MODE == 'typecrop':
    import ptype
    fr = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    ptype.run_crops('kf02', sc, CAMS, [tob], txt_loc, em_m, ptype.bbox_of, frames=fr)
