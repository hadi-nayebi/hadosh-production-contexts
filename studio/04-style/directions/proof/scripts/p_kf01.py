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
# v2 (review-proof-v1 KF01): 180 mm from the same place (her head about 270 px, the opening and its room fill the
# width, no wall area over 30 %), aimed between her and the room's upper back wall that carries her words
KPOS = np.array([7.35, 44.89, 22.6])
AIM = np.array([float(os.environ.get('K1AX', '-0.34')), y0 + 0.9, FL + float(os.environ.get('K1AZ', '1.50'))])
_d = AIM - KPOS
KEY = dict(pos=KPOS, bearing=math.degrees(math.atan2(_d[0], _d[1])), pitch=math.degrees(math.atan2(_d[2], math.hypot(_d[0], _d[1]))), lens=float(os.environ.get('K1L', '180')))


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
# colour script act 1 (G7): outside the warm room the dusk wall a step bluer
F.load_baked(K.BAKE + '/blocks_baked.blend', haze={'blk_core': 20.0, 'blk_rest': 20.0}, tint={'blk_core': (0.84, 0.88, 1.04, 1.0), 'blk_rest': (0.84, 0.88, 1.04, 1.0)})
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
HER_AT = np.array([_hp[0], y0 + 1.45, FL]); HER_YAW = 6.0          # v3: turned 10 deg toward the window (both eyes read)
fw = np.array([math.sin(math.radians(HER_YAW)), -math.cos(math.radians(HER_YAW)), 0.0])
# v4 (review-proof-v3 KF01 fix 1: "the laptop reads backwards"): the screen's light comes from the lit screen itself:
# the lid's centre, 3 cm out on her side (v3 placed it 0.70 m in front of her at 1.0 m, beside the lid)
import pfigure as _PFs
_hu = 1.66 / 5.0
_c6, _s6 = math.cos(math.radians(HER_YAW)), math.sin(math.radians(HER_YAW))
_Rz6 = np.array([[_c6, -_s6, 0], [_s6, _c6, 0], [0, 0, 1]])
_q6 = np.array([0, 0.30, 1.0]); _q6 /= np.linalg.norm(_q6)
_lid6 = HER_AT + _Rz6 @ (np.array([0, -1.95 * _hu, 2.55 * _hu]) + np.array([0, -0.36 * _hu, 0.025 * _hu]) + _q6 * (_PFs.LAP_H / 2) * _hu)
_ln6 = _Rz6 @ np.array([0, -_q6[2], _q6[1]])
SCREEN = _lid6 - _ln6 * 0.03
DLAMP = HER_AT + np.array([-1.0, 1.8, 1.25])              # the lamp's bulb, on a side table 1.8 m behind her (v2: seen right of her head, so her words' thread rises clear of it)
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
                    # v2: the lamp's shade sends little light up: the wall above the bulb gets 30 % (her words sit there)
                    up_k = min(1.0, max(0.30, 1.0 - (p[2] - lp[2] - 0.05) / 0.5))
                    c = c + lc * k * max(0.0, float(n @ (v / dd))) / (1 + (dd / r) ** 2) * up_k
                RV.append(p); RC.append(c)
        for j in range(nn):
            for i in range(nn):
                q = base + j * (nn + 1) + i
                RF.append([q, q + 1, q + nn + 2, q + nn + 1])
    return D.mesh(name, np.array(RV), RF, mat=A.mat_prelit(name + '_m', haze_scale=20), pattrs={'col': np.array(RC, np.float32)})


lamps_room = [(DLAMP, DLAMP_C, 0.55, 1.1), (SCREEN, D.lin3('#BFD4F2'), 0.10, 0.6)]
room_box('her_room', 0.0, 4.3, 4.2, FL, FL + 3.35, lamps_room, D.lin3('#2E2230'))
room_box('nb_room', -4.5, 4.3, 4.2, FL, FL + 2.95, [(np.array([-5.2, y0 + 2.8, FL + 1.6]), DLAMP_C, 1.6, 1.6)], D.lin3('#3A2A30'))
# v2 (G3): the room's props are lit by the desk lamp and the screen in the lamp shader (form and light, not flat
# boxes): the desk, the chair back, the lamp, a shelf of books with spines, a framed print, a plant on the shelf
LR = [(DLAMP, '#FFC27A', 1.15, 1.0, 0.35), (SCREEN, '#BCD4FF', 0.35, 0.5, 0.2)]


