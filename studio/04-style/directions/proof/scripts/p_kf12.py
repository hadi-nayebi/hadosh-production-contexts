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
# v2 (review-proof-v1 KF12): 135 mm, framed on the French window and the folded-back shutter at its left that
# carries her words: wall under 30 % of the frame, the railing's top near the bottom edge (her skirt below it is out
# of frame), her head larger
AIM = np.array([NX - float(os.environ.get('K12AX', '0.30')), y0 - 0.2, FL + float(os.environ.get('K12AZ', '1.565'))])   # v3: reframed on 185 mm; v4: 5.5 cm lower so the round rail's balusters show under it
off = math.radians(21.0)
KPOS = np.array([AIM[0] + 13.2 * math.sin(off), y0 - 13.2 * math.cos(off), FL + 1.95])
LENS = float(os.environ.get('K12L', '185'))            # v3: her head at least 200 px (v2 135 mm: 150 px)



def cam_at(f):
    t = (f - F_KEY) / K.FPS
    p = KPOS + np.array([-0.08, 0.0, 0.024]) * t          # v3: 0.08 m/s (on 185 mm, v2's 0.25 m/s swept the words 165 px a second)
    d = AIM + np.array([-0.08, 0.0, 0.0]) * t - p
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
F.load_baked(K.BAKE + '/blocks_baked.blend', haze={'blk_core': 20.0, 'blk_rest': 20.0}, tint={'blk_core': (0.80, 0.62, 0.70, 1.0), 'blk_rest': (0.80, 0.62, 0.70, 1.0)})
Mtmp = F.painted_mats()
objs, recs = F.build_block(lambda n: Mtmp[n])
for ob in objs.values():
    bpy.data.objects.remove(ob)
F.windows_mesh(recs)
# v2: the railing a mid value with a sky rim, its balusters 20 % thinner (they caged her in near-black)
mrail = K.mat_lamplit('brail', 'flat', dict(c='#6A6280'), [], amb=('#9A94C0', 0.55), rim=((0.35, -0.9, 0.5), '#D0CCF0', 0.45), ao=0.0, haze=20.0)
# v4 (review-proof-v3 KF12 fix 3: "a blue bar stuck on the picture"): her balcony's rail is a round-section handrail
# (4 cm) that turns back to the wall at each end in a rounded bend (no box end, no wedge), on round balusters (2.4 cm)
# 13 cm apart; mid value with the sky's rim as before. The other balconies keep the facade kit's bars.
for o in F.balconies(A.mat_prelit('bslab', const='#5E5268', haze_scale=20), mrail):
    _vz = np.array([v.co for v in o.data.vertices])
    mine = abs(float(_vz[:, 0].mean()) - NX) < 1.6 and abs(float(_vz[:, 2].mean()) - (FL + 0.5)) < 0.7
    if mine and o.name.split('.')[0] in ('brail', 'bsidet', 'bbal', 'bsbal'):
        bpy.data.objects.remove(o)
    elif o.name.startswith('bbal') or o.name.startswith('bsbal'):
        o.scale = (0.8, 0.8, 1.0)
_x0r, _x1r = NX - F.WW / 2 - 0.21, NX + F.WW / 2 + 0.21
_yf, _yw, _zr, _rb = F.Y0 - 0.46, F.Y0 - 0.02, FL + 0.98, 0.10
_rp = [(_x0r, _yw, _zr)]
for a in np.linspace(math.pi, 1.5 * math.pi, 7):
    _rp.append((_x0r + _rb + _rb * math.cos(a), _yf + _rb + _rb * math.sin(a), _zr))
for a in np.linspace(1.5 * math.pi, 2.0 * math.pi, 7):
    _rp.append((_x1r - _rb + _rb * math.cos(a), _yf + _rb + _rb * math.sin(a), _zr))
