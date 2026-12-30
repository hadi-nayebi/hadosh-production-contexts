"""Proof KF01 (film 0.8 s, before line 1 "Did you know?"): the face frame.
Her at her open window on the top floor of her block at dusk, typing; the laptop's screen is the key on her face (cool),
the desk lamp behind her the warm rim and the room's fill; her question rises off the screen as a thread into the
words "hamburger / near me?" inside the opening. Her design is bpeople3's (the fixed bob), shaded by pkit's lamp shader
with C's material values. The facade is the designed block with the baked skin (the core group, 0.57 cm a texel).
The move (type check): a 2 s push toward the window, 1.1 m, the key at frame 30.
usage: python3.13 p_kf01.py still [pct] [spp] | typecrop [spp]"""
import sys
import os
import math
import time
import json
import numpy as np
import bpy
from mathutils import Matrix
import pkit as K
import pfacade as F

D, L, A, B, G = K.D, K.L, K.A, K.B, K.G
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
pct = int(sys.argv[2]) if len(sys.argv) > 2 and MODE != 'typecrop' else 100
spp = int(sys.argv[3]) if len(sys.argv) > 3 and MODE != 'typecrop' else (int(sys.argv[2]) if MODE == 'typecrop' and len(sys.argv) > 2 else 32)
KEY_T = 0.8
F_KEY, NF = 30, 60
t0 = time.time()
sc = K.scene('P_KF01', spp=spp, glossy=1, transparent=12, pct=pct)
y0 = float(G.HER_FACE_Y)
FL = G.HER_FLOOR
# the layout key's position (keys3 KF01), re-aimed at the opening and on a longer lens so her face carries the frame
# (head about 130 px tall at 1080, the opening and its stone surround filling the height)
KPOS = np.array([7.35, 44.89, 22.6])
AIM = np.array([0.02, y0 + 0.6, FL + 1.66])
_d = AIM - KPOS
KEY = dict(pos=KPOS, bearing=math.degrees(math.atan2(_d[0], _d[1])), pitch=math.degrees(math.atan2(_d[2], math.hypot(_d[0], _d[1]))), lens=120.0)


def cam_at(f):
    """the push: along the line to the aim point, 0.55 m per second, constant (no stop at the key)"""
    t = (f - F_KEY) / K.FPS
    d = AIM - KEY['pos']; d /= np.linalg.norm(d)
    return D.Cam(KEY['pos'] + d * 0.55 * t, KEY['bearing'], KEY['pitch'], KEY['lens'])


cam = cam_at(F_KEY)
co = D.camera(cam, clip=(0.05, 3.0e4))
for f in range(1, NF + 1):
    c = cam_at(f)
    R, U, Fw, p = c.right, c.up, c.fwd, c.pos
    co.matrix_world = Matrix(((R[0], U[0], -Fw[0], p[0]), (R[1], U[1], -Fw[1], p[1]), (R[2], U[2], -Fw[2], p[2]), (0, 0, 0, 1)))
    co.keyframe_insert('location', frame=f)
sc.frame_start, sc.frame_end = 1, NF
sc.frame_set(F_KEY)
CAMS = [cam_at(f) for f in range(1, NF + 1)]
A.sky()

# ---------------------------------------------------------------- the block (baked) and its glass, balconies
F.load_baked(K.BAKE + '/blocks_baked.blend', haze={'blk_core': 20.0, 'blk_rest': 20.0})
Mtmp = F.painted_mats()
objs, recs = F.build_block(lambda n: Mtmp[n])
for ob in objs.values():
    bpy.data.objects.remove(ob)
F.windows_mesh(recs)
F.balconies(A.mat_prelit('bslab', const='#5A4E6A', haze_scale=20), A.mat_prelit('brail', const='#1E1A28', haze_scale=20))

