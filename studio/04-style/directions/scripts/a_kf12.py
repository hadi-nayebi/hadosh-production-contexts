"""Direction A, KF12 (0:46.0, line 15 "A voice becomes text;").
Next door to her: the neighbour stands in her own French window at the rail, in profile, phone at her ear; the room's
lamp behind her makes her a clean silhouette with a warm rim; her voice leaves as one thread of light that rises
out of the opening and becomes the words "Running late." over the shaded wall. Her own window, cooler and dimmer,
holds the right edge (the rhyme with KF11).
usage: python3.13 a_kf12.py [pct] [samples]"""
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
G = L.G

pct = int(sys.argv[1]) if len(sys.argv) > 1 else 100
spp = int(sys.argv[2]) if len(sys.argv) > 2 else 24
t0 = time.time()
sc = D.scene('A_KF12', samples=spp, diffuse=0, glossy=1, transparent=8)
sc.render.resolution_percentage = pct
FY = G.HER_FACE_Y            # 55.0
FL = G.HER_FLOOR             # 19.75
NX = -4.5                    # the neighbour's window centre (room R2)
aim = np.array([-3.0, FY + 1.0, FL + 1.78])
off = math.radians(21.0)
cpos = np.array([aim[0] + 13.2 * math.sin(off), FY - 13.2 * math.cos(off), FL + 1.95])
d = aim - cpos
cam = D.Cam(cpos, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 76.0)
D.camera(cam, clip=(0.1, 5000))
A.sky()


def grid(x0, x1, z0, z1, y, nx, nz, flip=False):
    xs = np.linspace(x0, x1, nx); zs = np.linspace(z0, z1, nz)
    V = np.array([(x, y, z) for z in zs for x in xs])
    F = []
    for j in range(nz - 1):
        for i in range(nx - 1):
            a = j * nx + i
            f = [a, a + 1, a + nx + 1, a + nx]
            F.append(f[::-1] if flip else f)
    return V, F


def plane(name, V, F, col_fn, mat):
    C = np.array([col_fn(v) for v in V], np.float32)
    return D.mesh(name, V, F, mat=mat, pattrs={'col': C})


def lamp_light(p, n, lp, lc, k, amb, fall=2.2):
    """pre-lit point light: lambert with inverse-square-ish falloff (k = intensity), plus an ambient colour"""
    v = lp - p
    dd = np.linalg.norm(v)
    lam = max(0.0, float(np.dot(n, v / dd))) if n is not None else 1.0
    return amb + lc * k * lam / (1.0 + (dd / fall) ** 2)


M = A.mat_prelit('pre', haze_scale=20.0)
wall_sh = D.lin3('#3A3452')
wall_hi = D.lin3('#4A4262')
LAMP_N = np.array([NX - 0.55, FY + 2.5, FL + 1.62])      # the neighbour's lamp: behind her, to the room's east
LAMP_C = D.lin3('#FFC27A')
LAMP_H = np.array([0.4, FY + 1.6, FL + 0.95])          # her laptop (cool, low)
HER_C = D.lin3('#9FB8E0')

# ---------------------------------------------------------------- the facade (shaded, with light only where it lands)
# wall split around the two openings; vertical value: a little lighter up high (sky), warm spill near each opening
opN = (NX - 0.8, NX + 0.8, FL + 0.0, FL + 2.6)            # French window
opH = (-0.75, 0.75, G.HER_SILL, G.HER_HEAD)               # her window


def wall_col(v):
    x, y, z = v
    c = wall_sh * (0.9 + 0.2 * np.clip((z - FL) / 5.0, 0, 1))
    # spill from the neighbour's opening onto the wall around it (the room light leaks over the reveal edges)
    for (o, lc, k) in ((opN, LAMP_C, 0.20), (opH, HER_C, 0.07)):
        dx = max(o[0] - x, 0, x - o[1]); dz = max(o[2] - z, 0, z - o[3])
        dd = math.hypot(dx, dz)
        c = c + lc * k * math.exp(-dd / 0.6)
    return c


