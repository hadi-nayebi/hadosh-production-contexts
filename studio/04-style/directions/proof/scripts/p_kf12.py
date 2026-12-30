"""Proof KF12 (film 46.0 s, line 15 "A voice becomes text;").
Next door to her: the neighbour on her balcony in her French window (axis 4, top floor), turned toward us, phone at
her ear, talking; her face lit by the dusk sky from the street and by the phone's glow on her cheek, the warm room lamp
behind her as the rim. Her voice leaves her mouth as one thread of light that becomes the words "Running late." over
her block's baked wall. Her (the protagonist's) window, axis 5, is out of frame: whole or not at all.
The move (type check): a 2 s drift, 0.5 m west and 0.15 m up, the key at frame 30.
usage: python3.13 p_kf12.py still [pct] [spp] | typecrop [spp]"""
import sys
import os
import math
import time
import numpy as np
import bpy
from mathutils import Matrix
import pkit as K
import pfacade as F

D, L, A, B, G = K.D, K.L, K.A, K.B, K.G
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
pct = int(sys.argv[2]) if len(sys.argv) > 2 and MODE != 'typecrop' else 100
spp = int(sys.argv[3]) if len(sys.argv) > 3 and MODE != 'typecrop' else (int(sys.argv[2]) if MODE == 'typecrop' and len(sys.argv) > 2 else 32)
KEY_T = 46.0
F_KEY, NF = 30, 60
t0 = time.time()
sc = K.scene('P_KF12', spp=spp, glossy=1, transparent=12, pct=pct)
y0 = float(G.HER_FACE_Y)
FL = G.HER_FLOOR
NX = F.AX[4]                                   # -4.5
AIM = np.array([NX - 0.55, y0 - 0.2, FL + 1.52])
off = math.radians(21.0)
KPOS = np.array([AIM[0] + 13.2 * math.sin(off), y0 - 13.2 * math.cos(off), FL + 1.75])
LENS = 110.0


def cam_at(f):
    t = (f - F_KEY) / K.FPS
    p = KPOS + np.array([-0.25, 0.0, 0.075]) * t
    d = AIM + np.array([-0.25, 0.0, 0.0]) * t - p
    return D.Cam(p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), LENS)


cam = cam_at(F_KEY)
co = D.camera(cam, clip=(0.05, 3.0e4))
for f in range(1, NF + 1):
    c = cam_at(f)
    R, U, Fw, p = c.right, c.up, c.fwd, c.pos
    co.matrix_world = Matrix(((R[0], U[0], -Fw[0], p[0]), (R[1], U[1], -Fw[1], p[1]), (R[2], U[2], -Fw[2], p[2]), (0, 0, 0, 1)))
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
sc.frame_start, sc.frame_end = 1, NF
sc.frame_set(F_KEY)
CAMS = [cam_at(f) for f in range(1, NF + 1)]
A.sky()

# ---------------------------------------------------------------- the block (baked), glass, balconies
F.load_baked(K.BAKE + '/blocks_baked.blend', haze={'blk_core': 20.0, 'blk_rest': 20.0}, tint={'blk_core': 0.70, 'blk_rest': 0.70})
Mtmp = F.painted_mats()
objs, recs = F.build_block(lambda n: Mtmp[n])
for ob in objs.values():
    bpy.data.objects.remove(ob)
F.windows_mesh(recs)
F.balconies(A.mat_prelit('bslab', const='#5E5268', haze_scale=20), A.mat_prelit('brail', const='#1E1A28', haze_scale=20))

# ---------------------------------------------------------------- her room: warm, the standard lamp behind her
LAMP = np.array([NX + 1.05, y0 + 2.9, FL + 1.62])
LAMP_C = D.lin3('#FFC27A')


