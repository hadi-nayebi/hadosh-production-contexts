"""Round 4 shared kit (05-keyframes): the locked Afterglow look applied to any key-frame camera.

Read-only use of the proof kit in 04-style/directions/proof/scripts (pkit, pfacade, ptowers, pcloud, pregion, pfigure)
and the direction scripts behind it (dlib, dlayout, dbuild, a_common). The city, her block, ground, river, quays,
trees, lamps and the one cloud are built exactly as the proof's P_KF02 builds them (same rules, same mesh), with the
camera taken from keys4.py. New here (proof assets did not exist): the land beyond the proof's 9 km ground plate (the
coast from dlayout.coast_x, so no straight world edge), the station seen from near (hall bays, boiler house, stacks,
steam, conveyor, transformer yard, feeder pylons), the headland and lighthouse, the 2017 house and its lane, the
harbour's crane, containers and trucks, a generic non-crossing stream builder and the probe-based text placement
(camera and type planned together: the text goes where the frame is dark enough under it).
Every placement comes from a stated rule or the fixed hash; nothing calls a random generator.
"""
import os
import sys
import math
import json
import time
import numpy as np
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
PROOF_S = '/home/claude/q4/wt/studio/04-style/directions/proof/scripts'
for p in (PROOF_S, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import pkit as K            # noqa: E402
import keys4                # noqa: E402

D, L, A, B, G = K.D, K.L, K.A, K.B, K.G
KF_DIR = os.path.dirname(HERE)
THUMBS = KF_DIR + '/thumbs'
MEAS = KF_DIR + '/measure4'
os.makedirs(THUMBS, exist_ok=True)
os.makedirs(MEAS, exist_ok=True)
os.makedirs(KF_DIR + '/frames', exist_ok=True)


def tname(k):
    t = k['t']
    return 'KF%02d_%d%03d.png' % (k['id'], int(t // 60), int(round((t % 60) * 10)))


# ------------------------------------------------------------------------------------------------ palettes (colour script)
# dusk: the proof's act-1 palette (P_KF02); drain: the rewind half way (KF22); night: 2017 (lamps, moonlight, the
# afterglow gone); today: dusk again (Act 4)
PAL_DUSK = dict(zen='#2C3670', hi='#4F5F9C', mid='#8A8CB8', haze_cool='#8488B0')
PAL_NIGHT = dict(zen='#121836', hi='#1E2A55', mid='#33406E', low='#4A4E7C', hor='#62628A', glow='#7A6A88',
                 haze_cool='#343A64', haze_warm='#4E4766',
                 shade=['#272640', '#2C2840', '#252A42', '#2A263C', '#2E2E46'],
                 sunlit=['#4A4C70', '#4E4A6C', '#48506E', '#4C4868', '#525474'],
                 roof='#2E2C46', roof_gable='#2A2640', ground='#17162A', quay='#25233A', water='#2E3058')
PAL_DRAIN = dict(zen='#1E2550', hi='#36417A', mid='#5E6496', low='#8A7C9E', hor='#B0889A', glow='#C89888',
                 haze_cool='#5C6290', haze_warm='#8E7488',
                 shade=['#322E4C', '#38304A', '#30324C', '#363044', '#3C3A54'],
                 sunlit=['#9A7680', '#946C74', '#8C7680', '#946872', '#9C8088'])


def palette(act):
    base = dict(A.PAL)
    if act in ('dusk', 'today'):
        A.PAL.update(PAL_DUSK)
    elif act == 'night':
        A.PAL.update(PAL_NIGHT)
    elif act == 'drain':
        A.PAL.update(PAL_DRAIN)
    A.sky()
    return base


# ------------------------------------------------------------------------------------------------ scene and camera
def setup(k, spp=24, pct=100, haze_D=2200.0, clip=(0.3, 2.0e5)):
    sc = K.scene('R4_KF%02d' % k['id'], spp=spp, glossy=1, transparent=12, pct=pct)
    sc.cycles.min_transparent_bounces = 16
    A.haze_group(D_m=haze_D)                      # the shot's air (cached by name: set before any material)
    cam = D.Cam(np.array(k['pos']), k['bearing'], k['pitch'], k['lens'])
    co = D.camera(cam, clip=clip)
    return sc, cam, co


# ------------------------------------------------------------------------------------------------ the city (P_KF02's rule)
def city(cam, maxd=9000.0, lit_near=0.15, lit_far=0.11, win_maxd=3200.0, quay_skip=True, xmin=-5200.0, emax=2600.0, moved=None, skip_box=None):
    import pfacade as F
    import ptowers as T
    quay = F.quay_blocks()
    qkey = set((round(b['x0'], 2), round(b['y0'], 2)) for b in quay)
    blds = [b for b in L.city(xmin=xmin, emax=emax) if (round(b['x0'], 2), round(b['y0'], 2)) not in qkey]
    cen = np.array([((b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, b['h'] / 2) for b in blds])
    keep = B.frustum_keep(cam, cen, margin=0.15, maxd=maxd)
    blds = [b for b, kk in zip(blds, keep) if kk]
    for (x0s, x1s, y0s, y1s) in (skip_box or []):     # lots that r4lib builds itself (house, station, harbour)
        blds = [b for b in blds if b['x1'] < x0s or b['x0'] > x1s or b['y1'] < y0s or b['y0'] > y1s]
    if blds:
        V, Fc, Kd, I = B.city_arrays(blds)
        FN, FC = B.face_normals(V, Fc)
        S = A.sun_vec()
        pal = np.array([b['pal'] for b in blds])[I]
        shade = np.array([D.lin3(h) for h in A.PAL['shade']])[pal]
        sunl = np.array([D.lin3(h) for h in A.PAL['sunlit']])[pal]
        lam = np.clip((FN @ S - 0.35) / 0.5, 0, 1); lam = lam * lam * (3 - 2 * lam)
        is_roof = np.array([kd.startswith('roof') for kd in Kd])
        roofc = np.where(np.array([kd in ('roof_s', 'roof_n', 'roof_e', 'roof_w') for kd in Kd])[:, None],
                         D.lin3(A.PAL['roof_gable'])[None], D.lin3(A.PAL['roof'])[None])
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
    WV, WF, WC, lit_fac = [], [], [], []
    for b in blds:
        dist = float(np.linalg.norm(np.array([(b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, 10]) - cam.pos))
        if dist > win_maxd:
            continue
        for (c, n, ww, wh, on, warm) in L.windows(b, faces=('wall_s', 'wall_e', 'wall_n', 'wall_w'), lit=lit_near if dist < 1200 else lit_far):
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
    if WV:
        D.mesh('windows', np.array(WV), WF, mat=A.mat_prelit('win', strength=2.2, haze_scale=1.6), pattrs={'col': np.array(WC)})
    T.build(cam, A.mat_prelit('towers'), A.mat_prelit('twin', strength=2.2, haze_scale=1.6), moved=moved)
    return blds, lit_fac, quay


def her_block(quay, soften=0.55):
    import pfacade as F
    F.load_baked(K.BAKE + '/blocks_baked.blend', tint={'quay': 0.42}, soften={'blk_core': soften, 'blk_rest': soften}, skin=dict(mid_fade=(30.0, 60.0)))
    Mtmp = F.painted_mats()
    objs, recs = F.build_block(lambda n: Mtmp[n])
    for ob in objs.values():
        bpy.data.objects.remove(ob)
    F.windows_mesh(recs)
    F.quay_windows(quay)
    F.balconies(A.mat_prelit('bslab', const='#5A4E6A', haze_scale=8), A.mat_prelit('brail', const='#1E1A28', haze_scale=8))


# ------------------------------------------------------------------------------------------------ ground, river, sea, land
def ground(cam, trees=True, lamps=True, far_land=True, tree_maxd=4000.0):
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
    if far_land:
        # R4: the land beyond the proof's plate follows dlayout's coast (bays and points) and its northern bay, so no
        # frame shows a straight world edge; vertices inside the proof plate sit 3 m down (hidden under it)
        gx = np.concatenate([np.arange(-40000.0, -9000.0, 600.0), np.arange(-9000.0, 9001.0, 150.0)])
        gy = np.concatenate([np.arange(-40000.0, -6000.0, 600.0), np.arange(-6000.0, 9001.0, 150.0), np.arange(9600.0, 50001.0, 600.0)])
        GX, GY = np.meshgrid(gx, gy)
        sea = L.is_sea(GX, GY)
        Z = np.where(sea, -6.0, 0.0)
        inside = (GX > -9000) & (GX < 40) & (GY > -6000) & (GY < 6000)
        Z = np.where(inside & ~sea, -3.0, Z)
        V = np.stack([GX.ravel(), GY.ravel(), Z.ravel()], 1)
        nx = len(gx)
        Fq = []
        for j in range(len(gy) - 1):
            for i in range(nx - 1):
                a = j * nx + i
                Fq.append([a, a + 1, a + nx + 1, a + nx])
        D.mesh('land', V, Fq, mat=A.mat_prelit('land', const=A.PAL['ground']))
        D.mesh('farsea', np.array([[-60000, -60000, -1.0], [80000, -60000, -1.0], [80000, 80000, -1.0], [-60000, 80000, -1.0]]),
               [[0, 1, 2, 3]], mat=wat)
    QV, QF, QC = [], [], []
    for side in (1, -1):
        for i, x in enumerate(xs[:-1]):
            x1 = xs[i + 1]
            ya0 = G.river_y(x) + side * G.river_w(x); ya1 = G.river_y(x1) + side * G.river_w(x1)
            yb0 = G.bank_line(x, side); yb1 = G.bank_line(x1, side)
            o = len(QV)
            QV += [(x, ya0, 3.0), (x1, ya1, 3.0), (x1, yb1, 3.0), (x, yb0, 3.0)]
            QF.append([o, o + 1, o + 2, o + 3]); QC += [D.lin3(A.PAL['quay'])] * 4
            o = len(QV)
            QV += [(x, ya0, 0.4), (x1, ya1, 0.4), (x1, ya1, 3.0), (x, ya0, 3.0)]
            QF.append([o, o + 1, o + 2, o + 3]); QC += [D.lin3('#6D5D78') if side < 0 else D.lin3('#3A3550')] * 4
    D.mesh('quays', np.array(QV), QF, mat=A.mat_prelit('quay'), pattrs={'col': np.array(QC)})
    # R4: the south-bank park (geo.MEADOWS) as dusky grass with paths, not bare ground
    mx0, mx1 = G.MEADOWS
    MV, MF, MC = [], [], []
    for i, x in enumerate(np.arange(mx0, mx1 + 1, 20.0)):
        MV += [(x, G.bank_line(x, -1) - 4.0, 0.15), (x, -720.0, 0.15)]
        c = D.lin3('#3E4A44') if A.PAL['ground'] != PAL_NIGHT['ground'] else D.lin3('#1E2630')
        MC += [c * 1.08, c * 0.92]
        if i:
            MF.append([2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1])
    D.mesh('meadow', np.array(MV), MF, mat=A.mat_prelit('meadow_m'), pattrs={'col': np.array(MC, np.float32)})
    PV, PF_ = [], []
    for (a, b_) in (((mx0 + 60, -120.0), (mx1 - 80, -640.0)), ((mx0 + 40, -560.0), (mx1 - 40, -150.0))):
        a = np.array(a); b_ = np.array(b_); d = (b_ - a) / np.linalg.norm(b_ - a); nrm = np.array([-d[1], d[0]]) * 2.0
        o = len(PV)
        PV += [(*(a - nrm), 0.2), (*(b_ - nrm), 0.2), (*(b_ + nrm), 0.2), (*(a + nrm), 0.2)]
        PF_.append([o, o + 1, o + 2, o + 3])
    D.mesh('park_paths', np.array(PV), PF_, mat=A.mat_prelit('paths_m', const='#8A7A86' if A.PAL['ground'] != PAL_NIGHT['ground'] else '#3A3A50'))
    if trees:
        street_trees(cam, tree_maxd)
    if lamps:
        LP = []
        for side in (1, -1):
            x = -2400.0
            while x < 20:
                LP.append((x + 22.0, G.river_y(x + 22) + side * (G.river_w(x + 22) + 1.2), 7.5))
                x += 46.0
        LP = np.array(LP)
        LP = LP[B.frustum_keep(cam, LP, 0.2, 3000)]
        if len(LP):
            dl = np.linalg.norm(LP - cam.pos, axis=1)
            D.points('lamps', LP, np.clip(dl * 1.2 / cam.fpx, 0.25, 4.0), A.mat_glow('lamp', '#FFD28C', strength=5.0, haze_scale=1.5))


def street_trees(cam, maxd):
    """P_KF02's street trees (dark trunk, three clustered crown lobes, dusky green, warm toward the afterglow)"""
    S = A.sun_vec()
    TS = []
    for side in (1, -1):
        x = -2400.0
        while x < 20:
            yb = G.bank_line(x, side) - side * 6.0
            if not any(abs(x - bx) < 35 for bx in G.BRIDGES) and not (side > 0 and -30 < x < 32):
                for dx in (0.0, 9.0):
                    r = 3.4 + 0.5 * L.h(x, side, dx)
                    TS.append((x + dx, yb, 3.0 + 2.6 + r * 0.9, r))
            x += 46.0
    TS = np.array(TS)
    TS = TS[B.frustum_keep(cam, TS[:, :3], 0.2, maxd)]
    if not len(TS):
        return
    tv, tf, tc = [], [], []
    TRV, TRF, TRC = [], [], []
    uvs = [(th, ph) for th in np.linspace(0, math.pi, 7) for ph in np.linspace(0, 2 * math.pi, 11)[:-1]]
    night = A.PAL['ground'] == PAL_NIGHT['ground']
    warmc = D.lin3('#E8A47E') if not night else D.lin3('#5A6288')
    for (x, y, z, r) in TS:
        typ = int(L.h(x, y, 7.0) * 2.999)
        sxy, sz_ = ((1.0, 0.85), (0.72, 1.30), (1.18, 0.68))[typ]
        ks = 0.85 + 0.30 * L.h(x, y, 4.0)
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
        lobes = [(0.0, 0.0, 0.28, 0.78)] + [(0.46 * math.cos(ang0 + kk * 2.4), 0.46 * math.sin(ang0 + kk * 2.4), -0.10, 0.66) for kk in range(2)]
        for (lx, ly, lz, lr) in lobes:
            cx_, cy_, cz_ = x + lx * r * sxy, y + ly * r * sxy, z + lz * r * sz_
            o = len(tv)
            for (th, ph) in uvs:
                n = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
                rr = r * ks * lr * (1.0 + 0.10 * math.sin(3 * ph + L.h(x, y, lx) * 6) * math.sin(th))
                tv.append((cx_ + rr * sxy * n[0], cy_ + rr * sxy * n[1], cz_ + rr * sz_ * n[2]))
                lt = max(0.0, float(n @ S)) ** 1.1
                c_ = D.lin3('#3E4A46') * (0.80 + 0.30 * n[2]) + (D.lin3('#7C8A84') - D.lin3('#3E4A46')) * max(0.0, n[2]) ** 2 * 0.55
                if night:
                    c_ = c_ * 0.45
                tc.append(c_ * (1 - lt) + warmc * lt)
            for i in range(6):
                for j in range(10):
                    a = o + i * 10 + j; b_ = o + i * 10 + (j + 1) % 10
                    tf.append([a, a + 10, b_ + 10, b_])
    D.mesh('trees', np.array(tv), tf, mat=A.mat_prelit('trees'), pattrs={'col': np.array(tc)}, smooth=True)
    D.mesh('trunks', np.array(TRV), TRF, mat=A.mat_prelit('trunks'), pattrs={'col': np.array(TRC, np.float32)})


# ------------------------------------------------------------------------------------------------ the one cloud
def cloud(cam, band=20.0, scale=1.0, name='cloud', centre=None):
    """the one cloud (R4-G1): the proof's mesh at its locked place and size (K.CC, base 420 m); scale/centre only for
    the May 2024 cloud (KF05: the same design at 1/333 of the volume, in the same place)"""
    import pcloud as PC
    if scale == 1.0 and centre is None:
        return PC.cloud41(name, cam.pos, cam.fpx, band, cam=cam)
    cx, cy = centre if centre is not None else K.CC
    def xf(P):
        Q = np.array(P, float).copy()
        Q[:, 0] = cx + (Q[:, 0] - K.CC[0]) * scale
        Q[:, 1] = cy + (Q[:, 1] - K.CC[1]) * scale
        Q[:, 2] = K.CBASE + (Q[:, 2] - K.CBASE) * scale
        return Q
    return PC.cloud41(name, cam.pos, cam.fpx, band, cam=cam, xform=xf, hscale=scale)


def cloud_points(stride=7):
    return np.load(K.BAKE + '/cloud_v4.npz')['V'][::stride]


# ------------------------------------------------------------------------------------------------ pre-lit boxes (new assets)
def prelit_boxes(name, boxes, shade='#3E3856', sun='#D99272', roof='#5C5676', ao=True, haze_scale=1.0, strength=1.0, plaster=0.0):
    """boxes [(centre (3,), size (3,), yaw deg)] as one mesh, each face coloured by the city's rule (shade to sunlit by
    the face's turn to the low sun, roofs their own value, a contact darkening toward the ground)"""
    S = A.sun_vec()
    V, Fq, C = [], [], []
    cs, cn, cr = D.lin3(shade), D.lin3(sun), D.lin3(roof)
    for (c, s, yaw) in boxes:
        c = np.asarray(c, float); hx, hy, hz = np.asarray(s, float) / 2
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        R = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1.0]])
        corners = np.array([[-hx, -hy, -hz], [hx, -hy, -hz], [hx, hy, -hz], [-hx, hy, -hz],
                            [-hx, -hy, hz], [hx, -hy, hz], [hx, hy, hz], [-hx, hy, hz]]) @ R.T + c
        faces = [([0, 1, 5, 4], (0, -1, 0)), ([1, 2, 6, 5], (1, 0, 0)), ([2, 3, 7, 6], (0, 1, 0)), ([3, 0, 4, 7], (-1, 0, 0)), ([4, 5, 6, 7], (0, 0, 1))]
        for (fi, n) in faces:
            n = R @ np.array(n, float)
            lam = float(np.clip((n @ S - 0.35) / 0.5, 0, 1)); lam = lam * lam * (3 - 2 * lam)
            col = cr * (0.9 + 0.1 * n[2]) if n[2] > 0.5 else cs * (1 - lam) + cn * lam
            o = len(V)
            for vi in fi:
                p = corners[vi]
                k_ = 0.62 + 0.38 * min(1.0, max(0.0, p[2]) / 14.0) if (ao and n[2] < 0.5) else 1.0
                V.append(p); C.append(col * k_)
            Fq.append([o, o + 1, o + 2, o + 3])
    mat = A.mat_prelit(name + '_m', haze_scale=haze_scale, strength=strength) if not plaster else plaster_mat(name + '_m', plaster, haze_scale)
    return D.mesh(name, np.array(V), Fq, mat=mat, pattrs={'col': np.array(C, np.float32)})


def plaster_mat(name, amount, haze_scale=1.0):
    """the pre-lit colour broken by a painted plaster: two scales of soft noise (patches 0.6 m and 0.15 m), +-amount,
    so a near wall is never one flat value"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'; at.attribute_type = 'GEOMETRY'
    tc = N.new('ShaderNodeTexCoord')
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.6; n1.inputs['Detail'].default_value = 3.0
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 7.0; n2.inputs['Detail'].default_value = 2.0
    Lk(tc.outputs['Object'], n1.inputs['Vector']); Lk(tc.outputs['Object'], n2.inputs['Vector'])
    mx = N.new('ShaderNodeMath'); mx.operation = 'ADD'; Lk(n1.outputs['Fac'], mx.inputs[0]); Lk(n2.outputs['Fac'], mx.inputs[1])
    sc_ = N.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY_ADD'; sc_.inputs[1].default_value = amount; sc_.inputs[2].default_value = 1.0 - amount
    Lk(mx.outputs[0], sc_.inputs[0])
    mul = N.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'; Lk(at.outputs['Color'], mul.inputs[0]); Lk(sc_.outputs[0], mul.inputs['Scale'])
    hz = N.new('ShaderNodeGroup'); hz.node_tree = A.haze_group(); hz.inputs['Scale'].default_value = haze_scale
    Lk(mul.outputs[0], hz.inputs['Color'])
    e = N.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); Lk(e.outputs[0], o.inputs['Surface'])
    return m


def cyl(name, base, top, r, col, seg=20, taper=1.0, haze_scale=1.0):
    S = A.sun_vec()
    base = np.asarray(base, float); top = np.asarray(top, float)
    V, Fq, C = [], [], []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        n = np.array([math.cos(a), math.sin(a), 0.0])
        lam = float(np.clip((n @ S + 0.2) / 0.9, 0, 1))
        c = D.lin3(col) * (0.55 + 0.75 * lam)
        V += [base + n * r, top + n * r * taper]
        C += [c * 0.7, c]
    for k in range(seg):
        a, b = 2 * k, 2 * ((k + 1) % seg)
        Fq.append([a, b, b + 1, a + 1])
    return D.mesh(name, np.array(V), Fq, mat=A.mat_prelit(name + '_m', haze_scale=haze_scale), pattrs={'col': np.array(C, np.float32)}, smooth=True)


# ------------------------------------------------------------------------------------------------ our station (near)
ST = dict(hall=((-55.0, -806.0), (130.0, 58.0, 34.0)), boiler=((-128.0, -806.0), (34.0, 52.0, 52.0)),
          stacks=[(-152.0, -796.0), (-152.0, -818.0)], stack_h=140.0, yard=(-20.0, -760.0))


def station(cam, steam=True, lit=True):
    """our coal station on the coast (geo.PLANT), designed to read from 300-2000 m: a turbine hall of ten bays with
    tall lit windows and a clerestory, the boiler house, two tapered stacks with a light band, steam from each, the coal
    conveyor on its trestle to the jetty, the transformer yard and the first feeder pylons north to the port office"""
    (hx, hy), (hl, hw, hh) = ST['hall']
    boxes = [((hx, hy, hh / 2), (hl, hw, hh), 0.0), ((hx, hy, hh + 3.0), (hl * 0.92, hw * 0.35, 6.0), 0.0)]
    (bx, by), (bl, bw, bh) = ST['boiler']
    boxes.append(((bx, by, bh / 2), (bl, bw, bh), 0.0))
    for k in range(10):                                       # buttresses between the bays (the hall reads as bays)
        x = hx - hl / 2 + (k + 0.5) * hl / 10
        boxes.append(((x - hl / 20, hy - hw / 2 - 0.8, hh / 2), (1.6, 1.6, hh), 0.0))
        boxes.append(((x - hl / 20, hy + hw / 2 + 0.8, hh / 2), (1.6, 1.6, hh), 0.0))
    boxes.append(((40.0, -770.0, 9.0), (90.0, 3.0, 2.2), 30.0))      # conveyor gallery to the jetty
    for k in range(5):
        boxes.append(((10.0 + 15 * k, -787.0 + 8.7 * k, 4.0), (1.2, 1.2, 8.0), 0.0))
    for k in range(4):                                         # transformer yard
        boxes.append(((-30.0 + 9 * k, -752.0, 3.0), (4.0, 3.0, 6.0), 0.0))
    prelit_boxes('station', boxes, shade='#4A3E58', sun='#D9906E', roof='#5A5070')
    for (sx, sy) in ST['stacks']:
        cyl('stack_%d' % int(sy), (sx, sy, 0), (sx, sy, ST['stack_h']), 5.2, '#7A6A78', taper=0.62)
        cyl('stackband_%d' % int(sy), (sx, sy, ST['stack_h'] - 12), (sx, sy, ST['stack_h'] - 6), 3.4, '#C8584E', taper=1.0)
    if lit:
        P = []
        for k in range(10):
            x = hx - hl / 2 + (k + 0.5) * hl / 10
            for zz in (8.0, 17.0, 26.0):
                if L.h(k, zz, 2.2) < 0.75:
                    P.append((x, hy - hw / 2 - 0.3, zz))
        Wv, Wf = [], []
        for p in P:
            o = len(Wv)
            Wv += [(p[0] - 2.6, p[1], p[2] - 3.2), (p[0] + 2.6, p[1], p[2] - 3.2), (p[0] + 2.6, p[1], p[2] + 3.2), (p[0] - 2.6, p[1], p[2] + 3.2)]
            Wf.append([o, o + 1, o + 2, o + 3])
        D.mesh('st_win', np.array(Wv), Wf, mat=A.mat_glow('st_win_m', '#FFD08A', strength=2.4, haze_scale=1.2))
    if steam:
        # R4: steam at this scale (the region kit's puffs are 2.5x for 25 km views): a broken column of soft puffs
        # rising 12-26 m a step and drifting downwind (east-north-east, away from the city), each larger than the last
        wd = np.array([0.94, 0.34, 0.0])
        for si, (sx, sy) in enumerate(ST['stacks']):
            top = np.array([sx, sy, ST['stack_h']])
            for kk in range(9):
                if kk > 2 and L.h(si, kk, 4.1) < 0.2:
                    continue
                hh_ = kk / 8.0
                cc = top + np.array([0, 0, 10.0 + 14.0 * kk + 1.2 * kk * kk]) + wd * (6.0 * kk ** 1.6) + np.array([-wd[1], wd[0], 0]) * (L.h(si, kk, 5.2) - 0.5) * 12 * hh_
                rad = 5.5 + 4.2 * kk ** 0.95
                D.mesh('steam_%d_%d' % (si, kk), *ellipsoid(cc, np.array([rad * 1.15, rad, rad * 0.8])), mat=steam_mat(hh_), smooth=True)
    pylons = feeder_pylons()
    return pylons


def ellipsoid(c, r, seg=14, rings=9):
    V, Fq = [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            V.append(c + np.array([r[0] * math.sin(th) * math.cos(ph), r[1] * math.sin(th) * math.sin(ph), r[2] * math.cos(th)]))
    for i in range(rings):
        for j in range(seg):
            a = i * seg + j; b = i * seg + (j + 1) % seg
            Fq.append([a, b, b + seg, a + seg])
    return np.array(V), Fq


_STM = {}


def steam_mat(h):
    k = round(h, 1)
    if k in _STM:
        return _STM[k]
    m = bpy.data.materials.new('steam_%s' % k)
    nt = D.nodes(m)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin('#D8C6D8' if A.PAL['ground'] != PAL_NIGHT['ground'] else '#6A6A8A')
    e.inputs['Strength'].default_value = 0.9
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.55 * (1.0 - 0.75 * h)
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    _STM[k] = m
    return m


FEED = [(-24.0, -750.0), (-24.0, -660.0), (-24.0, -570.0), (-24.0, -482.0)]


def feeder_pylons():
    """steel lattice pylons (drawn as tapered masts with two cross-arms) from the yard to the port office"""
    boxes = []
    tops = []
    for (x, y) in FEED:
        boxes.append(((x, y, 14.0), (1.4, 1.4, 28.0), 0.0))
        boxes.append(((x, y, 26.0), (9.0, 0.6, 0.6), 0.0))
        boxes.append(((x, y, 21.0), (7.0, 0.6, 0.6), 0.0))
        tops.append((x, y, 26.0))
    prelit_boxes('pylons', boxes, shade='#3A3448', sun='#8C7A88', roof='#4A4458')
    return tops


# ------------------------------------------------------------------------------------------------ the headland + lighthouse
def headland():
    cx, cy, rx, ry, hh = G.HEADLAND
    V, Fq, C = [], [], []
    nr, ns = 10, 40
    S = A.sun_vec()
    for i in range(nr + 1):
        t = i / nr
        for j in range(ns):
            a = 2 * math.pi * j / ns
            w = 1.0 + 0.10 * math.sin(3 * a + 1.0) + 0.06 * math.sin(7 * a)
            r = (1 - t ** 2.2) ** 0.5
            x = cx + rx * w * math.cos(a) * (1.0 - 0.75 * t)
            y = cy + ry * w * math.sin(a) * (1.0 - 0.75 * t)
            z = -2.0 + hh * min(1.0, 1.25 * math.sin(math.pi / 2 * t)) * (1.0 - 0.08 * (t > 0.9))
            V.append((x, y, z))
            n = np.array([math.cos(a) * (1 - t), math.sin(a) * (1 - t), 0.4 + t])
            n /= np.linalg.norm(n)
            lam = float(np.clip(n @ S + 0.3, 0, 1))
            rock, grass = D.lin3('#4A3E50'), D.lin3('#3E4A44')
            base = rock if t < 0.45 else grass
            C.append(base * (0.75 + 0.6 * lam) + D.lin3('#E0A07E') * 0.25 * lam ** 2)
    for i in range(nr):
        for j in range(ns):
            a = i * ns + j; b = i * ns + (j + 1) % ns
            Fq.append([a, b, b + ns, a + ns])
    D.mesh('headland', np.array(V), Fq, mat=A.mat_prelit('headland_m'), pattrs={'col': np.array(C, np.float32)}, smooth=True)
    lx, ly = G.HEAD_LIGHT
    cyl('lighthouse', (lx, ly, 20.0), (lx, ly, 46.0), 2.6, '#E8DCD8', taper=0.8)
    cyl('lh_band', (lx, ly, 34.0), (lx, ly, 37.0), 2.4, '#B8504A')
    D.points('lh_lamp', np.array([[lx, ly, 48.0]]), np.array([2.2]), A.mat_glow('lh_lamp_m', '#FFE2A8', strength=8.0, haze_scale=0.5))


# ------------------------------------------------------------------------------------------------ streams (tokens)
def arc(s, d, rise=0.16, n=64, lift=0.0):
    s = np.asarray(s, float); d = np.asarray(d, float)
    r = d[2] - s[2]
    a = s + np.array([0, 0, lift])
    return K.bezier_pts(s, a + (d - a) * 0.30 + np.array([0, 0, r * rise]), a + (d - a) * 0.70 + np.array([0, 0, r * 0.05]), d, n)


def thin_streams(cam, paths, gap=12.0, keep_first=0):
    """keep streams in order while each stays gap px from every kept one over 10-80 % of its run and none crosses"""
    def scr(P, a=0.10, b=0.80):
        q = P[int(len(P) * a): max(int(len(P) * b), int(len(P) * a) + 2)]
        u, v, _ = cam.px(q)
        return np.stack([u, v], 1)
    kept = []
    for i, P in enumerate(paths):
        if i < keep_first:
            kept.append(i); continue
        Si = scr(P)
        ok = True
        for j in kept:
            if np.sqrt(((Si[:, None] - scr(paths[j])[None]) ** 2).sum(-1)).min() < gap:
                ok = False; break
        if ok:
            kept.append(i)
    sel = [paths[i] for i in kept]
    for _ in range(40):
        cr = K.streams_crossings(cam, sel, cut=(0.0, 0.92))
        if not cr:
            break
        sel.pop(max(cr[0]))
    return sel


def tokens(name, paths, cam, co, per=20, strength=5.0, spx=2.2, lpx=28.0, spd=0.05, t0=0.0, zfade=(K.CBASE - 120.0, K.CBASE - 40.0), fade=(0.90, 0.98)):
    n = len(paths)
    if not n:
        return None
    return K.token_system(name, paths, [per] * n, co, cam.fpx, K.mat_token(name + '_m', A.PAL['honey_hi'], strength=strength, haze_scale=5.0),
                          spx=[spx] * n, lpx=[lpx] * n, spd=[spd] * n, br=[1.0] * n, fade=fade, t0=t0, zfade=zfade or (1.0e6, 1.1e6))


def glow_at(name, P, cam, px=6.0, col='#FFD49A', strength=3.0):
    P = np.atleast_2d(np.asarray(P, float))
    z = np.maximum(cam.cam(P)[:, 2], 0.5)
    D.points(name, P, z * px / cam.fpx, A.mat_glow(name + '_m', col, strength=strength, haze_scale=1.6))


# ------------------------------------------------------------------------------------------------ text, probe-placed
def probe(cam, pct=25, spp=4, path='/tmp/r4probe.png'):
    sc = bpy.context.scene
    r = sc.render
    p0, s0 = r.resolution_percentage, sc.cycles.samples
    r.resolution_percentage, sc.cycles.samples = pct, spp
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    r.resolution_percentage, sc.cycles.samples = p0, s0
    from PIL import Image
    from pkit_measure import lum
    a = np.asarray(Image.open(path).convert('RGB'))
    return lum(a), 100.0 / pct


def text_at(name, body, cam, uv, depth, em_px, mat, tilt=0.0):
    r = cam.ray(uv[0], uv[1])
    loc = cam.pos + r * (depth / float(r @ cam.fwd))
    ob, em_m = B.text_aligned(name, body, cam, loc, em_px, mat, tilt=tilt)
    bpy.context.view_layer.update()
    return ob, loc, em_m


def place_text(name, body, cam, region, depth, em_px, mat, Lmap=None, scale=4.0, tilt=0.0, need=4.8, step=8.0):
    """camera and type together: the text faces the camera at a fixed depth; its glyph box slides over the region
    (u0, v0, u1, v1 px) on the probe render; the place with the darkest 2-16 px surround (p95, then max) wins, if its
    contrast with cream reaches need, else the darkest place found (reported)"""
    u0, v0, u1, v1 = region
    ob, loc, em_m = text_at(name, body, cam, ((u0 + u1) / 2, (v0 + v1) / 2), depth, em_px, mat, tilt=tilt)
    bb = B.text_bbox(cam, ob)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    best = None
    if Lmap is not None:
        Hh, Ww = Lmap.shape
        for cv in np.arange(v0 + h / 2, v1 - h / 2 + 1, step):
            for cu in np.arange(u0 + w / 2, u1 - w / 2 + 1, step):
                x0, y0, x1, y1 = (cu - w / 2 - 16) / scale, (cv - h / 2 - 16) / scale, (cu + w / 2 + 16) / scale, (cv + h / 2 + 16) / scale
                xi0, yi0, xi1, yi1 = int(max(0, x0)), int(max(0, y0)), int(min(Ww, x1)), int(min(Hh, y1))
                if xi1 - xi0 < 2 or yi1 - yi0 < 2:
                    continue
                patch = Lmap[yi0:yi1, xi0:xi1]
                p95 = float(np.percentile(patch, 95)); mx = float(patch.max())
                score = p95 + 1.5 * max(0.0, mx - 0.15)
                if best is None or score < best[0]:
                    best = (score, cu, cv, p95, mx)
    if best is not None:
        bpy.data.objects.remove(ob)
        ob, loc, em_m = text_at(name, body, cam, (best[1], best[2]), depth, em_px, mat, tilt=tilt)
    return ob, loc, em_m, (None if best is None else dict(u=round(best[1]), v=round(best[2]), probe_p95=round(best[3], 3), probe_max=round(best[4], 3), est_ratio=round((0.86 + 0.05) / (best[3] + 0.05), 2)))


def cream():
    return D.mat_emit('cream', A.PAL['cream'], 1.0)


# ------------------------------------------------------------------------------------------------ render + checks
def render(k, info, texts=(), blend=False):
    out = THUMBS + '/' + tname(k)
    for ob in bpy.data.objects:            # type is never mirrored in the water or glass (no reflected captions)
        if ob.type == 'FONT':
            ob.visible_glossy = False
    t0 = time.time()
    tm = D.render(out)
    info['render_s'] = round(time.time() - t0, 1)
    meas = []
    from pkit_measure import type_measure
    pct = bpy.context.scene.render.resolution_percentage
    for (ob, loc, em_m, label) in (texts if pct == 100 else ()):
        cam = info['_cam']
        box = B.text_bbox(cam, ob)
        if box[2] < 0 or box[0] > 1920 or box[3] < 0 or box[1] > 1080:
            meas.append(dict(label=label, offscreen=True, box=box)); continue
        try:
            m = measure_dark(out, box) if '(dark)' in label else type_measure(out, box)
        except Exception as e:
            meas.append(dict(label=label, error=str(e)[:80], box=box)); continue
        m.update(label=label, em_px=round(float(D.em_px(cam, loc, em_m)), 1), box=box)
        meas.append(m)
    info.pop('_cam', None)
    info['text'] = meas
    json.dump(info, open('%s/KF%02d.json' % (MEAS, k['id']), 'w'), indent=1, default=float)
    from PIL import Image
    im = Image.open(out)
    im.resize((390, 219), Image.LANCZOS).save('/tmp/r4_%02d_390.png' % k['id'])
    if blend:
        K.save_blend(KF_DIR + '/frames/R4_KF%02d.blend' % k['id'])
    print('RENDERED', out, info['render_s'], json.dumps(meas, default=float))
    return out


def flow_to_cloud(cam, sources, n_max=14, gap=14.0, base_lift=40.0, zmin=250.0, zmax=2500.0, region=(40, 300, 1880, 1040),
                  lift_m=60.0, extra=()):
    """the city's flow: lit windows in the region (screen), each one's stream rises (a lift clear of the roofs) and runs
    to its own place along the cloud base's front; places are given in the sources' left-to-right order seen from a
    focal point above the base, so no two cross by construction; then thinned to stay gap px apart. extra: paths that
    must be kept (hers) and avoided."""
    CV = cloud_points(3)
    low = CV[CV[:, 2] < K.CBASE + base_lift]
    bu, bv, bz = cam.px(low)
    m = bz > 0
    if m.sum() < 10:
        return []
    base_u0, base_u1, base_v = float(np.percentile(bu[m], 10)), float(np.percentile(bu[m], 90)), float(np.percentile(bv[m], 50))
    zd = float(np.median(bz[m]))
    cand = []
    for (c, n, dist, b) in sources:
        p = c + n * 0.6
        u, v, z = cam.px(p)
        if region[0] < u < region[2] and region[1] < v < region[3] and zmin < z < zmax:
            cand.append((p, u, v, z))
    cand.sort(key=lambda q: q[3])
    picked = []
    for q in cand:
        if all(abs(q[1] - o[1]) > 40 for o in picked):
            picked.append(q)
        if len(picked) >= n_max * 2:
            break
    if not picked:
        return []
    Fu, Fv = (base_u0 + base_u1) / 2, base_v - 520.0
    ang = np.array([math.atan2(q[1] - Fu, q[2] - Fv) for q in picked])
    order = np.argsort(-ang)
    du = np.linspace(base_u0, base_u1, len(picked))
    paths = []
    for rank, idx in enumerate(order):
        p = picked[idx][0]
        r = cam.ray(du[rank], base_v + 25.0)
        d = cam.pos + r * (zd / float(r @ cam.fwd))
        lift = p + np.array([0, 0, lift_m])
        paths.append(K.bezier_pts(p, lift, lift + (d - lift) * 0.5, d, 64))
    near_first = sorted(range(len(paths)), key=lambda i: picked[order[i]][3])
    paths = [paths[i] for i in near_first]
    allp = list(extra) + paths
    sel = thin_streams(cam, allp, gap=gap, keep_first=len(extra))
    return [p for p in sel if not any(p is e for e in extra)][:n_max]


# ------------------------------------------------------------------------------------------------ the 2017 house and its lane
HOUSE = dict(x0=-1363.0, x1=-1337.0, y0=-8.0, y1=8.0, h=14.2)
HWIN_X = [-1360.4, -1355.1, -1351.5, -1346.2, -1341.2]          # window centres on the south front (x)
HFLOORS = [(3.5, 4.4, 5.9), (7.0, 7.9, 9.4), (10.5, 11.3, 12.8)]   # (floor, sill, head)


def house(cam, lit_office=True, night=True, thread_window=None):
    """the 2017 house on the riverside lane (geo.OFFICE): an ochre plaster front among brick neighbours, a plinth, a
    cornice and a hipped roof line, windows with 0.25 m reveals, painted frames, sills and louvred shutters folded back,
    a door case with a fanlight, a sign plate, bicycles at the door, a wall lamp; its second-floor office lit warm
    (the east window brightest: the paper is there)"""
    x0, x1, y0, y1, hh = HOUSE['x0'], HOUSE['x1'], HOUSE['y0'], HOUSE['y1'], HOUSE['h']
    ochre_s, ochre_l = ('#5A4A46', '#9A7860') if night else ('#7A5A50', '#D8A070')
    boxes = [(((x0 + x1) / 2, (y0 + y1) / 2 + 0.3, hh / 2), (x1 - x0, y1 - y0 - 0.6, hh), 0.0),
             (((x0 + x1) / 2, y0 - 0.12, 0.55), (x1 - x0 + 0.2, 0.4, 1.1), 0.0),            # plinth
             (((x0 + x1) / 2, y0 - 0.25, hh - 0.35), (x1 - x0 + 0.5, 0.6, 0.7), 0.0),       # cornice
             (((x0 + x1) / 2, (y0 + y1) / 2, hh + 1.6), (x1 - x0 - 2.0, y1 - y0 - 3.0, 3.2), 0.0)]
    for z in (3.3, 6.8, 10.3):                                                                # string courses
        boxes.append((((x0 + x1) / 2, y0 - 0.06, z), (x1 - x0, 0.14, 0.16), 0.0))
    prelit_boxes('house', boxes, shade=ochre_s, sun=ochre_l, roof='#3E3446' if night else '#5C4A5A', plaster=0.16)
    # windows: dark reveal boxes (recess) + glass + frames + sills; the office floor lit
    glass, lit, frames, sills = [], [], [], []
    for (fl, sill, head) in HFLOORS:
        for x in HWIN_X:
            w = 1.2
            office = abs(fl - 7.0) < 0.1 and x in (-1355.1, -1351.5)
            on = office and lit_office or (night and L.h(x, fl, 5.5) > 0.72)
            q = [(x - w / 2, y0 - 0.01, sill), (x + w / 2, y0 - 0.01, sill), (x + w / 2, y0 - 0.01, head), (x - w / 2, y0 - 0.01, head)]
            (lit if on else glass).append((q, office and x == -1351.5))
            frames += [((x, y0 - 0.03, head + 0.1), (w + 0.3, 0.08, 0.2), 0.0), ((x - w / 2 - 0.08, y0 - 0.03, (sill + head) / 2), (0.16, 0.08, head - sill), 0.0),
                       ((x + w / 2 + 0.08, y0 - 0.03, (sill + head) / 2), (0.16, 0.08, head - sill), 0.0), ((x, y0 - 0.03, (sill + head) / 2), (0.06, 0.06, head - sill), 0.0)]
            sills.append(((x, y0 - 0.12, sill - 0.05), (w + 0.4, 0.3, 0.1), 0.0))
            for sgn in (-1, 1):                                                      # shutters folded back on the wall
                xa = x + sgn * (w / 2 + 0.2) - (0.62 if sgn < 0 else 0)
                frames.append(((xa + 0.31, y0 - 0.05, (sill + head) / 2), (0.62, 0.05, head - sill + 0.1), 0.0))
    prelit_boxes('house_frames', frames, shade='#3A3F4A' if night else '#4E5866', sun='#6A7488' if night else '#9AA6B4', roof='#4A5060')
    prelit_boxes('house_sills', sills, shade='#6A5E60', sun='#B8A898', roof='#B0A090')
    def quads(name, Q, mat):
        V, Fq = [], []
        for (q, _) in Q:
            o = len(V); V += q; Fq.append([o, o + 1, o + 2, o + 3])
        if V:
            D.mesh(name, np.array(V), Fq, mat=mat)
    quads('house_glass', glass, A.mat_prelit('hglass', const='#232038' if night else '#3A3552'))
    quads('house_lit', [q for q in lit if not q[1]], A.mat_glow('hlit', '#FFC27A', strength=1.0, haze_scale=1.0))
    quads('house_lit_hero', [q for q in lit if q[1]], A.mat_glow('hlit_hero', '#FFD9A0', strength=1.5, haze_scale=1.0))
    # door case, fanlight, sign plate, lamp, bicycles
    prelit_boxes('house_door', [((-1348.0, y0 - 0.05, 1.3), (1.3, 0.12, 2.6), 0.0), ((-1348.0, y0 - 0.12, 2.75), (1.7, 0.25, 0.3), 0.0),
                                ((-1349.2, y0 - 0.06, 1.5), (0.25, 0.06, 3.0), 0.0), ((-1346.8, y0 - 0.06, 1.5), (0.25, 0.06, 3.0), 0.0)],
                 shade='#2A2E3A', sun='#4A5060', roof='#5A5E6A')
    D.mesh('house_sign', np.array([(-1345.9, y0 - 0.07, 1.7), (-1345.1, y0 - 0.07, 1.7), (-1345.1, y0 - 0.07, 2.2), (-1345.9, y0 - 0.07, 2.2)]), [[0, 1, 2, 3]],
           mat=A.mat_prelit('hsign', const='#C8B890'))
    D.points('house_lamp', np.array([[-1349.9, y0 - 0.45, 3.1]]), np.array([0.16]), A.mat_glow('hlampm', '#FFD08A', strength=6.0))
    bikes = []
    for i, bx in enumerate((-1344.2, -1343.3)):
        for wx in (-0.5, 0.5):
            for a in range(10):
                t0, t1 = 2 * math.pi * a / 10, 2 * math.pi * (a + 1) / 10
                p0 = (bx + wx + 0.33 * math.cos(t0), y0 - 0.6 - 0.2 * i, 0.36 + 0.33 * math.sin(t0))
                p1 = (bx + wx + 0.33 * math.cos(t1), y0 - 0.6 - 0.2 * i, 0.36 + 0.33 * math.sin(t1))
                bikes.append(((np.array(p0) + np.array(p1)) / 2, (0.21, 0.03, 0.03), math.degrees((t0 + t1) / 2) + 90))
        bikes += [((bx, y0 - 0.6 - 0.2 * i, 0.72), (1.0, 0.03, 0.03), 0.0), ((bx - 0.1, y0 - 0.6 - 0.2 * i, 0.95), (0.04, 0.03, 0.5), 0.0)]
    prelit_boxes('bikes', bikes, shade='#1E1A26', sun='#3A3446', roof='#2A2636', ao=False)
    return dict(hero_window=(-1351.5, y0 - 0.02, 8.65))


# ------------------------------------------------------------------------------------------------ the harbour (KF32)
def harbour(cam):
    """the container terminal on the south quay (geo.HARBOUR x -330..40, y -470..-58): a ship-to-shore crane on its
    rails (legs, portal beam, boom out over the water, trolley and a box on its hoist), container stacks in rows by a
    colour rule, a ship at the berth, the gate with two trucks, the port office (geo.PORT_OFFICE) with its lit screen"""
    boxes_c = []
    cols = ['#B85A4A', '#4E6E8E', '#C88E4E', '#5E8A6A', '#8A5E7E', '#D0B070']
    for row in range(6):
        for bay in range(9):
            hgt = 1 + int(L.h(row, bay, 1.7) * 3.0)
            for t in range(hgt):
                c = cols[(row * 2 + bay + t) % len(cols)]
                boxes_c.append((c, ((-250.0 + bay * 13.5, -300.0 + row * 3.2, 1.3 + t * 2.6 + 3.0), (12.2, 2.45, 2.55), 0.0)))
    for c in cols:
        bb = [b for (cc, b) in boxes_c if cc == c]
        prelit_boxes('cont_%s' % c[1:], bb, shade=sflib_mix(c, '#2A2240', 0.45), sun=sflib_mix(c, '#FFD0A0', 0.25), roof=sflib_mix(c, '#FFFFFF', 0.1))
    # the crane (yellow-white, at the berth x 28, lifting over the ship)
    cx, cy = 22.0, -260.0
    crane = []
    for (dx, dy) in ((-9, -8), (9, -8), (-9, 8), (9, 8)):
        crane.append(((cx + dx, cy + dy, 3.0 + 22.0), (1.6, 1.6, 44.0), 0.0))
    crane += [((cx, cy - 8, 48.0), (20.0, 2.0, 2.6), 0.0), ((cx, cy + 8, 48.0), (20.0, 2.0, 2.6), 0.0),
              ((cx + 22.0, cy, 52.0), (70.0, 2.2, 3.0), 0.0), ((cx - 14.0, cy, 56.0), (12.0, 6.0, 6.0), 0.0),
              ((cx + 30.0, cy, 50.0), (3.0, 3.0, 2.2), 0.0)]
    prelit_boxes('crane', crane, shade='#8A7A5A', sun='#F0D08A', roof='#E0C47A')
    prelit_boxes('crane_box', [((cx + 30.0, cy, 33.0), (12.2, 2.45, 2.55), 0.0)], shade='#5A3A44', sun='#E0806A', roof='#D07060')
    D.mesh('hoist', *ellipsoid(np.array([cx + 30.0, cy, 41.5]), np.array([0.12, 0.12, 8.0]), seg=6, rings=4), mat=A.mat_prelit('hoistm', const='#2A2430'))
    # the ship at the berth (hull, house) east of the quay
    prelit_boxes('ship', [((62.0, -250.0, 4.0), (24.0, 150.0, 9.0), 0.0), ((62.0, -312.0, 15.0), (20.0, 14.0, 14.0), 0.0)],
                 shade='#2E2E44', sun='#8A5A5A', roof='#4A4A5E')
    # gate, trucks, the port office
    x0, x1, y0, y1, ph = G.PORT_OFFICE
    prelit_boxes('portoffice', [(((x0 + x1) / 2, (y0 + y1) / 2, ph / 2), (x1 - x0, y1 - y0, ph), 0.0)], shade='#3E3856', sun='#E0A07E', roof='#5C5676')
    D.mesh('po_screen', np.array([(x1 + 0.05, y0 + 9.0, 9.0), (x1 + 0.05, y0 + 15.0, 9.0), (x1 + 0.05, y0 + 15.0, 13.0), (x1 + 0.05, y0 + 9.0, 13.0)]),
           [[0, 1, 2, 3]], mat=A.mat_glow('po_screen_m', '#BFE0F0', strength=1.8))
    trucks = []
    for i, ty in enumerate((-395.0, -372.0)):
        tx = -60.0 - 18 * i
        trucks += [((tx, ty, 2.0), (3.2, 2.5, 3.0), 0.0), ((tx - 8.0, ty, 2.6), (12.2, 2.45, 2.55), 0.0)]
    prelit_boxes('trucks', trucks, shade='#3A3448', sun='#C87A5A', roof='#5A5068')
    return dict(crane_box=(cx + 30.0, cy, 34.5), trucks=[(-60.0, -395.0, 3.5), (-78.0, -372.0, 3.5)], screen=(x1 + 0.1, y0 + 12.0, 11.0), roof=((x0 + x1) / 2, (y0 + y1) / 2, ph + 0.5))


def sflib_mix(a, b, t):
    import sflib
    return sflib.mix_hex(a, b, t)


def quiet_stage(cam, boxes, pad=34):
    """the quiet stage behind type: lit windows and lamps whose screen place falls within pad px of a text box stay
    unlit (their faces or points removed), so nothing bright sits within 16 px of a glyph"""
    import bmesh
    if not boxes:
        return 0
    n = 0
    for ob in list(bpy.data.objects):
        if ob.type != 'MESH':
            continue
        nm = ob.name.split('.')[0]
        mn = ob.active_material.name.split('.')[0] if ob.active_material else ''
        if not (nm in ('windows', 'blk_glass', 'quay_glass', 'st_win', 'house_lit', 'lamps') or nm.startswith('srcglow')
                or mn in ('win', 'twin', 'st_win_m', 'hlit', 'lamp') or mn.startswith('srcglow')):
            continue
        me = ob.data
        bm = bmesh.new(); bm.from_mesh(me)
        kill_f, kill_v = [], []
        M = ob.matrix_world
        if len(bm.faces):
            for f in bm.faces:
                c = M @ f.calc_center_median()
                u, v, z = cam.px(np.array([c.x, c.y, c.z]))
                if z > 0 and any(b[0] - pad < u < b[2] + pad and b[1] - pad < v < b[3] + pad for b in boxes):
                    kill_f.append(f)
            bmesh.ops.delete(bm, geom=kill_f, context='FACES')
            n += len(kill_f)
        else:
            for vv in bm.verts:
                c = M @ vv.co
                u, v, z = cam.px(np.array([c.x, c.y, c.z]))
                if z > 0 and any(b[0] - pad < u < b[2] + pad and b[1] - pad < v < b[3] + pad for b in boxes):
                    kill_v.append(vv)
            bmesh.ops.delete(bm, geom=kill_v, context='VERTS')
            n += len(kill_v)
        bm.to_mesh(me); bm.free()
    return n


def measure_dark(img_path, box):
    """the reviewers' text check for dark writing on a light ground (board marker, printed ink): glyph mask = darker
    than 0.55 of the box's bright level; core eroded 2 px (median L), ring 2-6 px out (5th percentile L, the darkest
    surround), ratio (Lring + .05) / (Lcore + .05); halo as for light text"""
    from PIL import Image, ImageFilter
    from pkit_measure import lum
    a = np.asarray(Image.open(img_path).convert('RGB'))
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = 20
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(a.shape[1], x1 + pad), min(a.shape[0], y1 + pad)
    Lr = lum(a)[Y0:Y1, X0:X1]
    inner = np.zeros_like(Lr, bool)
    inner[max(0, y0 - Y0):y1 - Y0, max(0, x0 - X0):x1 - X0] = True
    hi = float(np.percentile(Lr[inner], 90))
    msk = ((Lr < 0.55 * hi) & inner).astype(np.uint8) * 255
    M = Image.fromarray(msk)
    core = np.asarray(M.filter(ImageFilter.MinFilter(3))) > 0
    d2 = np.asarray(M.filter(ImageFilter.MaxFilter(5))) > 0
    d6 = np.asarray(M.filter(ImageFilter.MaxFilter(13))) > 0
    d14 = np.asarray(M.filter(ImageFilter.MaxFilter(29))) > 0
    ring = d6 & ~d2; band = d14 & ~d6
    lc = float(np.median(Lr[core])) if core.any() else float(np.median(Lr[msk > 0]))
    lr = float(np.percentile(Lr[ring], 5))
    rm, bm = float(np.median(Lr[ring])), float(np.median(Lr[band]))
    ys, xs = np.where(msk > 0)
    ink = [int(xs.min() + X0), int(ys.min() + Y0), int(xs.max() + X0), int(ys.max() + Y0)]
    return dict(core_L=round(lc, 3), ring_p95_L=round(lr, 3), ratio=round((lr + 0.05) / (lc + 0.05), 2), ratio_p99=None,
                near16_bright_px=0, halo_ratio=round((rm + 0.02) / (bm + 0.02), 2), ink_box=ink,
                title_safe=bool(ink[0] >= 96 and ink[2] <= 1824 and ink[1] >= 54 and ink[3] <= 1026), dark=True)