WV, WF = [], []
for (x0, x1, z0, z1) in ((-9.0, opN[0], 17.0, 26.5), (opN[1], opH[0], 17.0, 26.5), (opH[1], 6.0, 17.0, 26.5),
                         (opN[0], opN[1], opN[3], 26.5), (opH[0], opH[1], opH[3], 26.5), (opH[0], opH[1], 17.0, opH[2]),
                         (opN[0], opN[1], 17.0, opN[2] - 0.25)):
    V, F = grid(x0, x1, z0, z1, FY, max(2, int((x1 - x0) / 0.25) + 1), max(2, int((z1 - z0) / 0.25) + 1), flip=False)
    o = len(WV); WV += list(V); WF += [[i + o for i in f] for f in F]
plane('wall', np.array(WV), WF, wall_col, M)
# string course under the floor (a band that catches the sky on its top), and the window reveals
SV, SF, SC = [], [], []


def quad(p, c):
    o = len(SV); SV.extend(p); SF.append([o, o + 1, o + 2, o + 3]); SC.extend(c)


for zb in (FL - 0.35,):
    quad([(-9, FY - 0.16, zb + 0.22), (6, FY - 0.16, zb + 0.22), (6, FY, zb + 0.22), (-9, FY, zb + 0.22)], [D.lin3('#6E6690')] * 4)
    quad([(-9, FY - 0.16, zb), (6, FY - 0.16, zb), (6, FY - 0.16, zb + 0.22), (-9, FY - 0.16, zb + 0.22)], [D.lin3('#433C5C')] * 4)
DEP = 0.38
for (o, lc, k, lp) in ((opN, LAMP_C, 1.0, LAMP_N), (opH, HER_C, 0.5, LAMP_H)):
    x0, x1, z0, z1 = o
    # side reveals: lit by the room (warm on the jamb facing the lamp)
    for (xx, nrm) in ((x0, np.array([1.0, 0, 0])), (x1, np.array([-1.0, 0, 0]))):
        P = [(xx, FY, z0), (xx, FY + DEP, z0), (xx, FY + DEP, z1), (xx, FY, z1)]
        quad(P, [lamp_light(np.array(p), nrm, lp, lc, 1.6 * k, wall_sh * 0.8) for p in P])
    P = [(x0, FY, z1), (x1, FY, z1), (x1, FY + DEP, z1), (x0, FY + DEP, z1)]
    quad(P, [lamp_light(np.array(p), np.array([0, 0, -1.0]), lp, lc, 1.2 * k, wall_sh * 0.7) for p in P])
    # sill: catches room light and the sky
    P = [(x0 - 0.12, FY - 0.12, z0), (x1 + 0.12, FY - 0.12, z0), (x1 + 0.12, FY + DEP, z0), (x0 - 0.12, FY + DEP, z0)]
    quad(P, [lamp_light(np.array(p), np.array([0, 0, 1.0]), lp, lc, 1.0 * k, D.lin3('#5A5278')) for p in P])
D.mesh('trim', np.array(SV), SF, mat=M, pattrs={'col': np.array(SC)})

# a downpipe between the two windows (a thin vertical with a rim of sky light) and a window box on her sill
pipe_x = -2.05
B.lathe('pipe', [(0.055, 0), (0.055, 9.0)], pipe_x, FY - 0.09, seg=10, mat=A.mat_prelit('pipe', const='#2E2942', haze_scale=20), z0=16.0)
for zz in (FL - 0.6, FL + 1.9):
    B.box('clip', (pipe_x, FY - 0.05, zz), (0.16, 0.08, 0.05), mat=A.mat_prelit('clip', const='#26223A', haze_scale=20))
B.box('wbox', (0.0, FY - 0.2, G.HER_SILL + 0.1), (1.35, 0.22, 0.2), mat=A.mat_prelit('wbox', const='#2A2438', haze_scale=20))