def room_box(name, xc, w, depth, z0, z1, lamps, amb):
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
        nn = 16
        for j in range(nn + 1):
            for i in range(nn + 1):
                p = a + (b_ - a) * i / nn + (c4 - a) * j / nn
                c = amb.copy()
                for (lp, lc, k, r) in lamps:
                    v = lp - p; dd = np.linalg.norm(v)
                    c = c + lc * k * max(0.0, float(n @ (v / dd))) / (1 + (dd / r) ** 2)
                RV.append(p); RC.append(c)
        for j in range(nn):
            for i in range(nn):
                q = base + j * (nn + 1) + i
                RF.append([q, q + 1, q + nn + 2, q + nn + 1])
    return D.mesh(name, np.array(RV), RF, mat=A.mat_prelit(name + '_m', haze_scale=20), pattrs={'col': np.array(RC, np.float32)})


room_box('nb_room', NX, 4.3, 4.2, FL, FL + 3.3, [(LAMP, LAMP_C, 0.75, 1.2)], D.lin3('#2C2028'))
B.lathe('lampshade', [(0.24, 0), (0.15, 0.30)], LAMP[0], LAMP[1], seg=20, mat=A.mat_glow('shade', '#FFD9A0', strength=2.4, haze=False), z0=LAMP[2] - 0.15)
B.box('lampstem', (LAMP[0], LAMP[1], FL + 0.74), (0.03, 0.03, 1.48), mat=A.mat_prelit('stem', const='#2A2032', haze_scale=20))
pm = A.mat_prelit('props', const='#4E3230', haze_scale=20)
B.box('cupboard', (NX - 1.45, y0 + 3.85, FL + 1.0), (0.9, 0.6, 2.0), mat=pm)
B.box('shelf', (NX - 0.3, y0 + 4.08, FL + 1.85), (1.2, 0.22, 0.03), mat=pm)
for i in range(7):
    hb = 0.18 + 0.07 * L.h(i, 4.2)
    col = ['#7A4A3A', '#4A5A6E', '#8A6A3A', '#6A3A4A', '#4A6A4A'][i % 5]
    B.box('book', (NX - 0.75 + i * 0.12, y0 + 4.06, FL + 1.87 + hb / 2), (0.09, 0.16, hb), mat=A.mat_prelit('bk%d' % i, const=col, haze_scale=20))
B.box('picture', (NX + 0.55, y0 + 4.17, FL + 1.55), (0.55, 0.03, 0.42), mat=A.mat_prelit('pic', const='#7A4A3C', haze_scale=20))
# the French window: its east leaf open inward (glass holding the lamp), frames in painted wood
fm = A.mat_prelit('frame', const='#5E544E', haze_scale=20)
x0w, x1w = NX - F.WW / 2, NX + F.WW / 2
z0w, z1w = FL + 0.0, FL + 2.75
a = math.radians(78)
hx, hy = x1w, y0 + F.RD
ex, ey = hx - 0.82 * math.cos(a), hy + 0.82 * math.sin(a)
D.mesh('leafg', np.array([[hx, hy, z0w + 0.05], [ex, ey, z0w + 0.05], [ex, ey, z1w - 0.05], [hx, hy, z1w - 0.05]]), [[0, 1, 2, 3]],
       mat=A.mat_prelit('leafg', haze_scale=20), pattrs={'col': np.array([D.lin3('#5A4048'), D.lin3('#7A5A60'), D.lin3('#9A7E90'), D.lin3('#7A6080')])})
for zz in (z0w + 0.05, z1w - 0.07, z0w + 1.0):
    B.box('lf', ((hx + ex) / 2, (hy + ey) / 2, zz), (abs(ex - hx) + 0.05, abs(ey - hy) + 0.05, 0.05), mat=fm)
B.box('lfv', (ex, ey, (z0w + z1w) / 2), (0.05, 0.05, z1w - z0w), mat=fm)
K.spill('spill', y0 - 0.135, (x0w, x1w, z0w, z1w), (NX - 3.5, NX + 3.0, FL - 0.4, FL + 4.0), '#FFB06A', 0.16, fall=0.45)

# ---------------------------------------------------------------- the neighbour (lit face): sky fill, phone glow, warm rim
HAT = np.array([NX + 0.10, y0 - 0.22, FL])
YAW = 14.0
objs_nb = K.person_lit('phone', 'phone', 'talk', tuple(HAT), YAW, [], tag='nb')        # first pass: find the phone
ph = [o for o in objs_nb if o.name.endswith('_screen')]
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in ph:
    me = o.evaluated_get(dg).to_mesh(); pts += [o.matrix_world @ v.co for v in me.vertices]; o.evaluated_get(dg).to_mesh_clear()