_rp.append((_x1r, _yw, _zr))
_rp = np.array(_rp)
_dd = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_rp, axis=0), axis=1))])
_rs = np.stack([np.interp(np.linspace(0, _dd[-1], 120), _dd, _rp[:, i]) for i in range(3)], 1)
B.tube('rail_round', _rs, 0.020, mrail, seg=16)
for xb_ in np.arange(_x0r + 0.04, _x1r - 0.02, 0.13):
    B.tube('baluster', np.array([[xb_, _yf, FL + 0.08], [xb_, _yf, _zr - 0.02]]), 0.012, mrail, seg=10)
for xs_ in (_x0r, _x1r):
    for yb_ in np.arange(_yf + 0.14, _yw - 0.02, 0.13):
        B.tube('baluster', np.array([[xs_, yb_, FL + 0.08], [xs_, yb_, _zr - 0.02]]), 0.012, mrail, seg=10)

# ---------------------------------------------------------------- her room: warm, the standard lamp behind her
LAMP = np.array([NX + 0.30, y0 + 0.60, FL + 1.62])     # v3: shade wholly inside the opening, 45 px clear of the east jamb (v2 was cut by it)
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


# v2 (G3): the room's props in the lamp shader (form and light): the standard lamp, a cupboard, a shelf of books with
# spines, a framed picture; the colour script's rose dusk (act 2) on the facade outside
LR12 = [(LAMP, '#FFC27A', 1.2, 1.3, 0.35)]


def lit12(name, c, k_amb=0.32):
    return K.mat_lamplit(name, 'flat', dict(c=c), LR12, amb=('#5A4458', k_amb), ao=0.0, haze=20.0)


room_box('nb_room', NX, 4.3, 4.2, FL, FL + 3.3, [(LAMP, LAMP_C, 0.75, 1.2)], D.lin3('#2C2028'))
B.lathe('lampshade', [(0.17, 0), (0.10, 0.24)], LAMP[0], LAMP[1], seg=24, mat=A.mat_glow('shade', '#FFD39A', strength=0.82, haze=False), z0=LAMP[2] - 0.12)   # v3: smaller, peak under 240
B.box('lampstem', (LAMP[0], LAMP[1], FL + 0.74), (0.03, 0.03, 1.48), mat=lit12('stem', '#3A3040'))
B.box('cupboard', (NX - 1.45, y0 + 3.85, FL + 1.0), (0.9, 0.6, 2.0), mat=lit12('cupboard', '#7A5040'))
B.box('cupdoor', (NX - 1.45 + 0.0, y0 + 3.54, FL + 1.05), (0.02, 0.01, 1.6), mat=lit12('cupdoor', '#4A3028'))
# v3 (review-proof-v2 KF12 fix 5): the books stand on the cupboard's top, whole inside the opening (v2: a shelf cut by
# the jamb); the painting dropped here (it sat behind the cupboard at this framing)
for i in range(7):
    hb = 0.20 + 0.06 * L.h(i, 4.2)
    col = ['#9A5A44', '#4E6A8A', '#A88A4A', '#7A4A5E', '#5E7E5A'][i % 5]
    xb = NX - 1.45 - 0.30 + i * 0.085
    B.box('book', (xb, y0 + 3.85, FL + 2.0 + hb / 2), (0.075, 0.16, hb), mat=lit12('bk%d' % i, col))
    B.box('spine', (xb, y0 + 3.765, FL + 2.0 + hb * 0.55), (0.077, 0.004, 0.022), mat=lit12('sp%d' % i, '#EAD8B2'))