# ---------------------------------------------------------------- the neighbour's room (warm) and hers (cool)
RV, RF, RC = [], [], []


def room_box(x0, x1, z0, z1, depth, lp, lc, k, amb):
    o = len(RV)
    faces = [  # back wall, floor, ceiling, west wall, east wall
        (np.array([0, -1.0, 0]), [(x0 - 1.2, FY + depth, z0), (x1 + 1.2, FY + depth, z0), (x1 + 1.2, FY + depth, z1 + 0.6), (x0 - 1.2, FY + depth, z1 + 0.6)]),
        (np.array([0, 0, 1.0]), [(x0 - 1.2, FY + DEP, z0), (x1 + 1.2, FY + DEP, z0), (x1 + 1.2, FY + depth, z0), (x0 - 1.2, FY + depth, z0)]),
        (np.array([0, 0, -1.0]), [(x0 - 1.2, FY + depth, z1 + 0.6), (x1 + 1.2, FY + depth, z1 + 0.6), (x1 + 1.2, FY + DEP, z1 + 0.6), (x0 - 1.2, FY + DEP, z1 + 0.6)]),
        (np.array([1.0, 0, 0]), [(x0 - 1.2, FY + DEP, z0), (x0 - 1.2, FY + depth, z0), (x0 - 1.2, FY + depth, z1 + 0.6), (x0 - 1.2, FY + DEP, z1 + 0.6)]),
        (np.array([-1.0, 0, 0]), [(x1 + 1.2, FY + depth, z0), (x1 + 1.2, FY + DEP, z0), (x1 + 1.2, FY + DEP, z1 + 0.6), (x1 + 1.2, FY + depth, z1 + 0.6)]),
    ]
    for (n, P) in faces:
        P = np.array(P, float)
        # subdivide each face 12x12 so the lamp's falloff draws a gradient
        a, b, c4 = P[0], P[1], P[3]
        base = len(RV)
        for j in range(13):
            for i in range(13):
                p = a + (b - a) * i / 12 + (c4 - a) * j / 12
                RV.append(p); RC.append(lamp_light(p, n, lp, lc, k, amb))
        for j in range(12):
            for i in range(12):
                q = base + j * 13 + i
                RF.append([q, q + 1, q + 14, q + 13])


room_box(opN[0], opN[1], FL, FL + 2.9, 4.2, LAMP_N, LAMP_C, 2.8, D.lin3('#5A3A36'))
room_box(opH[0], opH[1], FL, FL + 2.9, 4.2, LAMP_H + np.array([0, 0.2, 0.4]), HER_C, 1.0, D.lin3('#2E2B44'))
D.mesh('rooms', np.array(RV), RF, mat=M, pattrs={'col': np.array(RC)})
# the lamp itself: a shade glowing (a standard lamp in the room's east corner, behind her)
B.lathe('lampshade', [(0.24, 0), (0.15, 0.30)], LAMP_N[0], LAMP_N[1], seg=20, mat=A.mat_glow('shade', '#FFD9A0', strength=2.6, haze=False), z0=LAMP_N[2] - 0.15)
B.box('lampstem', (LAMP_N[0], LAMP_N[1], FL + 0.92), (0.03, 0.03, 1.84), mat=A.mat_prelit('stem', const='#2A2032', haze_scale=20))
# room props in silhouette against the back wall: a tall cupboard, a shelf with plant, a picture
pm = A.mat_prelit('props', const='#4A2E2E', haze_scale=20)
B.box('cupboard', (NX - 2.3, FY + 3.85, FL + 1.0), (0.9, 0.6, 2.0), mat=pm)
B.box('shelf', (NX + 0.9, FY + 4.05, FL + 1.55), (1.3, 0.25, 0.04), mat=pm)
D.sdf_union('plant', np.array([[NX + 0.0 + 0.12 * math.cos(a), FY + 4.0, FL + 1.75 + 0.1 * math.sin(a) + 0.05, 0.09] for a in np.linspace(0, math.pi, 6)]) + np.array([0.6, 0, 0, 0]), 0.01, mat=pm)
B.box('pot', (NX + 0.6, FY + 4.0, FL + 1.64), (0.14, 0.14, 0.14), mat=pm)
B.box('picture', (NX + 0.75, FY + 4.17, FL + 2.05), (0.5, 0.03, 0.38), mat=A.mat_prelit('pic', const='#7A4A3C', haze_scale=20))

