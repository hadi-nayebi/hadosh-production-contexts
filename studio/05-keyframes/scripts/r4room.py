"""Round 4 window-room key frames (05-keyframes): KF01, KF11-KF14, KF34, KF35 in the locked look.
usage: MESA_SHADER_CACHE_DISABLE=true KF=<id> python3.13 r4room.py [pct] [spp]
The proof's room kit (P_KF01 and P_KF12: the baked facade, louvred shutters, lamp-lit rooms, people lit by their
motivated lamps with ray-cast shadows, laptop/phone light, tokens off the screen) generalised to four rooms of her
block: R1 her room (x 0, floor 19.75), R2 the neighbour's French balcony (x -4.5), R3 room B (x -9.0), and the
family's kitchen one floor below her (x 0, floor 16.63). Each frame opens only the windows it sees (pfacade.OPEN)."""
import os
import sys
import math
import time
import numpy as np
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r4lib as R   # noqa: E402
import pfacade as F   # noqa: E402
import pfigure as PF  # noqa: E402

K, D, L, A, B, G = R.K, R.D, R.L, R.A, R.B, R.G
ID = int(os.environ['KF'])
args = [a for a in sys.argv[1:] if not a.startswith('--')]
PCT = int(args[0]) if args else 100
SPP = int(args[1]) if len(args) > 1 else 32
k = R.keys4.BY_ID[ID]
T0 = time.time()
Y0 = F.Y0
FL6, FL5 = F.FLV[6], F.FLV[5]
info = dict(id=ID, t=k['t'], line=k['line'], fam='room', spp=SPP)
sc, cam, co = R.setup(k, spp=SPP, pct=PCT, haze_D=2200.0, clip=(0.05, 3.0e4))
R.palette('dusk')
info['_cam'] = cam

# ------------------------------------------------------------------ which windows are open (and lit) in this frame
ROOMS = {
    1: [('R1', 0)], 11: [('R1', 0), ('R2', 0)], 12: [('R2', 0), ('R1', 0)], 13: [('R3', 0), ('R2', 0)], 14: [('R3', 0)],
    34: [('FAM', 0), ('R1', 0)], 35: [('R1', 0)]}[ID]
WIN = dict(R1=(5, 6), R2=(4, 6), R3=(3, 6), FAM=(5, 5))
for (rk, _) in ROOMS:
    F.OPEN[WIN[rk]] = rk.lower()
F.load_baked(K.BAKE + '/blocks_baked.blend', haze={'blk_core': 20.0, 'blk_rest': 20.0}, tint={'blk_core': (0.84, 0.86, 1.0, 1.0), 'blk_rest': (0.84, 0.86, 1.0, 1.0)},
              soften={'blk_core': 0.7, 'blk_rest': 0.7}, skin=dict(mid_fade=(2.0, 8.0)))
Mtmp = F.painted_mats()
objs, recs = F.build_block(lambda n: Mtmp[n])
for ob in objs.values():
    bpy.data.objects.remove(ob)
F.windows_mesh(recs)
mrail = K.mat_lamplit('brail', 'flat', dict(c='#6A6280'), [], amb=('#9A94C0', 0.55), rim=((0.35, -0.9, 0.5), '#D0CCF0', 0.45), ao=0.0, haze=20.0)
F.balconies(A.mat_prelit('bslab', const='#5E5268', haze_scale=20), mrail)


def wx(rk):
    return F.AX[WIN[rk][0]]


def wfl(rk):
    return F.FLV[WIN[rk][1]]


