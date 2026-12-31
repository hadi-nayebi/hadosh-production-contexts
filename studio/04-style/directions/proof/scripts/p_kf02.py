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
# v2: the key moved 12 m closer to her block and 5 m up (40, 25, 36), aimed so the cloud's centre sits at (640, 330):
# her block's mansard then reads large enough to carry the line on its dark slate (G6; a search over 10 key positions,
# kf02 probe); the pull back slowed to 2.5 m/s (the em changes under 10 % a second)
KPOS = np.array([40.0, 25.0, 36.0])
_CL = np.array([K.CC[0], K.CC[1], 870.0]) - KPOS
KB = math.degrees(math.atan2(_CL[0], _CL[1])) % 360 + math.degrees(math.atan2(320, 1280))
KP = math.degrees(math.atan2(_CL[2], math.hypot(_CL[0], _CL[1]))) - math.degrees(math.atan2(210, 1280))
SPD = 2.5
TOWER_MOVE = {}
TILT = -8.0                 # the line follows the roof's slope on screen (still facing the camera: no foreshortening)


def cam_at(f):
    t = (f - F_KEY) / K.FPS
    c0 = D.Cam(KPOS, KB, KP, 24.0)
    fh = np.array([c0.fwd[0], c0.fwd[1], 0.0]); fh /= np.linalg.norm(fh)
    return D.Cam(KPOS - fh * SPD * t + np.array([0, 0, 0.6 * t]), KB - 2.0 * t, KP + 0.3 * t, 24.0)


cam = cam_at(F_KEY)
co = D.camera(cam, clip=(0.3, 3.0e4))
for f in range(1, NF + 1):
    c = cam_at(f)
    R, U, Fw, p = c.right, c.up, c.fwd, c.pos
    from mathutils import Matrix
    co.matrix_world = Matrix(((R[0], U[0], -Fw[0], p[0]), (R[1], U[1], -Fw[1], p[1]), (R[2], U[2], -Fw[2], p[2]), (0, 0, 0, 1)))
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
sc.frame_set(F_KEY)
# colour script act 1 (G7): the dusk a step bluer above the cloud, so the cloud separates and the frame leaves the
# all-lilac range; the afterglow stays at the horizon
A.PAL.update(zen='#2C3670', hi='#4F5F9C', mid='#8A8CB8', haze_cool='#8488B0')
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
    for (c, n, ww, wh, on, warm) in L.windows(b, faces=('wall_s', 'wall_e', 'wall_n'), lit=0.15 if dist < 1200 else 0.11):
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
_tw = [(i, [round(float(q)) for q in cam.px(np.array([x, y, h]))[:2]], [round(float(q)) for q in cam.px(np.array([x, y, 0.0]))[:2]]) for i, (x, y, h, hw) in enumerate(G.TOWERS)]
print('TOWERS_PX', _tw)
# v3 (review-proof-v2 KF02 fix 2): the slab tower (2) stood under the cloud's floor (a tangency pinning the cloud to it);
# re-sited on the ground where the frame's right side shows open sky over the flat city (screen x 1730 at its old
# base height), so the floor has more than 40 px of sky over every roof
_rr = cam.ray(1730.0, float(_tw[2][2][1]))
_tg = -cam.pos[2] / _rr[2]
TOWER_MOVE[2] = (float(cam.pos[0] + _rr[0] * _tg), float(cam.pos[1] + _rr[1] * _tg))
T.build(cam, A.mat_prelit('towers'), A.mat_prelit('twin', strength=2.2, haze_scale=1.6), moved=TOWER_MOVE)