def lit(name, c, k_amb=0.30):
    return K.mat_lamplit(name, 'flat', dict(c=c), LR, amb=('#5E4E60', k_amb), ao=0.0, haze=20.0)


desk_c = HER_AT + fw * 0.62
B.box('desk', (desk_c[0], desk_c[1], FL + 0.79), (1.0, 0.72, 0.04), rotz=HER_YAW, mat=lit('desk', '#8A5A40'))
for sx in (-0.45, 0.45):
    for sy in (-0.3, 0.3):
        q = desk_c + np.array([math.cos(math.radians(HER_YAW)), math.sin(math.radians(HER_YAW)), 0]) * sx + fw * sy
        B.box('leg', (q[0], q[1], FL + 0.385), (0.04, 0.04, 0.77), mat=lit('leg', '#3A2A2E'))
K.chair('chair', HER_AT - fw * 0.02, HER_YAW, lit('chairw', '#6A4434'), lit('chairs', '#7A5048'))     # v3: a chair, not a slab
lb = DLAMP + np.array([0.15, -0.05, -1.18])
B.box('lbase', (lb[0], lb[1], FL + 0.82), (0.16, 0.16, 0.03), mat=lit('lb', '#3A3A44'))
B.box('sidetable', (lb[0], lb[1], FL + 0.40), (0.45, 0.45, 0.80), mat=lit('sidetable', '#6A4636'))
B.tube('larm', np.array([[lb[0], lb[1], FL + 0.82], [lb[0] - 0.05, lb[1], FL + 1.15], DLAMP + np.array([0.0, 0.0, -0.02])]), 0.012, lit('la', '#3A3A44'), seg=6)   # v4: ends inside the shade (v3 poked out of its top)
B.lathe('lshade', [(0.13, 0), (0.05, 0.13)], DLAMP[0], DLAMP[1], seg=18, mat=A.mat_glow('lshade', '#FFDCA0', strength=0.80, haze=False), z0=DLAMP[2] - 0.05)   # v3: peak under 240 (v2 clipped white)
# v4 (review-proof-v3 KF01 fix 6: "a dark cap that reads as a lid"): the shade's top is open: a disc of warm light at its
# opening (the bulb seen through it), slightly lighter than the shade itself
D.mesh('lshade_top', np.array([DLAMP + np.array([0.049 * math.cos(a), 0.049 * math.sin(a), 0.081]) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]),
       [list(range(18))], mat=A.mat_glow('lshade_top', '#FFE6BC', strength=0.95, haze=False))