# v3: a framed painting on the back wall right of the cupboard, above the lamp (pkit.picture), so the room's back wall
# is not one plain field
_rq = cam.ray(float(os.environ.get('K12PU', '1665')), float(os.environ.get('K12PV', '235')))
PIC = cam.pos + _rq * ((y0 + 4.17 - cam.pos[1]) / _rq[1])
K.picture('picture', PIC, '-y', 0.46, 0.36, lit12('pic', '#6E4A3C'), 0.55 + 0.9 / (1 + (np.linalg.norm(PIC - LAMP) / 1.3) ** 2))
# the French window: its east leaf open inward (glass holding the lamp), frames in painted wood
fm = A.mat_prelit('frame', const='#5E544E', haze_scale=20)
x0w, x1w = NX - F.WW / 2, NX + F.WW / 2
z0w, z1w = FL + 0.0, FL + 2.75
# v3: the open leaf removed (its frame read as a translucent bracket at the top right)
K.spill('spill', y0 - 0.135, (x0w, x1w, z0w, z1w), (NX - 3.5, NX + 3.0, FL - 0.4, FL + 4.0), '#FFB06A', 0.10, fall=0.40)
# v2: board shutters folded back against the wall each side of the French window (a designed wall, not a plain
# plane): painted slate blue, four boards with faint grooves between them, a batten top and bottom; her words stand
# on the left one (a quiet dark stage, 66 px em fits inside its boards)
SKY_DIR = np.array([0.35, -0.9, 0.35])
# v3 (review-proof-v2 KF12 fixes 1-2): real board shutters from the shared kit (pkit.shutter_leaf: five boards with dark
# joints, two ledges and a brace), painted a dusky grey-blue in the sky's fill; the words stand on the left leaf's
# upper boards (dark enough for 4.5:1); no separate floating battens
x0w_, x1w_ = NX - F.WW / 2, NX + F.WW / 2
for nm_, xa_, xb_, up_ in (('shutL', x0w_ - 0.88, x0w_ - 0.04, False), ('shutR', x1w_ + 0.04, x1w_ + 0.88, True)):
    K.shutter_leaf(nm_, xa_, xb_, FL + 0.02, FL + 2.75, y0, col='#665A6C', amb=('#B4AED4', 0.66), sky=tuple(SKY_DIR), brace_up=up_, style='louvre')   # v4: apartment persiennes, a mid warm grey-mauve
n_slats = 5


# ---------------------------------------------------------------- the neighbour (lit face): sky fill, phone glow, warm rim
# v2 (G4): her near hand grips the rail top, palm down and fingers curled over it (it lay palm-out, a wave); the hand
# target closer to her shoulder so the elbow bends and the arm reads in proportion; the phone's cool light on her cheek
# stronger and the cast shadows ray-cast (the hand and the phone on her face, the nose)
import pfigure as BP3                                  # v3: the proof's figure builder
POSE12 = dict(BP3.POSES['phone'])
POSE12.update(hands=((-0.52, -0.66, 3.10), POSE12['hands'][1]), hpole=((-0.5, 0.4, -2.2), POSE12['hpole'][1]),
              palm=((0.0, 0.0, -1.0), (-1.0, 0.0, 0.0)), curl=((0.85, 0.55), (0.50, 0.45)), spread=(0.15, 0.55))   # v3: the phone hand's fingers open round the phone (no mitten)
HAT = np.array([NX + 0.10, y0 - 0.22, FL])
YAW = 14.0
objs_nb = K.person_lit('phone', POSE12, 'talk', tuple(HAT), YAW, [], tag='nb')        # first pass: find the phone
ph = [o for o in objs_nb if o.name.endswith('_screen')]
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in ph:
    me = o.evaluated_get(dg).to_mesh(); pts += [o.matrix_world @ v.co for v in me.vertices]; o.evaluated_get(dg).to_mesh_clear()
PHONE = np.array(pts).mean(0) if pts else HAT + np.array([0.15, 0.0, 1.55])
for o in objs_nb:
    bpy.data.objects.remove(o)