# ---------------------------------------------------------------- her block and the quay neighbours (baked skin)
# v4 (review-proof-v3 KF02 fix 3: "a photo-textured building in a cartoon"): the near block's paint maps mixed 40 % toward
# a 9-texel blur of themselves in this shot (brick, joints and small window detail lose 40 % of their contrast; the large
# value shapes stay), so the block sits in the towers' toy-painterly language
# v4 (12-31): the softening alone did not move the brick's 1.5-6 px texture (0.40: 0-11 %; 0.75: none, and it ghosted
# the window recesses): the speckle is the render-time skin's mid dabs (10/m, faded only past 170 m: 1-2 px at this
# block's 60-120 m). Here the dabs fade out by 60 m (K2SKF) and the paint maps go 0.55 toward their blur
_K2SKF = tuple(float(v) for v in os.environ.get('K2SKF', '30,60').split(','))
F.load_baked(K.BAKE + '/blocks_baked.blend', tint={'quay': 0.42}, soften={'blk_core': 0.55, 'blk_rest': 0.55}, skin=dict(mid_fade=_K2SKF))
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
# v4 (review-proof-v3 KF02 fix 4: "rocks on the quay"): every street tree is a dark trunk and a crown of three clustered
# soft lobes (one high, two lower and to the sides, set by the tree's hash), its crown a dusky green (not blue-grey),
# lit from above by the sky and warm on the side toward the afterglow; three crown shapes kept (lime, poplar, plane)
TRV, TRF, TRC = [], [], []
for ti_, (x, y, z, r) in enumerate(TS):
    typ = int(L.h(x, y, 7.0) * 2.999)
    sxy, sz_ = ((1.0, 0.85), (0.72, 1.30), (1.18, 0.68))[typ]
    ks = 0.85 + 0.30 * L.h(x, y, 4.0)
    if ti_ % 2 == 0:                                      # the trunk (one per tree: TS holds two crowns per tree)
        zb, zt_ = 3.0, z - r * ks * sz_ * 0.55
        o = len(TRV)
        for zz_ in (zb, zt_):
            for q in range(6):
                a_ = 2 * math.pi * q / 6
                rr_ = 0.26 if zz_ == zb else 0.18
                TRV.append((x + rr_ * math.cos(a_), y + rr_ * math.sin(a_), zz_)); TRC.append(D.lin3('#2E2630') * (1.0 if zz_ == zb else 1.25))
        for q in range(6):
            TRF.append([o + q, o + (q + 1) % 6, o + 6 + (q + 1) % 6, o + 6 + q])
    ang0 = L.h(x, y, 3.0) * 2 * math.pi
    lobes = [(0.0, 0.0, 0.28, 0.78)] + [(0.46 * math.cos(ang0 + k * 2.4), 0.46 * math.sin(ang0 + k * 2.4), -0.10, 0.66) for k in range(2)]
    for (lx, ly, lz, lr) in lobes:
        cx_, cy_, cz_ = x + lx * r * sxy, y + ly * r * sxy, z + lz * r * sz_
        o = len(tv)
        for (th, ph) in uvs:
            n = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
            rr = r * ks * lr * (1.0 + 0.10 * math.sin(3 * ph + L.h(x, y, lx) * 6) * math.sin(th))
            tv.append((cx_ + rr * sxy * n[0], cy_ + rr * sxy * n[1], cz_ + rr * sz_ * n[2]))
            lt = max(0.0, float(n @ S)) ** 1.1
            c_ = D.lin3('#3E4A46') * (0.80 + 0.30 * n[2]) + (D.lin3('#7C8A84') - D.lin3('#3E4A46')) * max(0.0, n[2]) ** 2 * 0.55
            tc.append(c_ * (1 - lt) + D.lin3('#E8A47E') * lt)
        for i in range(6):
            for j in range(10):
                a = o + i * 10 + j; b_ = o + i * 10 + (j + 1) % 10
                tf.append([a, a + 10, b_ + 10, b_])
D.mesh('trees', np.array(tv), tf, mat=A.mat_prelit('trees'), pattrs={'col': np.array(tc)}, smooth=True)
D.mesh('trunks', np.array(TRV), TRF, mat=A.mat_prelit('trunks'), pattrs={'col': np.array(TRC, np.float32)})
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

# ---------------------------------------------------------------- the one cloud (v3, G1)
import pcloud as PC
# v4.1 (review-proof-v4 item 2): every lobe's edge soft in the surface (a 20 px band from each lobe's own screen radius,
# no compositor feather), backlit by the low sun behind the city (warm lower rim, cool top, floor lifted)
CL_BAND = float(os.environ.get('K2BAND', '20'))
cl, H, CAO, CL41 = PC.cloud41('cloud', cam.pos, cam.fpx, CL_BAND, cam=cam)

