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
AIM = np.array([NX - float(os.environ.get('K12AX', '0.42')), y0 - 0.2, FL + float(os.environ.get('K12AZ', '1.86'))])
off = math.radians(21.0)
KPOS = np.array([AIM[0] + 13.2 * math.sin(off), y0 - 13.2 * math.cos(off), FL + 1.95])
LENS = float(os.environ.get('K12L', '135'))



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
F.load_baked(K.BAKE + '/blocks_baked.blend', haze={'blk_core': 20.0, 'blk_rest': 20.0}, tint={'blk_core': (0.80, 0.62, 0.70, 1.0), 'blk_rest': (0.80, 0.62, 0.70, 1.0)})
Mtmp = F.painted_mats()
objs, recs = F.build_block(lambda n: Mtmp[n])
for ob in objs.values():
    bpy.data.objects.remove(ob)
F.windows_mesh(recs)
# v2: the railing a mid value with a sky rim, its balusters 20 % thinner (they caged her in near-black)
mrail = K.mat_lamplit('brail', 'flat', dict(c='#6A6280'), [], amb=('#9A94C0', 0.55), rim=((0.35, -0.9, 0.5), '#D0CCF0', 0.45), ao=0.0, haze=20.0)
for o in F.balconies(A.mat_prelit('bslab', const='#5E5268', haze_scale=20), mrail):
    if o.name.startswith('bbal') or o.name.startswith('bsbal'):
        o.scale = (0.8, 0.8, 1.0)

# ---------------------------------------------------------------- her room: warm, the standard lamp behind her
LAMP = np.array([NX + 0.40, y0 + 1.30, FL + 1.62])     # v2: seen right of her head (it hid behind the jamb)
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
B.lathe('lampshade', [(0.24, 0), (0.15, 0.30)], LAMP[0], LAMP[1], seg=20, mat=A.mat_glow('shade', '#FFD9A0', strength=2.4, haze=False), z0=LAMP[2] - 0.15)
B.box('lampstem', (LAMP[0], LAMP[1], FL + 0.74), (0.03, 0.03, 1.48), mat=lit12('stem', '#3A3040'))
B.box('cupboard', (NX - 1.45, y0 + 3.85, FL + 1.0), (0.9, 0.6, 2.0), mat=lit12('cupboard', '#7A5040'))
B.box('cupdoor', (NX - 1.45 + 0.0, y0 + 3.54, FL + 1.05), (0.02, 0.01, 1.6), mat=lit12('cupdoor', '#4A3028'))
B.box('shelf', (NX - 0.3, y0 + 4.08, FL + 1.85), (1.2, 0.22, 0.03), mat=lit12('shelf', '#7A5040'))
for i in range(9):
    hb = 0.18 + 0.07 * L.h(i, 4.2)
    col = ['#9A5A44', '#4E6A8A', '#A88A4A', '#7A4A5E', '#5E7E5A'][i % 5]
    xb = NX - 0.75 + i * 0.10
    B.box('book', (xb, y0 + 4.06, FL + 1.87 + hb / 2), (0.08, 0.16, hb), mat=lit12('bk%d' % i, col))
    B.box('spine', (xb, y0 + 3.975, FL + 1.87 + hb * 0.55), (0.082, 0.004, 0.025), mat=lit12('sp%d' % i, '#EAD8B2'))
_rq = cam.ray(1480.0, 250.0)                                     # the picture where the upper back wall is seen
PIC = cam.pos + _rq * ((y0 + 4.17 - cam.pos[1]) / _rq[1])
B.box('picture', tuple(PIC), (0.55, 0.03, 0.42), mat=lit12('pic', '#6E4A3C'))
B.box('picin', tuple(PIC + np.array([0, -0.02, 0])), (0.45, 0.02, 0.32), mat=lit12('picin', '#C8A07A'))
B.box('picin2', tuple(PIC + np.array([0.03, -0.04, -0.05])), (0.25, 0.01, 0.14), mat=lit12('picin2', '#6A7E9A'))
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
K.spill('spill', y0 - 0.135, (x0w, x1w, z0w, z1w), (NX - 3.5, NX + 3.0, FL - 0.4, FL + 4.0), '#FFB06A', 0.10, fall=0.40)
# v2: board shutters folded back against the wall each side of the French window (a designed wall, not a plain
# plane): painted slate blue, four boards with faint grooves between them, a batten top and bottom; her words stand
# on the left one (a quiet dark stage, 66 px em fits inside its boards)
SKY_DIR = np.array([0.35, -0.9, 0.35])