# ---------------------------------------------------------------- her room: a warm, dim room; the light pools on the desk
# her place: on the ray through the opening's centre-right at seat height, 1.45 m inside (visible past the jamb)
_r = cam.ray(*[float(v) for v in cam.px(np.array([0.25, y0, FL + 1.05]))[:2]])
_tt = (y0 + 1.45 - cam.pos[1]) / _r[1]
_hp = cam.pos + _r * _tt
HER_AT = np.array([_hp[0], y0 + 1.45, FL]); HER_YAW = -4.0
fw = np.array([math.sin(math.radians(HER_YAW)), -math.cos(math.radians(HER_YAW)), 0.0])
SCREEN = HER_AT + fw * 0.50 + np.array([0, 0, 0.99])
DLAMP = HER_AT + np.array([-1.30, 0.95, 1.22])            # the desk lamp's bulb, behind her left shoulder
DLAMP_C = D.lin3('#FFC27A')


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


lamps_room = [(DLAMP, DLAMP_C, 0.55, 1.1), (SCREEN, D.lin3('#BFD4F2'), 0.10, 0.6)]
room_box('her_room', 0.0, 4.3, 4.2, FL, FL + 3.35, lamps_room, D.lin3('#2E2230'))
room_box('nb_room', -4.5, 4.3, 4.2, FL, FL + 2.95, [(np.array([-5.2, y0 + 2.8, FL + 1.6]), DLAMP_C, 1.6, 1.6)], D.lin3('#3A2A30'))
wood = A.mat_prelit('desk', haze_scale=20)
desk_c = HER_AT + fw * 0.62
B.box('desk', (desk_c[0], desk_c[1], FL + 0.79), (1.5, 0.72, 0.04), rotz=HER_YAW, mat=wood)
D.set_pattr(bpy.data.objects['desk'], 'col', np.array([D.lin3('#5A3A2C') * 1.6] * 8))
for sx in (-0.68, 0.68):
    for sy in (-0.3, 0.3):
        q = desk_c + np.array([math.cos(math.radians(HER_YAW)), math.sin(math.radians(HER_YAW)), 0]) * sx + fw * sy
        B.box('leg', (q[0], q[1], FL + 0.385), (0.04, 0.04, 0.77), mat=A.mat_prelit('leg', const='#2A1E22', haze_scale=20))
B.box('seat', tuple(HER_AT - fw * 0.02 + np.array([0, 0, 0.46])), (0.46, 0.46, 0.05), rotz=HER_YAW, mat=A.mat_prelit('seat', const='#3A2A30', haze_scale=20))
B.box('back', tuple(HER_AT - fw * 0.25 + np.array([0, 0, 0.78])), (0.44, 0.04, 0.62), rotz=HER_YAW, mat=A.mat_prelit('seatb', const='#2E2228', haze_scale=20))
# the desk lamp: a weighted base, an arm, a glowing shade (the room's warm source)
lb = DLAMP + np.array([0.15, -0.05, -1.18])
B.box('lbase', (lb[0], lb[1], FL + 0.82), (0.16, 0.16, 0.03), mat=A.mat_prelit('lb', const='#2A2A30', haze_scale=20))
B.tube('larm', np.array([[lb[0], lb[1], FL + 0.82], [lb[0] - 0.05, lb[1], FL + 1.15], DLAMP + np.array([0.0, 0.0, 0.08])]), 0.012, A.mat_prelit('la', const='#2A2A30', haze_scale=20), seg=6)
B.lathe('lshade', [(0.13, 0), (0.05, 0.13)], DLAMP[0], DLAMP[1], seg=18, mat=A.mat_glow('lshade', '#FFE0A8', strength=2.4, haze=False), z0=DLAMP[2] - 0.05)
# a shelf and a framed print on the back wall, books (warm silhouettes the lamp catches)
B.box('shelf', (-1.2, y0 + 4.08, FL + 1.75), (1.3, 0.22, 0.03), mat=A.mat_prelit('shelf', const='#4A3028', haze_scale=20))
for i in range(9):
    hb = 0.20 + 0.06 * L.h(i, 2.2)
    col = ['#6E4A3A', '#3E4A5E', '#7A5A3A', '#5A3A4A', '#4A5A4A'][i % 5]
    B.box('book', (-1.75 + i * 0.11, y0 + 4.06, FL + 1.77 + hb / 2), (0.08, 0.16, hb), mat=A.mat_prelit('bk%d' % i, const=col, haze_scale=20))