PHONE = np.array(pts).mean(0) if pts else HAT + np.array([0.15, 0.0, 1.55])
head = [o for o in objs_nb if o.name.endswith('_skin')]
for o in objs_nb:
    bpy.data.objects.remove(o)
SKY = HAT + np.array([2.0, -7.0, 2.5])            # the open sky over the street, in front of her (soft, cool)
lamps_nb = [(SKY, '#B8B0D8', 2.3, 6.0, 0.6), (PHONE + np.array([0.0, 0.0, 0.0]), '#D6E6FA', 0.9, 0.09, 0.2), (LAMP, '#FFC27A', 1.2, 1.4, 0.3)]
objs_nb = K.person_lit('phone', 'phone', 'talk', tuple(HAT), YAW, lamps_nb, amb=('#4A3E58', 0.30),
                       rim=((-0.25, 0.95, 0.25), '#FFC79A', 0.55), tag='nb', haze=20.0, screen_col='#E2EEFA')

# ---------------------------------------------------------------- her voice: one thread from her mouth into the words
txt_screen = (560.0, 330.0)                        # left third, over the wall at head height
_r = cam.ray(*txt_screen)
txt_loc = cam.pos + _r * ((y0 - 0.6 - cam.pos[1]) / _r[1])
em_px = 72.0
tob, em_m = B.text_aligned('words', 'Running late.', cam, txt_loc, em_px, D.mat_emit('cream', A.PAL['cream'], 1.0))
mouth = PHONE + np.array([-0.02, -0.10, -0.04])
# the mouth: front of the face (her facing direction) below the eyes
fwn = np.array([math.sin(math.radians(YAW)), -math.cos(math.radians(YAW)), 0.0])
hp = [o for o in objs_nb if o.name.endswith('_inner')]
if hp:
    me = hp[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mouth = np.array([hp[0].matrix_world @ v.co for v in me.vertices]).mean(0) + fwn * 0.03
    hp[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
end = txt_loc + cam.right * em_m * 3.2 - cam.up * em_m * 0.75
path = B.bezier(mouth, mouth + fwn * 0.35 + np.array([0, 0, 0.12]), end - cam.up * 0.35 + cam.right * 0.25, end, 70)
tt = np.linspace(0, 1, len(path))
th = K.tube_px('voice', path, cam, 8.0, A.mat_thread('voicem', A.PAL['honey_hi'], strength=3.0), taper=0.55 + 0.45 * np.clip(tt / 0.25, 0, 1))
D.set_pattr(th, 't', np.repeat(0.25 + 0.75 * tt, 10))
D.bloom(threshold=0.95, size=6, glare='BLOOM', strength=0.4)


def bbox_of(obs, c):
    P = []
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in obs:
        me = ob.evaluated_get(dg).to_mesh()
        P += [ob.matrix_world @ vv.co for vv in me.vertices]
        ob.evaluated_get(dg).to_mesh_clear()
    P = np.array(P)
    uu, vv, z = c.px(P)
    return [int(uu.min()), int(vv.min()), int(uu.max()) + 1, int(vv.max()) + 1]


info = dict(build_s=round(time.time() - t0, 1), spp=spp, text_em_px=round(float(D.em_px(cam, txt_loc, em_m)), 1), text_box=bbox_of([tob], cam),
            phone_px=[round(float(v), 1) for v in cam.px(PHONE)[:2]])
print('INFO', info)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    out = f'{OUT}/P_KF12.png' if pct == 100 else f'/tmp/pf/P_KF12_{pct}.png'
    info['render'] = D.render(out)
    print('RENDER', info['render'])
    if pct == 100:
        K.views(out)
        K.log(f'{OUT}/timings.json', {'P_KF12': info})
        K.save_blend(f'{K.PROOF}/P_KF12.blend')
elif MODE == 'typecrop':
    import ptype
    fr = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    ptype.run_crops('kf12', sc, CAMS, [tob], txt_loc, em_m, bbox_of, frames=fr)