# ---------------------------------------------------------------- her line on the dark mansard (G6), her tokens, the flow (G5)
# The line faces the camera (the type rule), so its plane runs obliquely to her facade: it stands in the air in front
# of her block, its right end just in front of the facade, and is placed so that on every frame of the move its glyph
# box sits on the mansard's dark slate (front slope and flat top) at least 24 px inside the slate's outline (away from
# the pale cornice, the far city and the sky) -- a search over key-frame screen positions, measured on all 60 cameras.
win = np.array([0.0, y0 - 0.25, (G.HER_SILL + G.HER_HEAD) / 2 + 0.2])
mat_cream = D.mat_emit('cream', A.PAL['cream'], 1.0)
_r0 = cam.ray(960.0, 780.0)
loc0 = cam.pos + _r0 * ((30.0 - cam.pos[1]) / _r0[1])
tob, em_m0 = B.text_aligned('line', 'hamburger near me?', cam, loc0, 74.0, mat_cream, tilt=TILT)
_dg = bpy.context.evaluated_depsgraph_get(); _me = tob.evaluated_get(_dg).to_mesh()
GLY = np.array([tob.matrix_world @ v.co for v in _me.vertices]) - loc0          # glyph offsets at em_m0
tob.evaluated_get(_dg).to_mesh_clear()
z0_ = float(cam.cam(loc0)[2])
X0b, X1b, Y0b, YBb = F.X0, F.X1, F.Y0, F.YB
ROOF = np.array([(X0b, Y0b + 0.3, 24.45), (X1b, Y0b + 0.3, 24.45), (X1b - 1.3, YBb, 27.6), (X0b, YBb, 27.6)])


def poly_margin(pts, poly, need=(18.0, 18.0, 0.0, 18.0)):
    """smallest signed distance (px) of points to a convex polygon's edges, positive inside, less each edge's need:
    18 px clear of the eave (the pale cornice) and of the roof's ends; the far edge only has to be inside (beyond it
    the far city's dark roofs; its lit windows are caught by the 16 px measure on the render)"""
    c = poly.mean(0)
    m = np.inf
    for i in range(len(poly)):
        a, b_ = poly[i], poly[(i + 1) % len(poly)]
        e = b_ - a; nrm = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        if (c - a) @ nrm < 0:
            nrm = -nrm
        m = min(m, float(((pts - a) @ nrm).min()) - need[i])
    return m


def line_at(u, v):
    """the anchor on the ray through (u, v) whose glyph box's deepest point stands 0.8 m in front of the facade"""
    r = cam.ray(u, v)
    t = (40.0 - cam.pos[1]) / r[1]
    for _ in range(6):
        loc = cam.pos + r * t
        k = float(cam.cam(loc)[2]) / z0_
        ymax = float((loc + GLY * k)[:, 1].max())
        t += (Y0b - 0.8 - ymax) / r[1]
    loc = cam.pos + r * t
    return loc, float(cam.cam(loc)[2]) / z0_


best = None
for vv_ in np.arange(820.0, 1000.0, 4.0):
    for uu_ in np.arange(1200.0, 1640.0, 5.0):
        loc, k = line_at(uu_, vv_)
        Pg = loc + GLY * k
        mm = np.inf
        for c in CAMS:
            u, v, z = c.px(Pg)
            ru, rv, _ = c.px(ROOF)
            mm = min(mm, poly_margin(np.stack([u, v], 1), np.stack([ru, rv], 1)), 1824 - u.max(), u.min() - 96, 1026 - v.max())
        if best is None or mm > best[0]:
            best = (mm, uu_, vv_, loc, k)
txt_margin, txt_u, txt_v, txt_loc, kk = best
bpy.data.objects.remove(tob)
tob, em_m = B.text_aligned('line', 'hamburger near me?', cam, txt_loc, 74.0, mat_cream, tilt=TILT)
gbox = B.text_bbox(cam, tob)
print('TEXT', dict(margin_px=round(txt_margin, 1), at=(txt_u, txt_v), box=gbox, loc=[round(float(x), 2) for x in txt_loc]))