def room_box(name, xc, w, depth, z0, z1, lamps, amb):
    """P_KF01's room: walls, floor and ceiling pre-lit by the room's lamps (inverse-square, a shade that sends little
    light up), 16 x 16 per face so the falloff is smooth"""
    RV, RF, RC = [], [], []
    xa, xb = xc - w / 2, xc + w / 2
    faces = [(np.array([0, -1.0, 0]), [(xa, Y0 + depth, z0), (xb, Y0 + depth, z0), (xb, Y0 + depth, z1), (xa, Y0 + depth, z1)]),
             (np.array([0, 0, 1.0]), [(xa, Y0 + 0.28, z0), (xb, Y0 + 0.28, z0), (xb, Y0 + depth, z0), (xa, Y0 + depth, z0)]),
             (np.array([0, 0, -1.0]), [(xa, Y0 + depth, z1), (xb, Y0 + depth, z1), (xb, Y0 + 0.28, z1), (xa, Y0 + 0.28, z1)]),
             (np.array([1.0, 0, 0]), [(xa, Y0 + 0.28, z0), (xa, Y0 + depth, z0), (xa, Y0 + depth, z1), (xa, Y0 + 0.28, z1)]),
             (np.array([-1.0, 0, 0]), [(xb, Y0 + depth, z0), (xb, Y0 + 0.28, z0), (xb, Y0 + 0.28, z1), (xb, Y0 + depth, z1)])]
    for (n, P) in faces:
        P = np.array(P, float); a, b_, c4 = P[0], P[1], P[3]
        base = len(RV)
        nn = 16
        for j in range(nn + 1):
            for i in range(nn + 1):
                p = a + (b_ - a) * i / nn + (c4 - a) * j / nn
                c = amb.copy()
                for (lp, lc, kk, r) in lamps:
                    v = lp - p; dd = np.linalg.norm(v)
                    up_k = min(1.0, max(0.30, 1.0 - (p[2] - lp[2] - 0.05) / 0.5))
                    c = c + lc * kk * max(0.0, float(n @ (v / dd))) / (1 + (dd / r) ** 2) * up_k
                RV.append(p); RC.append(c)
        for j in range(nn):
            for i in range(nn):
                q = base + j * (nn + 1) + i
                RF.append([q, q + 1, q + nn + 2, q + nn + 1])
    return D.mesh(name, np.array(RV), RF, mat=A.mat_prelit(name + '_m', haze_scale=20), pattrs={'col': np.array(RC, np.float32)})


def lit(name, c, LR, k_amb=0.30):
    return K.mat_lamplit(name, 'flat', dict(c=c), LR, amb=('#5E4E60', k_amb), ao=0.0, haze=20.0)


def lamp_on_table(name, at, LR):
    """a table lamp: base, arm, an open warm shade with its bound rim"""
    B.box(name + '_base', (at[0], at[1], at[2] - 1.18 + 0.82), (0.16, 0.16, 0.03), mat=lit(name + 'lb', '#3A3A44', LR))
    B.tube(name + '_arm', np.array([[at[0], at[1], at[2] - 0.36], at + np.array([0, 0, -0.02])]), 0.012, lit(name + 'la', '#3A3A44', LR), seg=6)
    B.lathe(name + '_shade', [(0.13, 0), (0.05, 0.13)], at[0], at[1], seg=18, mat=A.mat_glow(name + 'sh', '#FFDCA0', strength=0.80, haze=False), z0=at[2] - 0.05)


def standard_lamp(name, at, LR):
    B.tube(name + '_pole', np.array([[at[0], at[1], at[2] - 1.6], at + np.array([0, 0, -0.1])]), 0.015, lit(name + 'p', '#2E2A30', LR), seg=8)
    B.lathe(name + '_shade', [(0.24, 0), (0.15, 0.30)], at[0], at[1], seg=22, mat=A.mat_glow(name + 'sh', '#FFD69A', strength=0.85, haze=False), z0=at[2] - 0.18)


def shelf_books(name, x0, x1, y, z, LR, n=None):
    B.box(name, ((x0 + x1) / 2, y, z - 0.02), (x1 - x0, 0.26, 0.03), mat=lit(name + 'b', '#5A3E30', LR))
    cols = ['#7A4A44', '#4E5E7A', '#8A7A4E', '#5E7A5E', '#6E4E6E', '#9A6A4A']
    x = x0 + 0.02
    i = 0
    while x < x1 - 0.06:
        w = 0.03 + 0.025 * L.h(x, z, 1.0)
        hgt = 0.20 + 0.08 * L.h(x, z, 2.0)
        B.box(name + 'bk', (x + w / 2, y, z + hgt / 2), (w, 0.20, hgt), mat=lit(name + 'c%d' % (i % 6), cols[i % 6], LR))
        x += w + 0.004; i += 1


def spill_window(rk, k_=0.14):
    x = wx(rk); f = wfl(rk)
    sill = f + (0.0 if F.FRENCH.get(WIN[rk]) else F.SILL)
    head = f + (2.75 if F.FRENCH.get(WIN[rk]) else F.SILL + F.WH)
    K.spill('spill_' + rk, Y0 - 0.135, (x - F.WW / 2, x + F.WW / 2, sill, head), (x - 3.2, x + 3.2, f - 0.6, f + 4.2), '#FFB06A', k_, fall=0.45)
    return sill, head