def shutter(name, xa, xb, za, zb, yf):
    ms = K.mat_lamplit(name + '_m', 'flat', dict(c='#3C4560'), [], amb=('#9AA0C8', 0.40), rim=(tuple(SKY_DIR), '#C8C8EA', 0.12), ao=0.0, haze=20.0)
    mg = K.mat_lamplit(name + '_g', 'flat', dict(c='#3A4258'), [], amb=('#9AA0C8', 0.40), ao=0.0, haze=20.0)
    mb = K.mat_lamplit(name + '_b', 'flat', dict(c='#525C78'), [], amb=('#9AA0C8', 0.42), rim=(tuple(SKY_DIR), '#C8C8EA', 0.18), ao=0.0, haze=20.0)
    B.box(name + '_board', ((xa + xb) / 2, yf - 0.02, (za + zb) / 2), (xb - xa, 0.03, zb - za), mat=ms)
    for q in (1, 2, 3):
        xg = xa + (xb - xa) * q / 4
        B.box(name + '_groove', (xg, yf - 0.036, (za + zb) / 2), (0.008, 0.002, zb - za - 0.02), mat=mg)
    for zc in (za + 0.12, zb - 0.12):
        B.box(name + '_batten', ((xa + xb) / 2, yf - 0.045, zc), (xb - xa - 0.04, 0.02, 0.09), mat=mb)
    return 4


x0w_, x1w_ = NX - F.WW / 2, NX + F.WW / 2
n_slats = shutter('shutL', x0w_ - 0.88, x0w_ - 0.04, FL + 0.02, FL + 2.75, y0 - 0.0)
shutter('shutR', x1w_ + 0.04, x1w_ + 0.88, FL + 0.02, FL + 2.75, y0 - 0.0)


# ---------------------------------------------------------------- the neighbour (lit face): sky fill, phone glow, warm rim
# v2 (G4): her near hand grips the rail top, palm down and fingers curled over it (it lay palm-out, a wave); the hand
# target closer to her shoulder so the elbow bends and the arm reads in proportion; the phone's cool light on her cheek
# stronger and the cast shadows ray-cast (the hand and the phone on her face, the nose)
import bpeople3 as BP3
POSE12 = dict(BP3.POSES['phone'])
POSE12.update(hands=((-0.52, -0.66, 3.10), POSE12['hands'][1]), hpole=((-0.5, 0.4, -2.2), POSE12['hpole'][1]),
              palm=((0.0, 0.0, -1.0), (-1.0, 0.0, 0.0)), curl=((0.85, 0.55), (0.95, 0.85)), spread=(0.15, 0.3))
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
                       rim=((-0.25, 0.95, 0.25), '#FFC79A', 0.55), tag='nb', haze=20.0, screen_col='#E2EEFA')
shad12 = K.person_shadows(objs_nb, lamps_nb, radii=[0.8, 0.02, 0.10], skip=('eye', 'white', 'brow', 'mouth', 'inner', 'cheek', 'screen', 'hair'))

# ---------------------------------------------------------------- her voice: a breath off her lips that becomes the words
# v2 (G4): the thread never starts inside the mouth: it begins 34 px in front of her lips (along her facing, on
# screen), a tapered breath from nothing that thickens to the 8 px line within its first quarter, and rises into the
# words over the left shutter
_sc = np.array([x0w_ - 0.46, y0 - 0.05, FL + float(os.environ.get('K12TZ', '2.12'))])     # the left shutter's upper boards
txt_screen = tuple(float(q) for q in cam.px(_sc)[:2])
_r = cam.ray(*txt_screen)
txt_loc = cam.pos + _r * ((y0 - 0.6 - cam.pos[1]) / _r[1])
em_px = 66.0
tob, em_m = B.text_aligned('words', 'Running late.', cam, txt_loc, em_px, D.mat_emit('cream', A.PAL['cream'], 1.0))
hp = [o for o in objs_nb if o.name.endswith('_inner')]
mouth = PHONE + np.array([-0.02, -0.10, -0.04])
if hp:
    me = hp[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mouth = np.array([hp[0].matrix_world @ v.co for v in me.vertices]).mean(0)
    hp[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
# the start: on the ray from her lips forward-left (her facing, turned toward the words), 34 px away on screen
dir0 = fwn * 0.75 - cam.right * 0.6 + np.array([0, 0, 0.15]); dir0 /= np.linalg.norm(dir0)
m_px = np.array(cam.px(mouth)[:2])
step = 0.01
k = 1
while np.linalg.norm(np.array(cam.px(mouth + dir0 * step * k)[:2]) - m_px) < 34.0 and k < 400:
    k += 1
start = mouth + dir0 * step * k
end = txt_loc + cam.right * em_m * 1.6 - cam.up * em_m * 1.0
path = B.bezier(start, start + dir0 * 0.25 + np.array([0, 0, 0.10]), end - cam.up * 0.30 + cam.right * 0.20, end, 80)
tt = np.linspace(0, 1, len(path))
taper = np.clip(tt / 0.22, 0, 1) ** 0.8
th = K.tube_px('voice', path, cam, 8.0, A.mat_thread('voicem', A.PAL['honey_hi'], strength=3.0), taper=np.maximum(taper, 0.05))
D.set_pattr(th, 't', np.repeat(np.clip(tt / 0.30, 0, 1) * 0.75 + 0.25 * np.clip(tt / 0.05, 0, 1), 10))
D.bloom(threshold=0.95, size=6, glare='BLOOM', strength=0.4)
VOICE_START_PX = float(np.linalg.norm(np.array(cam.px(start)[:2]) - m_px))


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
            phone_px=[round(float(v), 1) for v in cam.px(PHONE)[:2]], voice_start_px=round(VOICE_START_PX, 1), shadows=shad12, slats=n_slats)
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