_rim = [DLAMP + np.array([0.132 * math.cos(a), 0.132 * math.sin(a), -0.05]) for a in np.linspace(0, 2 * math.pi, 25)]
B.tube('lrim', np.array(_rim), 0.007, lit('lrim', '#B8864E'), seg=6)                 # v3: the shade's bound rim
# a framed print, seen left of her words above the laptop (placed by its screen point at the key, on whichever wall
# that ray meets first: the oblique view sees the room's west side wall there)
_rp = D.Cam(KEY['pos'], KEY['bearing'], KEY['pitch'], KEY['lens']).ray(540.0, 420.0)
_kp = KEY['pos']
_tx = (-2.13 - _kp[0]) / _rp[0]; _ty = (y0 + 4.17 - _kp[1]) / _rp[1]
PR = _kp + _rp * min(_tx, _ty)
# v3 (KF01 fix 7): a framed painting (pkit.picture: a soft landscape), not a grey rectangle in a brown frame
_kl = 0.55 + 0.9 / (1 + (np.linalg.norm(PR - DLAMP) / 1.1) ** 2)
K.picture('print', PR, '+x' if _tx < _ty else '-y', 0.46, 0.36, lit('print', '#6E5A50'), _kl)
fm = A.mat_prelit('frame', const='#8A7E78', haze_scale=20)
ox1 = F.WW / 2
K.spill('spill', y0 - 0.135, (-F.WW / 2, F.WW / 2, G.HER_SILL, G.HER_HEAD), (-3.2, 3.2, FL - 0.6, FL + 4.2), '#FFB06A', 0.14, fall=0.45)   # v3: weaker (it browned the shutters)
# v2: the left reveal takes the room's warm spill near its inner edge (the cold blue strip fought the warm room)
def spill_reveal(name, x, y_in, y_out, z0, z1, col, k, fall=0.18, res=0.02):
    ys = np.arange(y_out, y_in + 1e-6, res); zs = np.arange(z0, z1 + 1e-6, 0.08)
    V, F_, W = [], [], []
    for j, z in enumerate(zs):
        for i, yy in enumerate(ys):
            V.append((x, yy, z)); W.append(k * math.exp(-(y_in - yy) / fall))
    ny = len(ys)
    for j in range(len(zs) - 1):
        for i in range(ny - 1):
            a = j * ny + i
            F_.append([a, a + 1, a + ny + 1, a + ny])
    m = bpy.data.materials.new(name + '_m'); nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'w'
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin(col); Lk(at.outputs['Fac'], e.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); Lk(tr.outputs[0], ad.inputs[0]); Lk(e.outputs[0], ad.inputs[1])
    o = N.new('ShaderNodeOutputMaterial'); Lk(ad.outputs[0], o.inputs['Surface'])
    ob = D.mesh(name, np.array(V), F_, mat=m, pattrs={'w': np.array(W, np.float32)})
    ob.visible_shadow = False
    return ob


spill_reveal('reveal_spill', -F.WW / 2 + 0.004, y0 + F.RD, y0, G.HER_SILL, G.HER_HEAD, '#FFB27A', 0.40, fall=0.32)
# the left leaf open flat against the reveal (a frame edge only)
# v3 (review-proof-v2 KF01 fix 6: "a cold grey strip"): the open leaf is painted cream wood lit by the room (warm on
# its room side), not a grey prelit bar
mleaf = K.mat_lamplit('leaf', 'flat', dict(c='#D8C6A8'), [(DLAMP, '#FFC27A', 0.9, 1.4, 0.5)], amb=('#8E7E8A', 0.40), ao=0.0, haze=20.0)
B.box('lfl', (-ox1 + 0.03, y0 + F.RD + 0.02, (G.HER_SILL + G.HER_HEAD) / 2), (0.05, 0.05, G.HER_HEAD - G.HER_SILL), mat=mleaf)
# v3 (KF01 fix 5: no plain surface over 25 % of the frame): her window's two board shutters folded back on the wall
# outside the stone surround (pkit.shutter_leaf: boards, joints, ledges and brace), painted grey-blue, in the dusk
# sky's fill with the room's spill over them; a zinc downpipe with collars beyond the right one
SKYD = (0.25, -0.9, 0.45)
# v4 (review-proof-v3 KF01 fix 4: "she is in a barn", "fog over the sides"): city-apartment louvred shutters (pkit
# louvre_leaf), each leaf half the window's width (0.62 m: together about 35 % of the frame, v3 45 %), painted a mid,
# slightly warm grey-mauve that sits in the dusk (v3: a pale cool grey lit 1.15x by the sky: washed out)
SH_W = 0.62
for side in (-1, 1):
    xa_, xb_ = sorted((side * (ox1 + 0.18), side * (ox1 + 0.18 + SH_W)))
    K.shutter_leaf(f'shut{"LR"[side > 0]}', xa_, xb_, G.HER_SILL - 0.02, G.HER_HEAD + 0.02, y0, col='#8A7A84', amb=('#B8B0D2', 0.78), sky=SKYD,
                   lamps=[(np.array([side * 0.3, y0 - 0.8, G.HER_HEAD - 0.6]), '#FFB27A', 0.18, 1.2, 0.5)], style='louvre')