def shutters(rk):
    x = wx(rk); f = wfl(rk)
    sill = f + (0.0 if F.FRENCH.get(WIN[rk]) else F.SILL)
    head = f + (2.75 if F.FRENCH.get(WIN[rk]) else F.SILL + F.WH)
    SKYD = (0.25, -0.9, 0.45)
    for side in (-1, 1):
        xa_, xb_ = sorted((x + side * (F.WW / 2 + 0.18), x + side * (F.WW / 2 + 0.18 + 0.62)))
        K.shutter_leaf('shut_%s%s' % (rk, 'LR'[side > 0]), xa_, xb_, sill - 0.02, head + 0.02, Y0, col='#8A7A84', amb=('#B8B0D2', 0.78), sky=SKYD,
                       lamps=[(np.array([x + side * 0.3, Y0 - 0.8, head - 0.6]), '#FFB27A', 0.18, 1.2, 0.5)], style='louvre')


def person(key, pose, expr, at, yaw, lamps, rim=None, part_rim=None, shadows=True):
    ob = K.person_lit(key, pose, expr, tuple(at), yaw, lamps, amb=('#5E4E60', 0.26), rim=rim or ((-0.48, 0.86, 0.3), '#FFC79A', 0.34),
                      tag=key + str(ID), haze=20.0, screen_col='#E6F0FA', part_rim=part_rim)
    if shadows:
        K.person_shadows(ob, lamps, radii=([0.12, 0.05, 0.10, 0.10, 0.10])[:len(lamps)], skip=('eye', 'white', 'brow', 'mouth', 'inner', 'cheek', 'screen', 'hair'))
    return ob


def part_centre(objs_, suffix):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    P = []
    for o in objs_:
        if o.name.split('.')[0].endswith(suffix):
            me = o.evaluated_get(dg).to_mesh()
            P += [o.matrix_world @ v.co for v in me.vertices]
            o.evaluated_get(dg).to_mesh_clear()
    return np.array(P).mean(0) if P else None


def lit_set(rk, people, lamp, extra_lamps=(), depth=4.2, wall='#2E2230', props=()):
    """one room: walls lit by its lamp (and screens), its people, its window spill and shutters"""
    x = wx(rk); f = wfl(rk)
    lamps_room = [(lamp, D.lin3('#FFC27A'), 0.55, 1.1)] + [(p, D.lin3(c), kk, r) for (p, c, kk, r) in extra_lamps]
    room_box('room_' + rk, x, 4.3, depth, f, f + 2.95 if rk != 'R1' else f + 3.35, lamps_room, D.lin3(wall))
    spill_window(rk)
    shutters(rk)


CREAM = R.cream()
TEXTS = []
TOK = []


def opening_box(rk, top_share=0.6, pad=14):
    """the part of the room seen through the opening, on screen: the outer face's and the inner reveal's corners
    intersected; the words go in its upper top_share"""
    x = wx(rk); f = wfl(rk)
    sill = f + (0.0 if F.FRENCH.get(WIN[rk]) else F.SILL)
    head = f + (2.75 if F.FRENCH.get(WIN[rk]) else F.SILL + F.WH)
    boxes = []
    for yy in (Y0, Y0 + F.RD):
        P = np.array([(x - F.WW / 2, yy, sill), (x + F.WW / 2, yy, sill), (x + F.WW / 2, yy, head), (x - F.WW / 2, yy, head)])
        u, v, _ = cam.px(P)
        boxes.append((u.min(), v.min(), u.max(), v.max()))
    u0 = max(b[0] for b in boxes) + pad; u1 = min(b[2] for b in boxes) - pad
    v0 = max(b[1] for b in boxes) + pad; v1 = min(b[3] for b in boxes) - pad
    return (max(100.0, u0), max(60.0, v0), min(1820.0, u1), min(1020.0, v0 + (v1 - v0) * top_share))


def words(lines, region, depth_in, em_px=68.0, Lm=None, s=4.0, font='lora'):
    """lines of must-read words over the room's dim back wall: placed by the probe inside the opening's region, at a
    depth inside the room; returns the objects and the block's bottom-centre (for the tokens to reach)"""
    r = cam.ray((region[0] + region[2]) / 2, (region[1] + region[3]) / 2)
    dz = float(cam.cam(cam.pos + r * ((Y0 + depth_in - cam.pos[1]) / r[1]))[2])
    body = '\n'.join(lines)
    ob, loc, em_m, pl = R.place_text('words', lines[0], cam, region, dz, em_px, CREAM, Lmap=Lm, scale=s)
    bb0 = B.text_bbox(cam, ob)
    obs = [(ob, loc, em_m, lines[0])]
    for i, ln in enumerate(lines[1:], 1):
        l2 = loc - cam.up * em_m * 1.24 * i
        o2, e2 = B.text_aligned('words%d' % i, ln, cam, l2, em_px, CREAM)
        obs.append((o2, l2, e2, ln))
    bpy.context.view_layer.update()
    bb = [min(B.text_bbox(cam, o[0])[0] for o in obs), bb0[1], max(B.text_bbox(cam, o[0])[2] for o in obs), max(B.text_bbox(cam, o[0])[3] for o in obs)]
    info['place'] = pl
    TEXTS.extend(obs)
    bottom = loc - cam.up * em_m * (1.24 * (len(lines) - 1) + 1.1)
    return bb, bottom, em_m