B.box('print', (1.15, y0 + 4.17, FL + 1.85), (0.62, 0.03, 0.46), mat=A.mat_prelit('print', const='#3E3240', haze_scale=20))
B.box('printin', (1.15, y0 + 4.15, FL + 1.85), (0.50, 0.03, 0.34), mat=A.mat_prelit('printin', const='#6E5A5E', haze_scale=20))
fm = A.mat_prelit('frame', const='#8A7E78', haze_scale=20)
ox1 = F.WW / 2
K.spill('spill', y0 - 0.135, (-F.WW / 2, F.WW / 2, G.HER_SILL, G.HER_HEAD), (-3.2, 3.2, FL - 0.6, FL + 4.2), '#FFB06A', 0.22, fall=0.6)
# the left leaf open flat against the reveal (a frame edge only)
B.box('lfl', (-ox1 + 0.03, y0 + F.RD + 0.02, (G.HER_SILL + G.HER_HEAD) / 2), (0.05, 0.05, G.HER_HEAD - G.HER_SILL), mat=fm)

# ---------------------------------------------------------------- her (lit face)
lamps_her = [(SCREEN, '#D2E2F8', 2.1, 0.45, 0.15), (DLAMP, '#FFC27A', 1.1, 0.9, 0.35)]
objs_her = K.person_lit('her', 'typing', 'curious', tuple(HER_AT), HER_YAW, lamps_her, amb=('#5E4E60', 0.26),
                        rim=((-0.55, 0.65, 0.5), '#FFC79A', 0.30), tag='her', haze=20.0, screen_col='#E6F0FA')

# ---------------------------------------------------------------- the words and the thread off the screen
# the words: in the opening's upper half on screen, 2.4 m inside the room (over the dim back of the room)
_r2 = cam.ray(*[float(v) for v in cam.px(np.array([0.22, y0, FL + 2.42]))[:2]])
txt_loc = cam.pos + _r2 * ((y0 + 2.0 - cam.pos[1]) / _r2[1])
u = cam.right.copy(); v = cam.up.copy()
em_px = 70.0
em_m = D.em_for(cam, txt_loc, em_px)
mat_t = D.mat_emit('cream', A.PAL['cream'], 1.0)
t1 = D.text('w1', 'hamburger', em_m, txt_loc + v * em_m * 0.62, u, v, mat_t)
t2 = D.text('w2', 'near me?', em_m, txt_loc - v * em_m * 0.62, u, v, mat_t)
scr_top = SCREEN + np.array([0, 0, 0.16]) - fw * 0.03
end = txt_loc - v * em_m * 1.25 + u * em_m * 1.9
thread = B.bezier(scr_top, scr_top + np.array([0, 0, 0.30]) - u * 0.12, end - v * 0.35 - u * 0.05, end, 50)
tt = np.linspace(0, 1, len(thread))
th = K.tube_px('thread', thread, cam, 8.0, A.mat_thread('thm', A.PAL['honey_hi'], strength=2.6), taper=0.6 + 0.4 * np.clip(tt / 0.25, 0, 1))
D.set_pattr(th, 't', np.repeat(0.3 + 0.7 * tt, 10))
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


info = dict(build_s=round(time.time() - t0, 1), spp=spp, text_em_px=round(float(D.em_px(cam, txt_loc, em_m)), 1), text_box=bbox_of([t1, t2], cam))
print('INFO', info)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    out = f'{OUT}/P_KF01.png' if pct == 100 else f'/tmp/pf/P_KF01_{pct}.png'
    info['render'] = D.render(out)
    print('RENDER', info['render'])
    if pct == 100:
        K.views(out)
        K.log(f'{OUT}/timings.json', {'P_KF01': info})
        K.save_blend(f'{K.PROOF}/P_KF01.blend')
elif MODE == 'typecrop':
    import ptype
    fr = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    ptype.run_crops('kf01', sc, CAMS, [t1, t2], txt_loc, em_m, bbox_of, frames=fr)