mzinc = K.mat_lamplit('zinc', 'flat', dict(c='#6A6E80'), [], amb=('#A8A4C8', 0.55), rim=(SKYD, '#E6E2FF', 0.40), ao=0.0, haze=20.0)
XP = ox1 + 0.18 + SH_W + 0.34
B.tube('downpipe', np.array([[XP, y0 - 0.10, FL - 3.0], [XP, y0 - 0.10, FL + 3.2]]), 0.055, mzinc, seg=16)
for zc in np.arange(FL - 2.4, FL + 3.0, 1.05):
    B.tube('collar', np.array([[XP, y0 - 0.10, zc - 0.03], [XP, y0 - 0.10, zc + 0.03]]), 0.068, mzinc, seg=16)
    B.box('clip', (XP, y0 - 0.025, zc), (0.025, 0.07, 0.04), mat=mzinc)

# ---------------------------------------------------------------- her (lit face)
# v2 (G4): the screen is her key, stronger and cooler, and visibly so on her face, hands and the desk; both lamps cast
# shadows on her (ray-cast per vertex: nose, hair on the forehead, the arm on the body); her bob's side curtains
# pulled in (the 'earmuff' lump)
# v4: the screen a cool key (pale blue, not near-white) from the lid's centre, strong enough at her face (0.42 m) to read
# as screen light: about 1.5x the lamp's on her front; the lamp stays the warm rim from behind
lamps_her = [(SCREEN, '#AEC6F4', 4.0, 0.40, 0.20), (DLAMP, '#FFC27A', 1.15, 0.9, 0.35)]
import pfigure as _PF0
POSE01 = dict(_PF0.POSES['typing'], head=(16, -12, 0))      # v3: her head turned 16 deg more toward us (the far eye was foreshortened)
# v4 (review-proof-v3 KF01 fix 2: "two bread rolls"): the lid hides the keyboard's middle from this camera (2.4 deg over
# the desk), so her near hand types on the keys' right end, beyond the lid's edge: fingers nearly straight and spread
# (curl 0.20, spread 1.35), resting on the keys, four separate fingers in view; the far hand stays behind the lid
# (tested at 0.58, 0.62, 0.66 hu and curls 0.10-0.45 in /tmp crops: 0.60 / curl 0.20 is the one whose fingertips land
# on the keys instead of hanging over the base's edge)
POSE01.update(hands=((-0.36, -1.62, 2.66), (float(os.environ.get('K1HX', '0.60')), float(os.environ.get('K1HY', '-1.70')), float(os.environ.get('K1HZ', '2.72')))),
              curl=((0.55, 0.30), (float(os.environ.get('K1HC', '0.20')), 0.30)), spread=(1.15, 1.35))
objs_her = K.person_lit('her', POSE01, 'soft', tuple(HER_AT), HER_YAW, lamps_her, amb=('#5E4E60', 0.24),
                        rim=((-0.48, 0.86, 0.3), '#FFC79A', 0.34), tag='her', haze=20.0, screen_col='#E6F0FA')
n_slim = 0                    # v3: the bob is pfigure's shell (no slimming pass)
# the laptop: a silver lid lit by the lamp (not a black slab), a cool glow leaking round its edges (the lit screen
# behind it), a glow on the keyboard and a cool pool on the desk
for o in objs_her:
    if o.name.endswith('_prop'):
        o.data.materials.clear()
        # v3: no point-lamp falloff on the lid's back (v2: a dark round spot); brushed aluminium in the room's soft fill,
        # lighter toward its top edge (it faces the dusk window), the lamp's warmth only as a rim on its edges
        o.data.materials.append(K.mat_lamplit('lid', 'flat', dict(c='#AEB0C2'), [], amb=('#8C88A6', 0.62),
                                              rim=((0.0, -1.0, 0.5), '#E2E8FF', 0.30), ao=0.0, haze=20.0))