# her tokens: they leave the line's left end (64 px clear of the "h", at the x-height's middle) and rise up and left
# into the cloud's base as the right-most stream of the flow, in the flow's own gold-token look (no tube, no hook)
gap_m = 64.0 * float(cam.cam(txt_loc)[2]) / cam.fpx      # v2: 64 px (a token's 36 px tail stays 28 px clear of the h)
W_m = (gbox[2] - gbox[0]) * float(cam.cam(txt_loc)[2]) / cam.fpx
_ta = math.radians(TILT)
U_T = cam.right * math.cos(_ta) + cam.up * math.sin(_ta); V_T = -cam.right * math.sin(_ta) + cam.up * math.cos(_ta)
_dg2 = bpy.context.evaluated_depsgraph_get(); _me2 = tob.evaluated_get(_dg2).to_mesh()
_GP = np.array([tob.matrix_world @ v.co for v in _me2.vertices]); tob.evaluated_get(_dg2).to_mesh_clear()
_left = float(((_GP - txt_loc) @ U_T).min())          # the "h"'s left edge along the line
her_s = txt_loc + U_T * (_left - gap_m) + V_T * em_m * 0.12
CCx, CCy = K.CC
_fh = np.array([cam.fwd[0], cam.fwd[1], 0.0]); _fh /= np.linalg.norm(_fh)
DC = np.array([CCx, CCy, K.CBASE - 165.0]) - _fh * 380.0
RT = np.array([cam.right[0], cam.right[1], 0.0])


def arc(s_, d, n=64):
    rise = d[2] - s_[2]
    return K.bezier_pts(s_, s_ + (d - s_) * 0.30 + np.array([0, 0, rise * 0.16]), s_ + (d - s_) * 0.70 + np.array([0, 0, rise * 0.05]), d, n)


d_her = DC + RT * 230.0         # its end left of the deco tower (it never passes behind it)
P_her = arc(her_s, d_her, 96)
hu_, hv_, _ = cam.px(P_her)
print('HERPATH', [(int(hu_[i]), int(hv_[i]), int(P_her[i, 2])) for i in (0, 5, 10, 20, 40, 60, 80, 95)])

# the flow's sources: lit windows the camera sees on every frame of the move, anywhere in the visible city left of
# her stream (sources to its right would cross it), never on her block; the nearest lit window in each 22 px column
dg = bpy.context.evaluated_depsgraph_get()
qlit = []
for b_ in quay:
    faces = ('wall_s', 'wall_e') if b_['side'] > 0 else ('wall_n', 'wall_e')
    for (c, n, ww, wh, on, warm) in L.windows(b_, faces=faces, lit=0.12):
        if on:
            qlit.append((np.array(c) + np.array(n) * 0.02, np.array(n, float), 0.0, b_))


def her_x_at(v):
    """her stream's screen x at screen height v (the flow stays left of it, 40 px clear)"""
    o = np.argsort(hv_)
    return float(np.interp(v, hv_[o], hu_[o]))


cand = []
_cnt = [0, 0, 0, 0]
_HIT = {}
_HD = []
for (c, n, dist, b_) in lit_fac + qlit:
    p = c + n * 0.6
    _cnt[0] += 1
    if X0b - 2 < p[0] < X1b + 2 and Y0b - 2 < p[1] < YBb + 2:
        continue
    u_, v_, z_ = cam.px(p)
    if not (40 < u_ < 1500 and 560 < v_ < 1010):
        continue
    _cnt[1] += 1
    if abs(u_ - her_x_at(v_)) < 40 or (u_ > 1000 and v_ > gbox[1] - 60) or z_ < 300.0:
        continue                                        # (near windows swing huge arcs that cross the fan: 300 m+)
    _cnt[2] += 1
    vis = True
    for cc in (cam, CAMS[-1]):
        dv = p - cc.pos
        ln = float(np.linalg.norm(dv))
        hit = sc.ray_cast(dg, tuple(cc.pos), tuple(dv / ln), distance=ln - 1.0)
        if hit[0]:
            vis = False
            _HIT[hit[4].name] = _HIT.get(hit[4].name, 0) + 1
            _HD.append(ln - float(np.linalg.norm(np.array(hit[1]) - cc.pos)))
            break
    if vis:
        cand.append((p, u_, z_))
print('HITS', _HIT, np.percentile(_HD, [10, 50, 90]) if _HD else 0)
print('CAND', _cnt, len(cand), 'herx', [round(her_x_at(v)) for v in (560, 650, 750, 850, 950)])
src = []
for u0 in np.arange(40, 1820, 14.0):
    sub = sorted([c for c in cand if u0 <= c[1] < u0 + 14], key=lambda c: c[2])
    picked = []
    for c in sub:                                       # the nearest lit window in each 14 px column, then up to two
        if not picked or c[2] > picked[-1][2] * 1.25:   # more behind it, each at least 1.25x as far
            picked.append(c)
        if len(picked) == 3:
            break
    src += picked