def voice_path(src, dst, n=100, sag=0.18, lead=(0.0, 0.0, 0.10)):
    src = np.asarray(src, float) + np.array(lead); dst = np.asarray(dst, float)
    mid = (src + dst) / 2 + np.array([0, 0, -sag * np.linalg.norm(dst - src)])
    return K.bezier_pts(src, src + (mid - src) * 0.8, dst + (mid - dst) * 0.5 + np.array([0, 0, 0.12]), dst, n)


def toks(name, paths, per, spd=0.25, spx=3.0, lpx=38.0):
    K.token_system(name, paths, [per] * len(paths), co, cam.fpx, K.mat_token(name + '_m', A.PAL['honey_hi'], strength=6.0, haze_scale=20.0),
                   spx=[spx] * len(paths), lpx=[lpx] * len(paths), spd=[spd] * len(paths), br=[1.0] * len(paths), fade=(0.86, 0.99),
                   t0=0.0, warp=[1.0] * len(paths), even=[True] * len(paths), fin=0.12, gin=0.18)
    TOK.extend(paths)


def her_at_desk(rk='R1', expr='soft', head=(16, -12, 0), yaw=6.0, xoff=0.30, lamp_side=-1.0):
    """her at her desk facing the window (P_KF01's set): desk, chair, laptop lit, a lamp on a side table behind her"""
    x = wx(rk); f = wfl(rk)
    at = np.array([x + xoff, Y0 + 1.15, f])
    hu = 1.66 / 5.0
    c6, s6 = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    Rz = np.array([[c6, -s6, 0], [s6, c6, 0], [0, 0, 1]])
    q6 = np.array([0, 0.30, 1.0]); q6 /= np.linalg.norm(q6)
    lid = at + Rz @ (np.array([0, -1.95 * hu, 2.55 * hu]) + np.array([0, -0.36 * hu, 0.025 * hu]) + q6 * (PF.LAP_H / 2) * hu)
    ln = Rz @ np.array([0, -q6[2], q6[1]])
    screen = lid - ln * 0.03
    dlamp = at + np.array([lamp_side * 1.0, 1.8, 1.25])
    LR = [(dlamp, '#FFC27A', 1.15, 1.0, 0.35), (screen, '#BCD4FF', 0.35, 0.5, 0.2)]
    fw = np.array([math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0.0])
    desk_c = at + fw * 0.62
    B.box('desk', (desk_c[0], desk_c[1], f + 0.79), (1.0, 0.72, 0.04), rotz=yaw, mat=lit('desk', '#8A5A40', LR))
    K.chair('chair', at - fw * 0.02, yaw, lit('chairw', '#6A4434', LR), lit('chairs', '#7A5048', LR))
    lamp_on_table('dlamp', dlamp, LR)
    B.box('sidetable', (dlamp[0] + 0.15, dlamp[1] - 0.05, f + 0.40), (0.45, 0.45, 0.80), mat=lit('sidetable', '#6A4636', LR))
    shelf_books('shelf', x - 1.9, x - 0.7, Y0 + 4.05, f + 1.55, LR)
    K.picture('print', np.array([x + 1.0, Y0 + 4.17, f + 1.7]), '-y', 0.46, 0.36, lit('print', '#6E5A50', LR), 0.9)
    pose = dict(PF.POSES['typing'], head=head)
    pose.update(hands=((-0.36, -1.62, 2.66), (0.60, -1.70, 2.72)), curl=((0.55, 0.30), (0.20, 0.30)), spread=(1.15, 1.35))
    lamps_her = [(screen, '#AEC6F4', 4.0, 0.40, 0.20), (dlamp, '#FFC27A', 1.15, 0.9, 0.35)]
    ob = person('her', pose, expr, at, yaw, lamps_her)
    for o in ob:
        if o.name.split('.')[0].endswith('_prop'):
            o.data.materials.clear()
            o.data.materials.append(K.mat_lamplit('lid', 'flat', dict(c='#AEB0C2'), [], amb=('#8C88A6', 0.62), rim=((0.0, -1.0, 0.5), '#E2E8FF', 0.30), ao=0.0, haze=20.0))
    lid_u = Rz @ np.array([1.0, 0, 0]); lid_v = Rz @ q6
    gc = lid + ln * (-0.012)
    GV = [gc + lid_u * su * (PF.LAP_W / 2 + 0.005) * hu + lid_v * sv * (PF.LAP_H / 2 + 0.006) * hu for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    D.mesh('bezel_glow', np.array(GV), [[0, 1, 2, 3]], mat=A.mat_glow('bezel', '#B8D0F4', strength=0.9, haze=False))
    lid_top = lid + lid_v * (PF.LAP_H / 2) * hu + np.array([0, 0, 0.03])
    return dict(at=at, screen=screen, lid_top=lid_top, lamp=dlamp, LR=LR)


def nb_at_rail(expr='talk', lamp_k=1.2):
    """the neighbour at her balcony rail on the phone (P_KF12's set), her standard lamp behind her"""
    NX = wx('R2'); f = wfl('R2')
    lamp = np.array([NX + 0.30, Y0 + 0.60, f + 1.62])
    pose = dict(PF.POSES['phone'])
    pose.update(hands=((-0.52, -0.66, 3.10), pose['hands'][1]), hpole=((-0.5, 0.4, -2.2), pose['hpole'][1]),
                palm=((0.0, 0.0, -1.0), (-1.0, 0.0, 0.0)), curl=((0.85, 0.55), (0.50, 0.45)), spread=(0.15, 0.55))
    hat = np.array([NX + 0.10, Y0 - 0.22, f])
    yaw = 14.0
    sky = hat + np.array([2.0, -7.0, 2.5])
    phone = hat + np.array([0.17, -0.02, 1.52])
    lamps_nb = [(sky, '#B8B0D8', 2.3, 6.0, 0.6), (phone, '#CFE2FF', 2.4, 0.10, 0.25), (lamp, '#FFC27A', lamp_k, 1.4, 0.3)]
    ob = person('phone', pose, expr, hat, yaw, lamps_nb, rim=((-0.25, 0.95, 0.25), '#FFC79A', 0.55),
                part_rim={'hair': (tuple((lamp - (hat + np.array([0, 0, 1.55]))) / np.linalg.norm(lamp - (hat + np.array([0, 0, 1.55])))), '#FFC490', 2.0)})
    LR = [(lamp, '#FFC27A', 1.2, 1.4, 0.4)]
    standard_lamp('stdlamp', lamp, LR)
    B.box('wardrobe', (NX - 1.2, Y0 + 3.6, f + 1.0), (1.0, 0.55, 2.0), mat=lit('wardrobe', '#4A3028', LR))
    shelf_books('nbshelf', NX - 1.6, NX - 0.8, Y0 + 3.9, f + 2.05, LR)
    mouth = part_centre(ob, '_inner')
    return dict(lamp=lamp, phone=phone, mouth=mouth if mouth is not None else phone + np.array([-0.05, -0.05, 0.02]), at=hat)


# ================================================================================ the frames
def kf01():
    """one person types one question at her window"""
    S = her_at_desk(expr='soft', xoff=-0.25)
    lit_set('R1', [], S['lamp'], extra_lamps=[(S['screen'], '#BFD4F2', 0.10, 0.6)])
    # R4: at 0.8 s her question is still being typed: it leaves the screen as tokens rising through the opening toward
    # the sky (the words are read once they are out over the city, KF02); at this lens the opening is about 300 px wide,
    # too narrow for "hamburger" at a 63 px em
    box = opening_box('R1', 1.0)
    top = cam.pos + cam.ray(box[0] + (box[2] - box[0]) * 0.30, box[1] - 30) * (float(cam.cam(S['lid_top'])[2]) * 1.0 / float(cam.ray(box[0] + (box[2] - box[0]) * 0.30, box[1] - 30) @ cam.fwd))
    out = top + np.array([-0.6, -3.0, 2.2])
    toks('her_tokens', [K.bezier_pts(S['lid_top'], S['lid_top'] + np.array([0, 0, 0.45]), top + np.array([0, 0.3, -0.4]), out, 90)], 12)


def kf11():
    """her question comes back answered: tokens come in from the sky and form the answer over her laptop"""
    S = her_at_desk(expr='smile', head=(16, 8, 0), xoff=-0.45)
    lit_set('R1', [], S['lamp'], extra_lamps=[(S['screen'], '#BFD4F2', 0.10, 0.6)])
    N = nb_at_rail(expr='talk', lamp_k=1.0)
    lit_set('R2', [], N['lamp'])
    Lm, s = R.probe(cam)
    bb, bottom, em_m = words(['Quay Diner', '400 m'], opening_box('R1'), 1.8, em_px=68.0, Lm=Lm, s=s)
    top = bottom + cam.up * em_m * 3.0
    inn = top + np.array([0.6, -4.0, 2.4])
    toks('answer', [K.bezier_pts(inn, inn + np.array([0, 1.5, -0.3]), bottom + np.array([0.4, -0.4, 0.4]), bottom + np.array([0.0, 0.0, 0.05]), 90)], 10, spd=0.22)


def kf12():
    """a voice becomes text: the neighbour on the phone at her rail; her voice leaves as tokens that become words"""
    N = nb_at_rail()
    lit_set('R2', [], N['lamp'])
    S = her_at_desk(expr='soft', xoff=-0.45)
    lit_set('R1', [], S['lamp'], extra_lamps=[(S['screen'], '#BFD4F2', 0.10, 0.6)])
    # her rail (P_KF12's round handrail and balusters) is the facade kit's; kept
    Lm, s = R.probe(cam)
    bb, bottom, em_m = words(['Running', 'late.'], opening_box('R2', 0.7), 1.8, em_px=66.0, Lm=Lm, s=s)
    m = N['mouth'] + np.array([-0.16, -0.06, 0.0])
    toks('voice', [voice_path(m, bottom + cam.right * em_m * 0.6, sag=0.10, lead=(0, 0, 0))], 16, spd=0.20)


def roomB(expr_lease='focused', old_pose='sit_tablet', old_expr='soft'):
    x = wx('R3'); f = wfl('R3')
    lamp = np.array([x - 1.2, Y0 + 2.4, f + 1.55])
    LR = [(lamp, '#FFC27A', 1.15, 1.2, 0.35)]
    # the young man at his desk facing the window (left of the opening's centre), laptop lit
    at = np.array([x - 0.15, Y0 + 1.45, f]); yaw = -4.0
    fw = np.array([math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0.0])
    hu = 1.80 / 5.2
    screen = at + fw * 0.70 + np.array([0, 0, 1.05])
    desk_c = at + fw * 0.62
    B.box('deskB', (desk_c[0], desk_c[1], f + 0.79), (1.1, 0.72, 0.04), rotz=yaw, mat=lit('deskB', '#7A5038', LR))
    K.chair('chairB', at - fw * 0.02, yaw, lit('chBw', '#5A3A30', LR), lit('chBs', '#6A4A44', LR))
    lamps_l = [(screen, '#AEC6F4', 3.2, 0.40, 0.20), (lamp, '#FFC27A', 1.1, 1.0, 0.35)]
    obL = person('lease', dict(PF.POSES['typing'], head=(10, -10, 0)), expr_lease, at, yaw, lamps_l)
    for o in obL:
        if o.name.split('.')[0].endswith('_prop'):
            o.data.materials.clear()
            o.data.materials.append(K.mat_lamplit('lidB', 'flat', dict(c='#9EA2B6'), [], amb=('#8C88A6', 0.62), rim=((0.0, -1.0, 0.5), '#E2E8FF', 0.30), ao=0.0, haze=20.0))
    # his grandfather in the armchair by the window (right of centre), in the window's light
    atO = np.array([x - 1.05, Y0 + 0.95, f]); yawO = -25.0
    sky = atO + np.array([1.0, -6.0, 2.5])
    lamps_o = [(sky, '#B8B0D8', 1.8, 6.0, 0.6), (lamp, '#FFC27A', 0.9, 1.2, 0.35)]
    B.box('armchair', (atO[0], atO[1] + 0.15, f + 0.25), (0.8, 0.8, 0.5), rotz=yawO, mat=lit('arm', '#7A4E4A', LR))
    B.box('armback', (atO[0] + 0.1, atO[1] + 0.5, f + 0.65), (0.8, 0.2, 0.9), rotz=yawO, mat=lit('armb', '#6E4642', LR))
    pose = PF.POSES[old_pose] if isinstance(old_pose, str) else old_pose
    obO = person('older', pose, old_expr, atO, yawO, lamps_o)
    room_box('room_R3', x, 4.3, 4.2, f, f + 2.95, [(lamp, D.lin3('#FFC27A'), 0.55, 1.1), (screen, D.lin3('#BFD4F2'), 0.10, 0.6)], D.lin3('#2E2230'))
    shelf_books('shelfB', x - 1.8, x - 0.6, Y0 + 4.05, f + 1.6, LR)
    K.picture('printB', np.array([x + 1.0, Y0 + 4.17, f + 1.75]), '-y', 0.40, 0.30, lit('printB', '#6E5A50', LR), 0.8)
    lamp_on_table('lampB', lamp, LR)
    spill_window('R3'); shutters('R3')
    card = part_centre(obO, '_paper')
    if card is None:
        card = part_centre(obO, '_screen')
    return dict(screen=screen, at=at, atO=atO, card=card if card is not None else atO + np.array([0.05, -0.35, 1.0]))


def kf13():
    """a long document becomes a summary: the lease's pages leave his laptop as tokens and condense into two lines"""
    S = roomB()
    N = nb_at_rail(expr='talk', lamp_k=0.9)
    lit_set('R2', [], N['lamp'])
    Lm, s = R.probe(cam)
    bb, bottom, em_m = words(['12-month', 'lease,', "60 days'", 'notice'], opening_box('R3', 0.8), 2.0, em_px=64.0, Lm=Lm, s=s)
    src = S['screen'] + np.array([0, 0, 0.18])
    paths = [voice_path(src + np.array([dx, 0, 0]), bottom + cam.right * em_m * dx * 4 + cam.up * em_m * 0.2, sag=-0.15, lead=(0, 0, 0.05)) for dx in (-0.12, 0.0, 0.12)]
    toks('pages', paths, 12, spd=0.20)


def kf14():
    """words written in one language are read in another: the card's Spanish lifts off and re-forms in English"""
    pose = dict(PF.POSES['sit_tablet'], head=(0, -6, 0), hands=((-0.30, -1.05, 3.25), (0.30, -1.05, 3.25)))
    S = roomB(old_pose=pose, old_expr='smile')
    Lm, s = R.probe(cam)
    bb, bottom, em_m = words(['I arrive', 'on', 'Tuesday.'], opening_box('R3', 0.75), 1.6, em_px=64.0, Lm=Lm, s=s)
    card = S['card']
    sp_loc = card + np.array([0.0, -0.05, 0.42])
    ob, em_s = B.text_aligned('spanish', 'Llego el martes.', cam, sp_loc, 50.0, CREAM)
    TEXTS.append((ob, sp_loc, em_s, 'Llego el martes. (recognition)'))
    toks('cross', [voice_path(sp_loc + cam.up * em_s * 0.9, bottom, sag=-0.12, lead=(0, 0, 0.02))], 10, spd=0.22)


def kf34():
    """how to use it and how to live through it: the family at their table; the boy's phone, the bus"""
    x = 0.0; f = FL5
    pend = np.array([x - 0.7, Y0 + 1.75, f + 1.95])
    LR = [(pend, '#FFC27A', 1.3, 1.2, 0.4)]
    room_box('room_fam', x, 4.3, 4.2, f, f + 2.95, [(pend, D.lin3('#FFC27A'), 0.75, 1.2)], D.lin3('#33262E'))
    B.box('table', (x - 0.7, Y0 + 1.75, f + 0.75), (1.1, 0.8, 0.04), mat=lit('table', '#8A5E44', LR))
    for sx in (-0.5, 0.5):
        for sy in (-0.36, 0.36):
            B.box('tleg', (x - 0.7 + sx, Y0 + 1.75 + sy, f + 0.37), (0.05, 0.05, 0.74), mat=lit('tleg', '#4A3028', LR))
    B.tube('cord', np.array([[pend[0], pend[1], f + 2.95], [pend[0], pend[1], f + 2.08]]), 0.006, lit('cord', '#1E1A20', LR), seg=6)
    B.lathe('pendant', [(0.26, 0), (0.08, 0.16)], pend[0], pend[1], seg=22, mat=A.mat_glow('pend', '#FFD69A', strength=0.9, haze=False), z0=f + 1.90)
    lamps_p = [(pend, '#FFC27A', 1.4, 1.0, 0.35), (np.array([x + 1, Y0 - 5, f + 2.5]), '#B8B0D8', 1.2, 6.0, 0.6)]
    son_at = np.array([x - 0.30, Y0 + 1.25, f]); son_yaw = 80.0
    obS = person('son', dict(PF.POSES['sit_phone'], head=(0, -24, 0)), 'focused', son_at, son_yaw, lamps_p)
    K.chair('chS', son_at, son_yaw, lit('chSw', '#5A3A30', LR), lit('chSs', '#6A4A44', LR))
    mom_at = np.array([x - 1.15, Y0 + 1.75, f]); mom_yaw = -100.0
    obM = person('mother', dict(PF.POSES['sit_tablet'], head=(-35, -10, 0)), 'soft', mom_at, mom_yaw, lamps_p)
    K.chair('chM', mom_at, mom_yaw, lit('chMw', '#5A3A30', LR), lit('chMs', '#6A4A44', LR))
    dad_at = np.array([x - 0.55, Y0 + 2.55, f]); dad_yaw = 170.0
    obD = person('father', 'dish', 'smile', dad_at, dad_yaw, lamps_p)
    spill_window('FAM'); shutters('FAM')
    # her own window above stays lit (her lamp), seen at the frame top
    S = her_at_desk(expr='soft')
    lit_set('R1', [], S['lamp'], extra_lamps=[(S['screen'], '#BFD4F2', 0.10, 0.6)])
    dish = part_centre(obD, '_prop')
    if dish is not None:
        for kk in range(4):
            D.mesh('steam%d' % kk, *R.ellipsoid(dish + np.array([0.02 * kk, 0, 0.12 + 0.09 * kk]), np.array([0.05 + 0.02 * kk] * 2 + [0.04 + 0.015 * kk])), mat=R.steam_mat(0.3 + 0.15 * kk), smooth=True)
    phone = part_centre(obS, '_screen')
    Lm, s = R.probe(cam)
    bb, bottom, em_m = words(['Bus 12', 'at 7:40.'], opening_box('FAM'), 2.2, em_px=66.0, Lm=Lm, s=s)
    if phone is not None:
        toks('bus', [voice_path(phone + np.array([0, 0, 0.06]), bottom, sag=-0.10, lead=(0, 0, 0.02))], 9, spd=0.22)


def kf35():
    """back to one person, one question: her face lit by her phone; the word leaves the screen"""
    x = 0.0; f = FL6
    at = np.array([x - 0.35, Y0 + 0.95, f]); yaw = 12.0
    lamp = np.array([x - 1.0, Y0 + 2.6, f + 1.25])
    LR = [(lamp, '#FFC27A', 1.15, 1.0, 0.35)]
    pose = dict(PF.POSES['lookup'], head=(-6, -26, 0))
    phone = at + np.array([0.12, -0.32, 1.30])
    lamps_h = [(phone, '#CFE2FF', 3.0, 0.15, 0.25), (lamp, '#FFC27A', 1.1, 1.0, 0.35), (at + np.array([1, -6, 2.5]), '#B8B0D8', 1.4, 6.0, 0.6)]
    obH = person('her', pose, 'soft', at, yaw, lamps_h)
    ph = part_centre(obH, '_screen')
    room_box('room_R1', x, 4.3, 4.2, f, f + 3.35, [(lamp, D.lin3('#FFC27A'), 0.55, 1.1)], D.lin3('#2E2230'))
    lamp_on_table('dlamp', lamp, LR)
    B.box('sidetable', (lamp[0] + 0.15, lamp[1] - 0.05, f + 0.40), (0.45, 0.45, 0.80), mat=lit('sidetable', '#6A4636', LR))
    shelf_books('shelf', x - 1.9, x - 0.7, Y0 + 4.05, f + 1.55, LR)
    K.picture('print', np.array([x + 1.0, Y0 + 4.17, f + 1.7]), '-y', 0.46, 0.36, lit('print', '#6E5A50', LR), 0.9)
    spill_window('R1'); shutters('R1')
    Lm, s = R.probe(cam)
    bb, bottom, em_m = words(['river'], opening_box('R1'), 1.6, em_px=96.0, Lm=Lm, s=s)
    src = (ph if ph is not None else phone) + np.array([0, 0, 0.05])
    toks('river_t', [voice_path(src, bottom + cam.up * em_m * 0.3, sag=-0.12, lead=(0, 0, 0.02))], 9, spd=0.22)


FRAMES = {1: kf01, 11: kf11, 12: kf12, 13: kf13, 14: kf14, 34: kf34, 35: kf35}
FRAMES[ID]()
if TOK:
    cr = K.streams_crossings(cam, TOK, cut=(0.0, 0.92))
    info['streams'] = dict(n=len(TOK), crossings=len(cr))
D.bloom(threshold=0.95, size=6, glare='BLOOM', strength=0.4)
info['build_s'] = round(time.time() - T0, 1)
R.render(k, info, TEXTS)