SKY = HAT + np.array([2.0, -7.0, 2.5])            # the open sky over the street, in front of her (soft, cool)
fwn = np.array([math.sin(math.radians(YAW)), -math.cos(math.radians(YAW)), 0.0])
PH_L = PHONE + fwn * 0.05                         # the phone's screen light, just in front of its lit edge
lamps_nb = [(SKY, '#B8B0D8', 2.3, 6.0, 0.6), (PH_L, '#CFE2FF', 2.4, 0.10, 0.25), (LAMP, '#FFC27A', 1.2, 1.4, 0.3)]
objs_nb = K.person_lit('phone', POSE12, 'talk', tuple(HAT), YAW, lamps_nb, amb=('#4A3E58', 0.30),
                       rim=((-0.25, 0.95, 0.25), '#FFC79A', 0.55), tag='nb', haze=20.0, screen_col='#E2EEFA',
                       part_rim={'hair': (tuple((LAMP - (HAT + np.array([0.0, 0.0, 1.55]))) / np.linalg.norm(LAMP - (HAT + np.array([0.0, 0.0, 1.55])))), '#FFC490', float(os.environ.get('K12HRIM', '2.0')))})
shad12 = K.person_shadows(objs_nb, lamps_nb, radii=[0.8, 0.02, 0.10], skip=('eye', 'white', 'brow', 'mouth', 'inner', 'cheek', 'screen', 'hair'))