# v3 (review-proof-v2 KF02 fix 3): the mid-ground sources (300-800 m out, below the horizon band, at least 70 px apart
# on screen, up to 12) are the heroes: listed first, their windows glow and pulse as each token leaves, and their
# streams rise steeply first (a 110 m lift: 45 deg or steeper on screen) before they turn to the base
heroes_c = []
for c in sorted([c for c in src if 300.0 <= c[2] <= 800.0 and 600 < cam.px(c[0])[1] < 1000], key=lambda c: c[2]):
    if all(abs(c[1] - h[1]) >= 70.0 for h in heroes_c):
        heroes_c.append(c)
heroes_c = heroes_c[:12]
_hid = set(id(c) for c in heroes_c)
src = heroes_c + [c for c in src if id(c) not in _hid]
n_hero = len(heroes_c)
print('HEROSRC', n_hero, [(int(c[1]), int(cam.px(c[0])[1]), int(c[2])) for c in heroes_c])
src_z = np.array([c[2] for c in src])
src = np.array([c[0] for c in src])
# destinations by angle (non-crossing by construction): seen from a focal point above the cloud's base, the sources
# (hers included) are ordered by angle and given places along the base's front in that order; each path is straight
# in the world after a 45 m lift, so on screen it rises and then converges on the base; any pair still crossing on any of
# the move's frames (checked every 6th frame) loses its weaker stream (never hers)
CV_ = np.array([v.co for v in cl.data.vertices])
_bu, _bv, _ = cam.px(CV_[CV_[:, 2] < K.CBASE + 40])
base_u0, base_u1, base_v = float(np.percentile(_bu, 8)), float(np.percentile(_bu, 92)), float(np.percentile(_bv, 50))
Fu, Fv = (base_u0 + base_u1) / 2, base_v - 520.0
hs_u, hs_v, _ = cam.px(her_s)
SU = np.concatenate([cam.px(src)[0], [hs_u]]); SV = np.concatenate([cam.px(src)[1], [hs_v]])
ang = np.arctan2(SU - Fu, SV - Fv)
order_all = np.argsort(ang)                           # left to right on screen
n_s = len(src)
du_ = np.linspace(base_u0, base_u1, n_s + 1)
_fwd_h = cam.fwd
_zd = float(cam.cam(DC)[2])


def dest_world(u):
    r = cam.ray(u, base_v + 30.0)
    return cam.pos + r * (_zd / float(r @ cam.fwd))


def straight(a, b_, n=64, lift_m=45.0):
    """a source's path: it lifts 45 m clear of the roofs first (a straight path from a low window skims the rooftops
    and hides behind them), then runs on toward its place under the base"""
    lift = a + np.array([0.0, 0.0, lift_m])
    return K.bezier_pts(a, lift, lift + (b_ - lift) * 0.5, b_, n)


ALLP = [None] * (n_s + 1)
for rank, idx in enumerate(order_all):
    s_ = her_s if idx == n_s else src[idx]
    if idx == n_s:      # hers starts 25 m from the camera, above her roof: no lift (it would leave the frame's top)
        d_ = dest_world(du_[rank])
        ALLP[idx] = K.bezier_pts(s_, s_ + (d_ - s_) * 0.02 + np.array([0, 0, 2.0]), s_ + (d_ - s_) * 0.5, d_, 160)
    elif idx < n_hero:  # v3: a mid-ground source rises steeply first (a 110 m lift), then runs on to the base
        ALLP[idx] = straight(s_, dest_world(du_[rank]), 72, lift_m=110.0)
    else:
        ALLP[idx] = straight(s_, dest_world(du_[rank]), 64)