hu = 1.66 / 5.0
_cy, _sy = math.cos(math.radians(HER_YAW)), math.sin(math.radians(HER_YAW))
Rz = np.array([[_cy, -_sy, 0], [_sy, _cy, 0], [0, 0, 1]])
_q = np.array([0, 0.30, 1.0]); _q /= np.linalg.norm(_q)
base_l = np.array([0, -1.95 * hu, 2.55 * hu])
import pfigure as _PF
lid_l = base_l + np.array([0, -0.36 * hu, 0.025 * hu]) + _q * (_PF.LAP_H / 2) * hu
lid_w = HER_AT + Rz @ lid_l
lid_n = Rz @ np.array([0, -_q[2], _q[1]])                  # the lid's back normal (toward the window)
lid_u = Rz @ np.array([1.0, 0, 0]); lid_v = Rz @ _q
gc = lid_w + lid_n * (-0.012)                               # just behind the lid, on her side
GV = [gc + lid_u * su * (_PF.LAP_W / 2 + 0.005) * hu + lid_v * sv * (_PF.LAP_H / 2 + 0.006) * hu for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
D.mesh('bezel_glow', np.array(GV), [[0, 1, 2, 3]], mat=A.mat_glow('bezel', '#B8D0F4', strength=0.9, haze=False))
kb = HER_AT + Rz @ (base_l + np.array([0, 0.05 * hu, 0.035 * hu]))
D.mesh('kbd_glow', np.array([kb + lid_u * su * 0.46 * hu + Rz @ np.array([0, sv * 0.30 * hu, 0]) for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), [[0, 1, 2, 3]],
       mat=A.mat_glow('kbd', '#9FB8E0', strength=0.55, haze=False))


def additive(name, V, F_, W, col):
    m = bpy.data.materials.new(name + '_m'); nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'w'
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin(col); Lk(at.outputs['Fac'], e.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); Lk(tr.outputs[0], ad.inputs[0]); Lk(e.outputs[0], ad.inputs[1])
    o = N.new('ShaderNodeOutputMaterial'); Lk(ad.outputs[0], o.inputs['Surface'])
    ob = D.mesh(name, np.array(V), F_, mat=m, pattrs={'w': np.array(W, np.float32)})
    ob.visible_shadow = False
    return ob


def glow_disc(name, c, r, col, k, res=0.03):
    # an additive cool pool of screen light on the desk top (pre-lit, no noise)
    xs = np.arange(-r, r + 1e-6, res)
    V, F_, W = [], [], []
    for j, yy in enumerate(xs):
        for i, xx in enumerate(xs):
            d = math.hypot(xx, yy) / r
            V.append((c[0] + xx, c[1] + yy, c[2])); W.append(k * max(0.0, 1 - d) ** 2)
    nx = len(xs)
    for j in range(nx - 1):
        for i in range(nx - 1):
            a = j * nx + i
            F_.append([a, a + 1, a + nx + 1, a + nx])
    return additive(name, V, F_, W, col)


# v4: the screen's light on the desk falls only on her side of the lid (a half-disc toward her, its edge at the hinge);
# v3's pool was centred under the lid and spilled onto the desk on our side
def glow_half(name, c, nrm, r, col, k, res=0.025):
    xs = np.arange(-r, r + 1e-6, res)
    V, F_, W = [], [], []
    for j, yy in enumerate(xs):
        for i, xx in enumerate(xs):
            p_ = np.array([c[0] + xx, c[1] + yy, c[2]])
            d = math.hypot(xx, yy) / r
            side = float(np.dot(p_[:2] - c[:2], -nrm[:2]))                # > 0 on her side of the hinge line
            V.append(tuple(p_)); W.append(k * max(0.0, 1 - d) ** 2 * float(np.clip(side / 0.06, 0, 1)))
    nx = len(xs)
    for j in range(nx - 1):
        for i in range(nx - 1):
            a = j * nx + i
            F_.append([a, a + 1, a + nx + 1, a + nx])
    return additive(name, V, F_, W, col)


_hinge = lid_w - lid_v * (_PF.LAP_H / 2) * hu
glow_half('desk_glow', np.array([_hinge[0], _hinge[1], FL + 0.815]), lid_n, 0.50, '#AFC8F0', 0.30)
shad = K.person_shadows(objs_her, lamps_her, radii=[0.12, 0.05], skip=('eye', 'white', 'brow', 'mouth', 'inner', 'cheek', 'screen', 'hair'))

# ---------------------------------------------------------------- the words and the thread off the screen
# the words: in the opening's upper half on screen, 2.4 m inside the room (over the dim back of the room)
# v2: placed by its screen point (the two lines' centre), 2.0 m inside the room, over the dim upper back wall
TXT_UV = (float(os.environ.get('K1TU', '860')), float(os.environ.get('K1TV', '250')))
_r2 = cam.ray(*TXT_UV)
txt_loc = cam.pos + _r2 * ((y0 + 2.0 - cam.pos[1]) / _r2[1])
u = cam.right.copy(); v = cam.up.copy()
em_px = 70.0
em_m = D.em_for(cam, txt_loc, em_px)
mat_t = D.mat_emit('cream', A.PAL['cream'], 1.0)
t1 = D.text('w1', 'hamburger', em_m, txt_loc + v * em_m * 0.62, u, v, mat_t)
t2 = D.text('w2', 'near me?', em_m, txt_loc - v * em_m * 0.62, u, v, mat_t)
scr_top = lid_w + lid_v * (_PF.LAP_H / 2) * hu + np.array([0, 0, 0.03])        # v3: from the lid's top edge (the smaller lid)
end = txt_loc - v * em_m * 1.50 - u * em_m * 0.6        # under the words' middle (v2: never across her face)
thread = B.bezier(scr_top, scr_top + np.array([0, 0, 0.30]) - u * 0.12, end - v * 0.35 - u * 0.05, end, 50)
# v4 (one token language, proof.md): her typed words rise as tokens, the same streaks as KF02's crowd (bright head up,
# fading tail), born small and faint at the lid's edge (size from 30 % over the first 18 % of the path, fade-in over
# the first 12 % of a token's time), evenly spaced about 55 px apart, gone before the words (path share 0.80-0.97);
# no continuous line (a constant line read as a wire or a laser)
TOK_N, TOK_SPD = 9, 0.25
tok01, _ = K.token_system('her_tokens', [thread], [TOK_N], co, cam.fpx, K.mat_token('tok01', A.PAL['honey_hi'], strength=6.0, haze_scale=20.0),
                          spx=[3.3], lpx=[42.0], spd=[TOK_SPD], br=[1.0], fade=(0.86, 0.99), t0=KEY_T - F_KEY / K.FPS, warp=[1.0], even=[True],
                          fin=0.12, gin=0.18)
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


_hd = [o for o in objs_her if o.name.endswith('_hair') or o.name.endswith('_skin')]
_P = np.array([o.matrix_world @ v.co for o in _hd for v in o.data.vertices])
_P = _P[_P[:, 2] > HER_AT[2] + 0.95]
_hu, _hv, _ = cam.px(_P)
info = dict(build_s=round(time.time() - t0, 1), spp=spp, text_em_px=round(float(D.em_px(cam, txt_loc, em_m)), 1), text_box=bbox_of([t1, t2], cam),
            print_at=[round(float(x), 2) for x in PR], print_px=[round(float(q)) for q in cam.px(PR)[:2]], tx_ty=[round(_tx, 2), round(_ty, 2)],
            head_px=round(float(_hv.max() - _hv.min()), 1), her_at=[round(float(x), 2) for x in HER_AT],
            cand_px={str(dd): [round(float(q)) for q in cam.px(HER_AT + np.array(dd))[:2]] for dd in ((-1.3, 0.95, 1.22), (-1.0, 1.8, 1.25), (-1.4, 2.4, 1.3), (-0.7, 2.2, 1.3), (-1.8, 1.5, 1.6), (0.3, 1.0, 1.2))}, slimmed_hair_verts=n_slim, shadow_mean=shad)
print('INFO', info)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    TEST = os.environ.get('PTEST')                      # v3: test renders go to /tmp/pf, never over the deliverable
    out = f'{OUT}/P_KF01.png' if (pct == 100 and not TEST) else f'/tmp/pf/P_KF01_{pct}{TEST or ""}.png'
    info['render'] = D.render(out)
    print('RENDER', info['render'])
    if pct == 100 and not TEST:
        K.views(out)
        K.log(f'{OUT}/timings.json', {'P_KF01': info})
        K.save_blend(f'{K.PROOF}/P_KF01.blend')
elif MODE == 'typecrop':
    import ptype
    fr = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    ptype.run_crops('kf01', sc, CAMS, [t1, t2], txt_loc, em_m, bbox_of, frames=fr)