# ---------------------------------------------------------------- the French window: open leaves, the balcony rail
fm = A.mat_prelit('frame', const='#2A2438', haze_scale=20)
glass = A.mat_prelit('glass', const='#4A4466', haze_scale=20)
x0, x1, z0, z1 = opN
for (hx, sgn) in ((x1, -1),):
    # each leaf open inward 70 deg: a frame and its glass seen at an angle (reflecting the sky)
    a = math.radians(84)
    w = 0.78
    ex = hx + sgn * w * math.cos(a); ey = FY + DEP + w * math.sin(a)
    D.mesh('leafg', np.array([[hx, FY + DEP, z0 + 0.05], [ex, ey, z0 + 0.05], [ex, ey, z1 - 0.05], [hx, FY + DEP, z1 - 0.05]]), [[0, 1, 2, 3]], mat=glass)
    for (p, q) in (((hx, FY + DEP), (ex, ey)),):
        for zz in (z0 + 0.05, z1 - 0.1, z0 + 1.1):
            B.box('lf', ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, zz), (abs(q[0] - p[0]) + 0.05, abs(q[1] - p[1]) + 0.05, 0.06), mat=fm)
    B.box('lfv', (ex, ey, (z0 + z1) / 2), (0.06, 0.06, z1 - z0), mat=fm)
# balcony: a shallow slab and a rail of balusters in silhouette against the light
B.box('slab', ((x0 + x1) / 2, FY - 0.22, FL - 0.06), (x1 - x0 + 0.5, 0.5, 0.12), mat=A.mat_prelit('slab', const='#4E4668', haze_scale=20))
rm = A.mat_prelit('rail', const='#1E1A28', haze_scale=20)
B.box('railtop', ((x0 + x1) / 2, FY - 0.42, FL + 0.98), (x1 - x0 + 0.42, 0.05, 0.05), mat=rm)
B.box('railbot', ((x0 + x1) / 2, FY - 0.42, FL + 0.1), (x1 - x0 + 0.42, 0.04, 0.04), mat=rm)
for xb in np.arange(x0 - 0.18, x1 + 0.2, 0.13):
    B.box('bal', (xb, FY - 0.42, FL + 0.54), (0.022, 0.022, 0.88), mat=rm)
for xs in (x0 - 0.21, x1 + 0.21):
    B.box('rs', (xs, FY - 0.2, FL + 0.54), (0.04, 0.44, 0.04), mat=rm)

# her window: closed casement, glass reflecting the sky, her seated silhouette lit cool by the laptop
D.mesh('herglass', np.array([[opH[0], FY + 0.06, opH[2]], [opH[1], FY + 0.06, opH[2]], [opH[1], FY + 0.06, opH[3]], [opH[0], FY + 0.06, opH[3]]]), [[0, 1, 2, 3]],
       mat=A.mat_thread('hg', '#8E88B8', strength=0.35))
for zz in (opH[2] + 0.02, opH[3] - 0.04, (opH[2] + opH[3]) / 2):
    B.box('hf', (0, FY + 0.06, zz), (opH[1] - opH[0], 0.06, 0.05), mat=fm)