alive = list(range(n_s))
print('XKEY', len(K.streams_crossings(cam, ALLP, cut=(0.0, 0.9))), 'XF1', len(K.streams_crossings(CAMS[0], ALLP, cut=(0.0, 0.9))), 'XF60', len(K.streams_crossings(CAMS[-1], ALLP, cut=(0.0, 0.9))), 'base', round(base_u0), round(base_u1), round(base_v), 'n', n_s)
print('SRCPX', [(int(SU[k]), int(SV[k])) for k in order_all[:60:4]])
for _ in range(200):
    cnt = {}
    for cc in CAMS[::6] + [CAMS[-1], cam]:
        for (i, j) in K.streams_crossings(cc, [ALLP[k] for k in alive] + [ALLP[n_s]], cut=(0.0, 0.9)):
            for q in (i, j):
                if q < len(alive):
                    cnt[alive[q]] = cnt.get(alive[q], 0) + 1
    if not cnt:
        break
    worst = max(cnt, key=lambda k: (cnt[k] + (0 if k < n_hero else 1), -src_z[k]))      # v3: on a tie a far stream goes before a mid-ground hero
    alive.remove(worst)
# v4.1 (review-proof-v4 KF02 fix 3, carried from v3: "a firework spray"; "rain" under the base): streams thinned so each
# one reads as its own path: a stream is kept only if, on the key frame, its screen path (to 90 % of its length, where
# its tokens fade) stays at least FAN_GAP px from every stream already kept (heroes first, then by distance), and if it
# does not run within FAN_VERT deg of vertical over its last third (the straight dashes under the base)
FAN_GAP = float(os.environ.get('K2FANGAP', '12'))
FAN_VERT = float(os.environ.get('K2FANVERT', '14'))
FAN_A, FAN_B = (float(q) for q in os.environ.get('K2FANAB', '0.10,0.80').split(','))
N_FAN_V4 = len(alive)


def _scr(P, a=0.0, b=0.9):
    q = P[int(len(P) * a): int(len(P) * b)]
    u_, v_, _ = cam.px(q)
    return np.stack([u_, v_], 1)


_kept = []
for k in sorted(alive, key=lambda k: (0 if k < n_hero else 1, src_z[k])):
    S_ = _scr(ALLP[k])
    dv_ = S_[-1] - S_[0]
    tail = S_[int(len(S_) * 0.67):]; dt_ = tail[-1] - tail[0]
    if min(abs(math.degrees(math.atan2(dv_[0], -dv_[1]))), abs(math.degrees(math.atan2(dt_[0], -dt_[1])))) < FAN_VERT:
        continue
    # the gap is measured along the stream's open run (10-80 % of its length): at its window two sources may sit close,
    # and at the base every stream converges by design
    Sm = _scr(ALLP[k], FAN_A, FAN_B)
    if all(np.sqrt(((Sm[:, None, :] - _scr(ALLP[j], FAN_A, FAN_B)[None, :, :]) ** 2).sum(-1)).min() >= FAN_GAP for j in _kept + [n_s]):
        _kept.append(k)
alive = sorted(_kept)
print('FAN', N_FAN_V4, '->', len(alive))
if os.environ.get('K2DRY'):
    sys.exit(0)
paths = [ALLP[k] for k in alive]
P_her = ALLP[n_s]
src_z = src_z[alive]
n_s = len(alive)
order = np.arange(n_s)
paths_all = paths + [P_her]
cross = K.streams_crossings(cam, paths_all, cut=(0.0, 0.9))
# the mid-ground sources are the heroes (brighter, wider, even phases so their windows pulse with each token); the
# rest carry the volume. v3: her words ride their own system in the crowd's streak shape, 1.4x brighter
hero = set(r for r, k in enumerate(alive) if k < n_hero)
per = [24 if r in hero else 20 for r in range(n_s)]   # v4.1: fewer streams (fan rule), a few more tokens on each
warp = [1.5 if r in hero else 1.3 for r in range(n_s)]
spd = [0.050] * n_s
spx = [2.5 if r in hero else 1.8 for r in range(n_s)]
lpx = [34.0 if r in hero else 26.0 for r in range(n_s)]
br = [1.0 if r in hero else 0.72 for r in range(n_s)]
even = [r in hero for r in range(n_s)]
ZF = (K.CBASE - 360.0, K.CBASE - 182.0)         # every token is gone 170 m under the base (a gap of sky under the cloud)
T0 = KEY_T - F_KEY / K.FPS
tok, po = K.token_system('tokens', paths, per, co, cam.fpx, K.mat_token('tokm', A.PAL['honey_hi'], strength=5.0, haze_scale=5.0),
                         spx=spx, lpx=lpx, spd=spd, br=br, fade=(0.97, 0.99), t0=T0, zfade=ZF, warp=warp, even=even)