# ---------------------------------------------------------------- her voice: a breath off her lips that becomes the words
# v2 (G4): the thread never starts inside the mouth: it begins 34 px in front of her lips (along her facing, on
# screen), a tapered breath from nothing that thickens to the 8 px line within its first quarter, and rises into the
# words over the left shutter
_sc = np.array([x0w_ - 0.46, y0 - 0.05, FL + float(os.environ.get('K12TZ', '2.05'))])     # the left shutter's upper boards (v3: centre of the two lines)
txt_screen = tuple(float(q) for q in cam.px(_sc)[:2])
_r = cam.ray(*txt_screen)
txt_loc = cam.pos + _r * ((y0 - 0.6 - cam.pos[1]) / _r[1])
em_px = 66.0
# v3: two lines ("Running" / "late."), centred on the left shutter: the one-line box (410 px) filled the leaf and the
# 2 s drift carried it out of title-safe on the move's first frames; the two-line box (about 250 px) stays inside the
# leaf and title-safe on every frame
_mc = D.mat_emit('cream', A.PAL['cream'], 1.0)
t1, em_m = B.text_aligned('words1', 'Running', cam, txt_loc + cam.up * D.em_for(cam, txt_loc, em_px) * 0.62, em_px, _mc)
t2, _ = B.text_aligned('words2', 'late.', cam, txt_loc - cam.up * D.em_for(cam, txt_loc, em_px) * 0.62, em_px, _mc)
tob = t1
TXT = [t1, t2]
hp = [o for o in objs_nb if o.name.endswith('_inner')]
mouth = PHONE + np.array([-0.02, -0.10, -0.04])
if hp:
    me = hp[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mouth = np.array([hp[0].matrix_world @ v.co for v in me.vertices]).mean(0)
    hp[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
# v3 (review-proof-v2 KF12 fix 4): the breath leaves from in front of her lips: it starts 14 px clear of them, runs
# 50 px horizontally away from her face (toward the words' side) before it rises, built in screen space at her lips'
# depth and eased in depth to the words' plane
m_px = np.array(cam.px(mouth)[:2])
z_m = float(cam.cam(mouth)[2]); z_t = float(cam.cam(txt_loc)[2])
end = txt_loc + cam.right * em_m * 0.9 - cam.up * em_m * 1.55
e_px = np.array(cam.px(end)[:2])
# v4.1 (review-proof-v4 KF12 fix 1/2, item 3: "a cigarette in her mouth"; "a straight diagonal, no sound wave"): the
# path starts VOICE_GAP px clear of her lips (84 px: clear of her cheek's outline too, not only of the lips; a token is born with a 13 px tail),
# leaves level and dips a little, then sweeps up in one gentle arc into the words (a thrown-voice curve: the chord's
# sag is measured, ARC_SAG); no small wave (tokens 60 px apart cannot draw a 26 px wave: it read as nothing)
VOICE_GAP = float(os.environ.get('K12GAP', '84'))
S0 = m_px + np.array([-VOICE_GAP, 4.0])
S1 = S0 + np.array([-230.0, 46.0])
S2 = e_px + np.array([70.0, 250.0])
tt_ = np.linspace(0, 1, 120)[:, None]
pa = ((1 - tt_) ** 3) * S0 + 3 * ((1 - tt_) ** 2) * tt_ * S1 + 3 * (1 - tt_) * tt_ ** 2 * S2 + tt_ ** 3 * e_px
_ch = e_px - S0; _chn = np.array([-_ch[1], _ch[0]]) / np.linalg.norm(_ch)
ARC_SAG = dict(chord_px=round(float(np.linalg.norm(_ch)), 1), sag_px=round(float(np.abs((pa - S0) @ _chn).max()), 1))
ARC_SAG['sag_ratio'] = round(ARC_SAG['sag_px'] / ARC_SAG['chord_px'], 3)
# v4 (review-proof-v3 KF12 fix 1: "a laser beam from her mouth"): her voice leaves as a gentle wave over its first 80 px
# (sound: 3 swings of 6 px, dying out), then straightens into the rise; resampled evenly along its screen length
_d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pa, axis=0).T))])
_su = np.linspace(0, _d[-1], 140)
pa = np.stack([np.interp(_su, _d, pa[:, 0]), np.interp(_su, _d, pa[:, 1])], 1)
_tg = np.gradient(pa, axis=0); _tg /= np.linalg.norm(_tg, axis=1, keepdims=True)
_nr = np.stack([-_tg[:, 1], _tg[:, 0]], 1)
_wv = 0.0 * _su                                     # v4.1: the small wave dropped (the arc carries the voice)
pa = pa + _nr * _wv[:, None]
zz = z_m + (z_t - z_m) * np.clip((_su - 50.0) / (_su[-1] - 50.0), 0, 1) ** 1.5
path = np.array([cam.pos + cam.ray(float(u), float(v)) * (z / float(cam.ray(float(u), float(v)) @ cam.fwd)) for (u, v), z in zip(pa, zz)])
start = path[0]
# v4 (one token language, proof.md): her words are tokens, KF02's streaks: born small and faint just off her lips (size
# from 30 % over the first 10 % of the path, fade-in over 8 % of a token's time), riding the wave out and the rise up,
# about 60 px apart, gone before the words (0.84-0.97); no continuous line
tok12, _ = K.token_system('voice_tokens', [path], [16], co, cam.fpx, K.mat_token('tok12', A.PAL['honey_hi'], strength=6.0, haze_scale=20.0),
                          spx=[3.3], lpx=[42.0], spd=[0.15], br=[1.0], fade=(0.86, 0.98), t0=KEY_T - F_KEY / K.FPS, warp=[1.0], even=[True],
                          fin=0.08, gin=0.10)
D.bloom(threshold=0.95, size=6, glare='BLOOM', strength=0.4)
VOICE_START_PX = float(np.linalg.norm(np.array(cam.px(start)[:2]) - m_px))