B.box('hfv', (0, FY + 0.06, (opH[2] + opH[3]) / 2), (0.05, 0.06, opH[3] - opH[2]), mat=fm)
hb, hh, _, _ = L.figure('sit', at=(0.2, FY + 1.5, FL), facing=-90.0)
B.figure_obj('her', np.concatenate([hb, hh]), voxel=0.008, mat=A.mat_prelit('hersil', const='#1C1A2C', haze_scale=20))
B.box('desk', (0.2, FY + 0.95, FL + 0.74), (1.3, 0.6, 0.04), mat=A.mat_prelit('desk', const='#232034', haze_scale=20))
B.box('laptop', (0.2, FY + 0.95, FL + 0.87), (0.32, 0.02, 0.22), rotz=0, mat=A.mat_glow('screen', '#BFD4F2', strength=1.4, haze=False))

# ---------------------------------------------------------------- the neighbour: silhouette in profile with a warm rim
body, hair, phone, mouth = L.figure('phone', at=(NX + 0.22, FY + 0.12, FL), facing=200.0, mirror=True)
fig = B.figure_obj('neighbour', np.concatenate([body, hair]), voxel=0.007, mat=A.mat_prelit('nb', haze_scale=20))
FV, FT, FN = D.mesh_arrays(fig)
vdir = (FV - cam.pos); vdir /= np.linalg.norm(vdir, axis=1, keepdims=True)
ldir = (LAMP_N - FV); ldir /= np.linalg.norm(ldir, axis=1, keepdims=True)
edge = np.clip(1.0 - np.abs(np.sum(FN * vdir, 1)), 0, 1) ** 1.6
toward = np.clip(np.sum(FN * ldir, 1), 0, 1)
sil = D.lin3('#221C2E')
fcol = sil[None] + (LAMP_C * 2.2)[None] * (edge * toward)[:, None] + D.lin3('#3A3456')[None] * (np.clip(-FN[:, 1], 0, 1) * 0.25)[:, None]
D.set_pattr(fig, 'col', fcol)
#print('FCOL', np.percentile(fcol, [5, 50, 95], axis=0).round(3).tolist(), [m.name for m in fig.data.materials], fig.data.attributes.keys())
if phone is not None:
    pc, ps, fa = phone
    B.box('phone', pc, ps, rotz=fa, mat=A.mat_glow('ph', '#CFE0F6', strength=1.6, haze=False))

# ---------------------------------------------------------------- her voice: one thread of light out of the opening into the words
txt_loc = np.array([NX + 0.15, FY - 0.55, FL + 3.0])
src = np.array(mouth) + np.array([-0.05, -0.05, 0.0])
path = B.bezier(src, src + np.array([-0.15, -0.35, 0.35]), txt_loc + np.array([-0.9, 0.1, -0.85]), txt_loc + np.array([-0.62, 0.0, -0.3]), 80)
zt = cam.cam(path)[:, 2]
tt = np.linspace(0, 1, len(path))
th = B.tube('voice', path, zt * (0.9 + 2.4 * tt) / cam.fpx, A.mat_thread('voicem', A.PAL['honey_hi'], strength=3.2), seg=8)
D.set_pattr(th, 't', np.repeat(0.15 + 0.85 * tt, 8))
tob, em_m = B.text_aligned('words', 'Running late.', cam, txt_loc, 72.0, D.mat_emit('cream', A.PAL['cream'], 1.0))

D.bloom(threshold=0.95, size=6, glare='BLOOM', strength=0.45)
tb = time.time() - t0
out = f'{D.DIR}/renders/A_KF12.png' if pct == 100 else f'/tmp/dirs/A_KF12_{pct}_' + os.environ.get('TAG', 'x') + '.png'
tm = D.render(out)
info = dict(text_box=B.text_bbox(cam, tob), text_em_px=round(float(D.em_px(cam, txt_loc, em_m)), 1), build_s=round(tb, 1), render=tm, spp=spp,
            cam=dict(pos=[round(float(v), 2) for v in cam.pos], bearing=round(cam.bearing, 1), pitch=round(cam.pitch, 1), lens=cam.lens))
print('INFO', info)
if pct == 100:
    D.log(f'{D.DIR}/renders/timings.json', {'A_KF12': info})
    D.save_blend(f'{D.DIR}/A_KF12.blend')