tokh, poh = K.token_system('her_tokens', [P_her], [60], co, cam.fpx, K.mat_token('tokh', A.PAL['honey_hi'], strength=7.0, haze_scale=5.0),
                           spx=[2.5], lpx=[34.0], spd=[0.030], br=[1.0], fade=(0.97, 0.99), t0=T0, zfade=ZF, warp=[3.0], seed=9.0)
# the hero windows: a warm glow on each (a few px, under the bloom) whose strength jumps each time a token leaves it
# (even phases: a departure every 1 / (n spd) s) and decays over a fifth of that; keyed per frame
HERO_P = [paths[r][0] for r in sorted(hero)]
for j, r in enumerate(sorted(hero)):
    p0 = paths[r][0]
    dz = float(cam.cam(p0)[2])
    gm_ = A.mat_glow(f'srcglow{j}', '#FFD49A', strength=2.0, haze_scale=1.6)
    D.points(f'srcglow{j}', p0[None], np.array([dz * 4.5 / cam.fpx]), gm_)
    em_n = [n_ for n_ in gm_.node_tree.nodes if n_.type == 'EMISSION'][0]
    for f in range(1, NF + 1):
        tt_ = T0 + f / K.FPS
        ph_ = (tt_ * spd[r] * per[r]) % 1.0
        em_n.inputs['Strength'].default_value = 1.6 + 4.5 * math.exp(-ph_ / 0.18)
        em_n.inputs['Strength'].keyframe_insert('default_value', frame=f)
th_ob = None

D.bloom(threshold=0.9, size=7, glare='BLOOM', strength=0.55)
pass  # v4.1: no compositor feather (was K.feather_cloud([cl], 15.0))             # v4 (item 5): sigma 8 measured a 5-7 px 10-90 % edge (pedge.py); 15 for the 10-20 px asked
t_build = time.time() - t_build
# v3: the sky between the cloud's floor and any roof under it, per 8 px column of the cloud's width (geometry)
_CV = np.array([cl.matrix_world @ v.co for v in cl.data.vertices])
_cu, _cv, _ = cam.px(_CV)
_R = []
for b_ in blds:
    for (xx_, yy_) in ((b_['x0'], b_['y0']), (b_['x1'], b_['y0']), (b_['x0'], b_['y1']), (b_['x1'], b_['y1'])):
        _R.append((xx_, yy_, b_['h']))
for i_, (x_, y_, h_, hw_) in enumerate(G.TOWERS):
    if i_ in TOWER_MOVE:
        x_, y_ = TOWER_MOVE[i_]
    _R.append((x_, y_, h_ * 1.10))
_R = np.array(_R, float)
_ru, _rv, _rz = cam.px(_R)
gaps = []
for u_ in np.arange(_cu.min(), _cu.max(), 8.0):
    m_ = (_cu >= u_) & (_cu < u_ + 8)
    r_ = (_ru >= u_) & (_ru < u_ + 8) & (_rz > 0)
    if m_.any() and r_.any():
        gaps.append(float(_rv[r_].min() - _cv[m_].max()))
CLOUD_ROOF_GAP = round(min(gaps), 1) if gaps else None
info = dict(cloud41=CL41, fan_streams=[N_FAN_V4, len(alive)], cloud_roof_gap_px=CLOUD_ROOF_GAP, build_s=round(t_build, 1), spp=spp, n_buildings=len(blds), n_quay=len(quay), n_sources=n_s, n_streams=n_s + 1, crossings=cross, text_margin_px=round(txt_margin, 1),
            text_em_px=round(float(D.em_px(cam, txt_loc, em_m)), 1), text_box=gbox)
print('INFO', info)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    TEST = os.environ.get('PTEST')                      # v3: test renders go to /tmp/pf, never over the deliverable
    out = f'{OUT}/P_KF02.png' if (pct == 100 and not TEST) else f'/tmp/pf/P_KF02_{pct}{TEST or ""}.png'
    tm = D.render(out)
    info['render'] = tm
    print('RENDER', tm)
    if pct == 100 and not TEST:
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
    ptype.run_crops('kf02', sc, CAMS, [tob], txt_loc, em_m, ptype.bbox_of, frames=fr, tilt_deg=TILT)