def token_lip_clear():
    """v4.1 (item 3): on every frame, the screen distance from any visible token vertex (envelope w > 0.02) to the
    nearest lip vertex (her 'mouth' and 'inner' parts), with each frame's own camera; and to the face (skin) outline"""
    lips = [o for o in objs_nb if o.type == 'MESH' and o.name.rsplit('_', 1)[-1] in ('mouth', 'inner')]
    skin = [o for o in objs_nb if o.type == 'MESH' and o.name.rsplit('_', 1)[-1] in ('skin', 'nose', 'cheek')]
    LW = np.array([o.matrix_world @ v.co for o in lips for v in o.data.vertices])
    SW = np.array([o.matrix_world @ v.co for o in skin for v in o.data.vertices])
    res = []
    for f in range(1, NF + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        te = tok12.evaluated_get(dg); me = te.to_mesh()
        n = len(me.vertices)
        if n == 0:
            te.to_mesh_clear(); res.append(None); continue
        P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
        Mw = np.array(te.matrix_world); P = P @ Mw[:3, :3].T + Mw[:3, 3]
        w = np.empty(n, np.float32); me.attributes['w'].data.foreach_get('value', w)
        te.to_mesh_clear()
        P = P[w > 0.02]
        c = CAMS[f - 1]
        if len(P) == 0:
            res.append(None); continue
        tu, tv, _ = c.px(P); lu, lv, _ = c.px(LW); su_, sv_, _ = c.px(SW)
        T_ = np.stack([tu, tv], 1); Lp = np.stack([lu, lv], 1); Sp = np.stack([su_, sv_], 1)
        dl = np.sqrt(((T_[:, None, :] - Lp[None, :, :]) ** 2).sum(-1)).min()
        ds = np.sqrt(((T_[:, None, :] - Sp[None, :, :]) ** 2).sum(-1)).min()
        res.append((round(float(dl), 1), round(float(ds), 1)))
    sc.frame_set(F_KEY)
    ok = [r for r in res if r]
    return dict(key_lip_px=res[F_KEY - 1][0] if res[F_KEY - 1] else None, key_face_px=res[F_KEY - 1][1] if res[F_KEY - 1] else None,
                min_lip_px_60=min(r[0] for r in ok), min_face_px_60=min(r[1] for r in ok))


TOK_CLEAR = token_lip_clear()
print('TOKCLEAR', TOK_CLEAR, 'ARC', ARC_SAG)
HEAD_PX = None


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


_hd = [o for o in objs_nb if o.type == 'MESH' and (o.name.endswith('_hair') or o.name.endswith('_skin'))]
_P = np.array([o.matrix_world @ v.co for o in _hd for v in o.data.vertices])
_P = _P[_P[:, 2] > HAT[2] + 1.18]
_hu, _hv, _ = cam.px(_P)
_lp = cam.px(np.array([[LAMP[0] + 0.17 * math.cos(a), LAMP[1] + 0.17 * math.sin(a), LAMP[2] - 0.12] for a in np.linspace(0, 2 * math.pi, 24)]))
_jamb = cam.px(np.array([x1w, y0 + 0.0, LAMP[2]]))
info = dict(token_clear=TOK_CLEAR, voice_arc=ARC_SAG, head_px=round(float(_hv.max() - _hv.min()), 1), lamp_clear_of_jamb_px=round(float(_jamb[0] - _lp[0].max()), 1), build_s=round(time.time() - t0, 1), spp=spp, text_em_px=round(float(D.em_px(cam, txt_loc, em_m)), 1), text_box=bbox_of(TXT, cam),
            phone_px=[round(float(v), 1) for v in cam.px(PHONE)[:2]], voice_start_px=round(VOICE_START_PX, 1), shadows=shad12, slats=n_slats)
print('INFO', info)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    TEST = os.environ.get('PTEST')                      # v3: test renders go to /tmp/pf, never over the deliverable
    out = f'{OUT}/P_KF12.png' if (pct == 100 and not TEST) else f'/tmp/pf/P_KF12_{pct}{TEST or ""}.png'
    info['render'] = D.render(out)
    print('RENDER', info['render'])
    if pct == 100 and not TEST:
        K.views(out)
        K.log(f'{OUT}/timings.json', {'P_KF12': info})
        K.save_blend(f'{K.PROOF}/P_KF12.blend')
elif MODE == 'typecrop':
    import ptype
    fr = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    ptype.run_crops('kf12', sc, CAMS, TXT, txt_loc, em_m, bbox_of, frames=fr)
