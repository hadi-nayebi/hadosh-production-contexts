"""Round 4 exterior key frames (05-keyframes): the city, sea and 2017-lane frames in the locked look.
usage: MESA_SHADER_CACHE_DISABLE=true KF=<id> python3.13 r4ext.py [pct] [spp] [--blend]
Camera from keys4.py; world from r4lib (the proof's rules); per-frame staging in FRAMES below (one function each,
named for the line's idea). Output thumbs/KFnn_<t>.png and measure4/KFnn.json (text checks, stream checks, timings)."""
import os
import sys
import math
import time
import numpy as np
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r4lib as R   # noqa: E402

K, D, L, A, B, G = R.K, R.D, R.L, R.A, R.B, R.G
ID = int(os.environ['KF'])
args = [a for a in sys.argv[1:] if not a.startswith('--')]
PCT = int(args[0]) if args else 100
SPP = int(args[1]) if len(args) > 1 else 24
k = R.keys4.BY_ID[ID]
T0 = time.time()

# per-frame world: act (palette), haze distance, city reach, which set pieces
SPEC = {
    2: dict(act='dusk', haze=2200, maxd=9000), 3: dict(act='dusk', haze=2200, maxd=9000),
    4: dict(act='dusk', haze=4200, maxd=9000, station=1, headland=1), 5: dict(act='dusk', haze=5200, maxd=9000, station=1, headland=1, cloud=0),
    6: dict(act='dusk', haze=3200, maxd=9000, station=0), 7: dict(act='dusk', haze=3600, maxd=9000, station=0),
    8: dict(act='dusk', haze=3600, maxd=9000, station=0), 9: dict(act='dusk', haze=3200, maxd=9000, station=0),
    10: dict(act='dusk', haze=2200, maxd=9000), 15: dict(act='dusk', haze=2000, maxd=9000), 16: dict(act='dusk', haze=2400, maxd=9000),
    17: dict(act='dusk', haze=3000, maxd=9000, station=1, headland=1), 18: dict(act='dusk', haze=4500, maxd=9000, station=1, headland=1),
    22: dict(act='drain', haze=1600, maxd=6000, house=1), 23: dict(act='night', haze=900, maxd=2500, house=1, cloud=0),
    30: dict(act='today', haze=1800, maxd=6000, house=1), 31: dict(act='today', haze=2000, maxd=7000, house=1),
    32: dict(act='today', haze=2600, maxd=9000, station=1, harbour=1), 33: dict(act='today', haze=2400, maxd=9000, house=1),
    36: dict(act='today', haze=2000, maxd=9000),
}[ID]
SPEC.setdefault('cloud', 1)
info = dict(id=ID, t=k['t'], line=k['line'], fam=k['fam'], spp=SPP)

near = 0.05 if ID in (23,) else 0.3
sc, cam, co = R.setup(k, spp=SPP, pct=PCT, haze_D=SPEC['haze'], clip=(near, 2.0e5))
R.palette(SPEC['act'])
info['_cam'] = cam
night = SPEC['act'] in ('night', 'drain')
SKIP = []
if SPEC.get('house'):
    SKIP.append((-1366.0, -1334.0, -9.0, 11.0))
if SPEC.get('station'):
    SKIP.append((-175.0, 35.0, -865.0, -735.0))
if SPEC.get('harbour'):
    SKIP.append((-330.0, 40.0, -470.0, -230.0))
blds, lit_fac, quay = R.city(cam, maxd=SPEC['maxd'], lit_near=0.30 if night else 0.15, lit_far=0.22 if night else 0.11,
                             skip_box=SKIP, moved=SPEC.get('moved'))
R.her_block(quay)
R.ground(cam)
CL = None
if SPEC['cloud']:
    CL = R.cloud(cam)
    info['cloud41'] = CL[3]
if SPEC.get('station'):
    R.station(cam)
if SPEC.get('headland'):
    R.headland()
HOUSE = R.house(cam, night=night) if SPEC.get('house') else None
HARB = R.harbour(cam) if SPEC.get('harbour') else None
TEXTS = []
CREAM = R.cream()


def add_glow_mat(name, col, strength, alpha):
    m = bpy.data.materials.new(name)
    nt = D.nodes(m)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin(col); e.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    return m


def electron_line(name, P, core=5.0, glow=15.0):
    """the electrons' language (proof KF20): a continuous warm stroke, a 5 px core and a soft 15 px glow"""
    import pregion as PR
    PR.ribbon(name + '_g', P + np.array([0, 0, -0.2]), cam, glow, add_glow_mat(name + '_gm', '#FFB070', 1.6, 0.22))
    PR.ribbon(name, P, cam, core, A.mat_glow(name + '_m', '#FFD8A8', strength=3.2, haze_scale=1.2))


def check_streams(paths, label='streams'):
    cr = K.streams_crossings(cam, paths, cut=(0.0, 0.92))
    gaps = []
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            a = np.stack(cam.px(paths[i][int(len(paths[i]) * 0.1):int(len(paths[i]) * 0.8)])[:2], 1)
            b = np.stack(cam.px(paths[j][int(len(paths[j]) * 0.1):int(len(paths[j]) * 0.8)])[:2], 1)
            gaps.append(float(np.sqrt(((a[:, None] - b[None]) ** 2).sum(-1)).min()))
    info[label] = dict(n=len(paths), crossings=len(cr), min_gap_px=round(min(gaps), 1) if gaps else None)


def window_sources(region, zmin, zmax, n, spacing=60.0):
    out = []
    for (c, nn, dist, b) in sorted(lit_fac, key=lambda q: q[2]):
        p = c + nn * 0.6
        u, v, z = cam.px(p)
        if region[0] < u < region[2] and region[1] < v < region[3] and zmin < z < zmax:
            if all(math.hypot(u - o[1], v - o[2]) > spacing for o in out):
                out.append((p, u, v, z))
        if len(out) >= n:
            break
    return out


def cloud_base_dest(u, dv=25.0):
    """a world point under the cloud's base along screen column u (at the base's median depth)"""
    CV = R.cloud_points(3)
    low = CV[CV[:, 2] < K.CBASE + 40]
    bu, bv, bz = cam.px(low)
    m = (bz > 0) & (np.abs(bu - u) < 60)
    if not m.any():
        m = bz > 0
    v = float(np.percentile(bv[m], 50)) + dv
    zd = float(np.median(bz[m]))
    r = cam.ray(u, v)
    return cam.pos + r * (zd / float(r @ cam.fwd))


def base_span():
    CV = R.cloud_points(3)
    low = CV[CV[:, 2] < K.CBASE + 40]
    bu, bv, bz = cam.px(low)
    m = bz > 0
    return float(np.percentile(bu[m], 8)), float(np.percentile(bu[m], 92)), float(np.percentile(bv[m], 50))


def probe():
    Lm, s = R.probe(cam)
    return Lm, s


def city_flow(n_max=12, region=(40, 420, 1880, 1040), zmin=250, zmax=2600, extra=(), per=18, lift=60.0):
    P = R.flow_to_cloud(cam, lit_fac, n_max=n_max, region=region, zmin=zmin, zmax=zmax, extra=extra, lift_m=lift)
    if P:
        R.tokens('flow', P, cam, co, per=per, strength=4.5, spx=2.0, lpx=26.0, zfade=(K.CBASE - 120.0, K.CBASE - 40.0))
        R.glow_at('srcglow', np.array([p[0] for p in P]), cam, px=5.0)
    return P


# ================================================================================ the frames
def kf02():
    """her line joins the flow rising from every window into the one cloud"""
    Lm, s = probe()
    FS = np.array([(x, 54.5, z) for x in np.arange(-26.0, 29.5, 1.0) for z in (14.0, 20.0, 24.4, 26.5)])
    _u, _v, _z = cam.px(FS)
    _m = (_u > 940) & (_v > 700)
    dz = float(_z[_m].min()) * 0.90 if _m.any() else float(cam.cam(np.array([0, 55, 26.0]))[2]) * 0.8
    info['line_depth_m'] = round(dz, 1)
    ob, loc, em_m, pl = R.place_text('line', 'hamburger near me?', cam, (980, 720, 1840, 1020), dz, 74.0, CREAM, Lmap=Lm, scale=s, tilt=-6.0)
    TEXTS.append((ob, loc, em_m, 'hamburger near me?')); info['place'] = pl
    print('PLACE', pl, B.text_bbox(cam, ob))
    bb = B.text_bbox(cam, ob)
    st = cam.ray(bb[0] - 40, (bb[1] + bb[3]) / 2)
    s0 = cam.pos + st * (float(cam.cam(loc)[2]) / float(st @ cam.fwd))
    u0, u1, bv = base_span()
    her = R.arc(s0, cloud_base_dest(u1 - 30), rise=0.10, n=120)
    P = city_flow(n_max=11, region=(40, 560, 960, 1040), extra=[her])
    R.tokens('her', [her], cam, co, per=56, strength=7.0, spx=2.5, lpx=34.0, spd=0.03, zfade=(K.CBASE - 120.0, K.CBASE - 40.0))
    check_streams(P + [her])


def kf03():
    """at the top of its climb her line comes apart: six pieces, each leaving as a stream of tokens"""
    Lm, s = probe()
    pieces = ['ham', 'bur', 'ger', 'near', 'me', '?']
    dz = 150.0
    ob, loc, em_m, pl = R.place_text('probe_line', 'ham bur ger near me ?', cam, (520, 640, 1700, 1000), dz, 92.0, CREAM, Lmap=Lm, scale=s)
    bb = B.text_bbox(cam, ob); bpy.data.objects.remove(ob)
    info['place'] = pl
    # the pieces spread with 0.55 em gaps along the found box, each a little higher than the last (they lift apart)
    W = bb[2] - bb[0]
    tot = sum(len(p) for p in pieces) + 0.0
    u = bb[0]; v0 = (bb[1] + bb[3]) / 2
    starts = []
    for i, pc in enumerate(pieces):
        w = W * len(pc) / (tot + 5 * 1.1) * 1.0
        cu = u + w / 2
        o2, l2, e2 = R.text_at('piece%d' % i, pc, cam, (cu, v0 - 10 * i), dz, 92.0, CREAM)
        TEXTS.append((o2, l2, e2, pc))
        b2 = B.text_bbox(cam, o2)
        starts.append(cam.pos + cam.ray((b2[0] + b2[2]) / 2, b2[1] - 34) * (dz / float(cam.ray((b2[0] + b2[2]) / 2, b2[1] - 34) @ cam.fwd)))
        u = b2[2] + 0.55 * 92.0 * 1.1
    u0, u1, bv = base_span()
    ds = np.linspace(u0 + 160, u1 - 40, len(pieces))
    paths = [R.arc(starts[i], cloud_base_dest(ds[i]), rise=0.12, n=96) for i in range(len(pieces))]
    R.tokens('pieces', paths, cam, co, per=26, strength=6.5, spx=2.4, lpx=30.0, spd=0.04, zfade=(K.CBASE - 120.0, K.CBASE - 40.0), fade=(0.92, 0.99))
    P = city_flow(n_max=8, region=(40, 620, 900, 1040), extra=paths)
    check_streams(paths + P)


def kf04():
    """the whole cloud is one company's month: the cloud over the city, the station, the headland"""
    P = city_flow(n_max=10, region=(300, 520, 1600, 900), zmin=1500, zmax=7000, lift=90.0)
    check_streams(P)


SNIP = 'Call me Ishmael.   2 cups flour   мир   x = 42;   STORM HITS COAST   Dear Ana,   новости   It was a dark night   '


def strip_rows(n_rows, em_k=0.55, partial=None, mat=None, label='strip'):
    """people's text as rows on the cloud's front: row height = the cloud's height / 10.67 (the strip is its lowest
    tenth); every row carries the same writing so the same snippet stands in a column; the last row 2/3 long. Each row
    faces the camera just in front of the cloud's nearest lobes in its height band, spans the cloud's width on screen"""
    CV = R.cloud_points(2)
    top = float(CV[:, 2].max()); bot = float(CV[:, 2].min())
    rowh = (top - bot) / 10.67
    cu, cv, cz = cam.px(CV)
    obs = []
    b0 = (CV[:, 2] < bot + rowh * 1.2) & (cz > 0)
    U0, U1 = float(cu[b0].min()), float(cu[b0].max())
    NCH = None
    for r in range(n_rows):
        zc = bot + rowh * (r + 0.5)
        band = (CV[:, 2] > zc - rowh * 0.6) & (CV[:, 2] < zc + rowh * 0.6) & (cz > 0)
        if band.sum() < 20:
            continue
        d = float(cz[band].min()) * 0.97
        u0, u1 = U0, U1
        wfac = 1.0 if (partial is None or r < n_rows - 1) else partial
        def at_height(u):
            lo, hi = -4000.0, 6000.0
            for _ in range(50):
                v = (lo + hi) / 2
                rr = cam.ray(u, v); P = cam.pos + rr * (d / float(rr @ cam.fwd))
                if P[2] > zc:
                    lo = v
                else:
                    hi = v
            return P
        left = at_height(u0 + (u1 - u0) * 0.03)
        rowpx = rowh / d * cam.fpx
        em_px = max(8.0, rowpx * em_k)
        em_m = D.em_for(cam, left, em_px)
        probe_ob = D.text('%sp%d' % (label, r), SNIP, em_m, left, cam.right.copy(), cam.up.copy(), mat or STRIPM, align_x='LEFT')
        bpy.context.view_layer.update()
        bb = B.text_bbox(cam, probe_ob)
        bpy.data.objects.remove(probe_ob)
        want = (u1 - u0) * 0.94 * wfac
        if NCH is None:
            NCH = max(4, int((u1 - u0) * 0.94 / max(1.0, (bb[2] - bb[0]) / len(SNIP))))
        nch = NCH if wfac == 1.0 else int(NCH * wfac)
        body = (SNIP * 3)[:nch].rstrip()
        ob = D.text('%s%d' % (label, r), body, em_m, left - cam.up * em_m * 0.30, cam.right.copy(), cam.up.copy(), mat or STRIPM, align_x='LEFT')
        obs.append(ob)
        # the band itself: a translucent paper-warm strip one row high behind the writing (recognition text, so the
        # no-plate rule for must-read type does not apply); its ends feathered so it reads as an estimate
        bpy.context.view_layer.update()
        bb2 = B.text_bbox(cam, ob)
        rr0 = cam.ray(bb2[0] - 20, 540.0); rr1 = cam.ray(bb2[2] + 20, 540.0)
        pL = cam.pos + rr0 * ((d * 1.01) / float(rr0 @ cam.fwd)); pR = cam.pos + rr1 * ((d * 1.01) / float(rr1 @ cam.fwd))
        pL[2] = pR[2] = zc
        hh = rowh * 0.46
        BV = [pL - np.array([0, 0, hh]), pR - np.array([0, 0, hh]), pR + np.array([0, 0, hh]), pL + np.array([0, 0, hh])]
        D.mesh('%sband%d' % (label, r), np.array(BV), [[0, 1, 2, 3]], mat=add_glow_mat('%sbandm%d' % (label, r), '#F6D8B0', 0.55, 0.22))
    return obs, rowh


STRIPM = None


def strip_mat():
    m = bpy.data.materials.new('strip_m')
    nt = D.nodes(m)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin(A.PAL['cream']); e.inputs['Strength'].default_value = 0.95
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.88
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    return m


def ghost_mat():
    """today's silhouette as a faint lighter sky shape: front faces only (no inner lobes), softer toward the edge"""
    m = bpy.data.materials.new('ghost_m')
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = D.lin('#F0E0F2'); e.inputs['Strength'].default_value = 0.6
    tr = N.new('ShaderNodeBsdfTransparent')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    geo = N.new('ShaderNodeNewGeometry')
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = -0.30; mm.inputs[2].default_value = 0.34
    Lk(lw.outputs['Facing'], mm.inputs[0])
    bf = N.new('ShaderNodeMath'); bf.operation = 'SUBTRACT'; bf.inputs[0].default_value = 1.0; Lk(geo.outputs['Backfacing'], bf.inputs[1])
    f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; Lk(mm.outputs[0], f.inputs[0]); Lk(bf.outputs[0], f.inputs[1])
    mx = N.new('ShaderNodeMixShader'); Lk(f.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


def kf05():
    """May 2024: the same cloud at 1/333 of today's volume where today's stands, today's silhouette a faint lighter sky
    shape it swells into; the station's stacks and the harbour towers as the ruler"""
    sc_ = (1.0 / 333.0) ** (1.0 / 3.0)
    c24 = R.cloud(cam, scale=sc_, name='cloud2024')
    ghost = R.cloud(cam, name='ghost')
    ghost[0].data.materials.clear()
    ghost[0].data.materials.append(ghost_mat())
    info['cloud2024_scale'] = round(sc_, 4)
    CV = R.cloud_points(3)
    V24 = CV.copy(); V24[:, :2] = np.array(K.CC) + (V24[:, :2] - np.array(K.CC)) * sc_; V24[:, 2] = K.CBASE + (V24[:, 2] - K.CBASE) * sc_
    u, v, z = cam.px(V24)
    info['cloud2024_px'] = [round(float(u.min())), round(float(v.min())), round(float(u.max())), round(float(v.max()))]


def kf06():
    """everything people wrote rises from real windows and gathers into one band at the cloud's foot"""
    global STRIPM
    STRIPM = strip_mat()
    strip_rows(1, em_k=0.50)
    P = city_flow(n_max=12, region=(60, 560, 1860, 1040), zmin=300, zmax=3000, per=22, lift=70.0)
    check_streams(P)


def kf07():
    """people's text is a tenth of the month: the strip is the cloud's lowest tenth, a glint along its top"""
    global STRIPM
    STRIPM = strip_mat()
    obs, rowh = strip_rows(1, em_k=0.55)
    u0, u1, bv = base_span()
    CV = R.cloud_points(3)
    bot = float(CV[:, 2].min())
    a = cloud_base_dest(u0 + 20, dv=0); b_ = cloud_base_dest(u1 - 20, dv=0)
    a[2] = b_[2] = bot + rowh * 1.0
    P = np.linspace(a, b_, 80)
    import pregion as PR
    PR.ribbon('glint', P, cam, 3.0, add_glow_mat('glint_m', '#FFE6B8', 2.6, 0.75))
    R.glow_at('glint_head', P[52], cam, px=14.0, col='#FFF0CC', strength=5.0)
    P2 = city_flow(n_max=8, region=(60, 700, 1860, 1040), zmin=300, zmax=3500, per=18)
    check_streams(P2)


def kf08():
    """the month holds ten and two-thirds copies of people's text: the same rows stacked up the cloud's face"""
    global STRIPM
    STRIPM = strip_mat()
    obs, rowh = strip_rows(11, em_k=0.52, partial=2.0 / 3.0)
    info['rows'] = dict(n=10.67, row_h_m=round(rowh, 1))


def kf09():
    """the same words come round again and again: the rows seen raking along the cloud's south face, a token stream
    running along each row into the cloud"""
    global STRIPM
    STRIPM = strip_mat()
    CV = R.cloud_points(3)
    bot = float(CV[:, 2].min()); top = float(CV[:, 2].max())
    rowh = (top - bot) / 10.67
    ys = float(np.percentile(CV[:, 1], 3)) - 25.0
    paths = []
    for r in range(11):
        zc = bot + rowh * (r + 0.5)
        L_ = SNIP[:74] if r < 10 else SNIP[:49]
        D.text('rake%d' % r, L_, rowh * 0.5, np.array([-2150.0, ys, zc - rowh * 0.18]), np.array([-1.0, 0, 0]) * -1, np.array([0, 0, 1.0]), STRIPM, align_x='RIGHT')
        paths.append(np.linspace([-1700.0, ys - 8.0, zc + rowh * 0.42], [-2400.0, ys - 8.0, zc + rowh * 0.42], 60))
    R.tokens('rake_tok', paths, cam, co, per=14, strength=4.0, spx=2.2, lpx=34.0, spd=0.06, fade=(0.80, 0.95))


def kf10():
    """every token goes to work: streams from the cloud's base land on her skylights and on roofs across the city"""
    sky_pts = [np.array([x, 57.2, 25.6]) for x in (-16.0, -4.0, 8.0)]
    V, Fq = [], []
    for p in sky_pts:
        o = len(V); V += [p + d for d in (np.array([-0.7, 0, -0.35]), np.array([0.7, 0, -0.35]), np.array([0.7, 0.6, 0.15]), np.array([-0.7, 0.6, 0.15]))]
        Fq.append([o, o + 1, o + 2, o + 3])
    D.mesh('skylights', np.array(V), Fq, mat=A.mat_glow('skyl_m', '#FFD49A', strength=2.6))
    roofs = []
    for b in sorted(blds, key=lambda b: abs(((b['x0'] + b['x1']) / 2) + 300)):
        c = np.array([(b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, b['h'] + 1.0])
        u, v, z = cam.px(c)
        if 150 < z < 1200 and 120 < u < 1800 and 380 < v < 1000 and all(math.hypot(u - q[1], v - q[2]) > 120 for q in roofs):
            roofs.append((c, u, v))
        if len(roofs) >= 7:
            break
    u0, u1, bv = base_span()
    targets = [p for p in sky_pts] + [r[0] for r in roofs]
    tu = np.array([cam.px(t)[0] for t in targets])
    order = np.argsort(tu)
    du = np.linspace(u0 + 40, u1 - 40, len(targets))
    paths = []
    for rank, i in enumerate(order):
        s0 = cloud_base_dest(du[rank])
        t = targets[i]
        paths.append(K.bezier_pts(s0, s0 + (t - s0) * 0.35 + np.array([0, 0, -60.0]), t + np.array([0, 0, 120.0]), t, 90))
    paths = R.thin_streams(cam, paths, gap=12.0, keep_first=3)
    R.tokens('work', paths, cam, co, per=22, strength=5.5, spx=2.6, lpx=34.0, spd=0.05, fade=(0.0, 0.0) if False else (0.96, 0.99))
    R.glow_at('landing', np.array([p[-1] for p in paths]), cam, px=12.0, col='#FFD49A', strength=3.5)
    check_streams(paths)


WORDS = ['on my way', 'call you back', 'two coffees?', 'see you at six', 'turn left here', 'thank you!', 'dinner at 8',
         'love you', 'on the bus', 'meeting moved', 'happy birthday', 'just landed', 'almost home', 'need milk']


def kf15():
    """the single jobs multiply: speech leaves windows on both banks as tokens and becomes words, near large, far small"""
    srcs = window_sources((80, 600, 1840, 1000), 80, 1600, 30, spacing=110.0)
    placed, paths = [], []
    wi = 0
    for (p, u, v, z) in srcs:
        if wi >= len(WORDS):
            break
        top = p + np.array([0, 0, 26.0 + z * 0.02])
        em = float(np.clip(62.0 - z * 0.025, 30.0, 58.0))
        ob, em_m = B.text_aligned('word%d' % wi, WORDS[wi], cam, top + np.array([0, 0, z * 0.012]), em, CREAM)
        bpy.context.view_layer.update()
        bb = B.text_bbox(cam, ob)
        if bb[0] < 100 or bb[2] > 1820 or bb[1] < 60 or any(not (bb[2] + 20 < q[0] or bb[0] > q[2] + 20 or bb[3] + 16 < q[1] or bb[1] > q[3] + 16) for q in placed):
            bpy.data.objects.remove(ob)
            continue
        placed.append(bb)
        paths.append(K.bezier_pts(p, p + np.array([0, 0, 8.0]), top - np.array([0, 0, 6.0]), top - np.array([0, 0, 2.0]), 40))
        wi += 1
    info['words'] = len(placed)
    R.tokens('speech', paths, cam, co, per=8, strength=5.0, spx=2.2, lpx=20.0, spd=0.12, fade=(0.85, 0.97))
    R.glow_at('spk', np.array([q[0] for q in paths]), cam, px=7.0)
    check_streams(paths, 'speech_streams')


def kf16():
    """one stream does all of this: a trunk leaves the cloud's base and branches like a delta onto roofs"""
    u0, u1, bv = base_span()
    s0 = cloud_base_dest((u0 + u1) / 2 + 60)
    split = s0 + np.array([1500.0, -500.0, 0.0]); split[2] = 230.0
    roofs = []
    for b in blds:
        c = np.array([(b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, b['h'] + 1.0])
        u, v, z = cam.px(c)
        if 300 < z < 2400 and 100 < u < 1820 and 620 < v < 1020 and all(math.hypot(u - q[1], v - q[2]) > 110 for q in roofs):
            roofs.append((c, u, v))
    roofs = sorted(roofs, key=lambda q: q[1])[:14]
    trunk = K.bezier_pts(s0, s0 + np.array([0, 0, -60.0]), split + np.array([-300.0, 100.0, 60.0]), split, 50)
    su, sv, _ = cam.px(split)
    paths = []
    for (c, u, v) in sorted(roofs, key=lambda q: math.atan2(q[1] - su, q[2] - sv)):
        br = K.bezier_pts(split, split + (c - split) * 0.3 + np.array([0, 0, 20.0]), c + np.array([0, 0, 90.0]), c, 60)
        paths.append(np.concatenate([trunk, br[1:]]))
    sel = []
    for p in paths:          # branches must stay 12 px apart past the split
        a = np.stack(cam.px(p[60:-6])[:2], 1)
        if all(np.sqrt(((a[:, None] - np.stack(cam.px(q[60:-6])[:2], 1)[None]) ** 2).sum(-1)).min() >= 12.0 for q in sel):
            sel.append(p)
    R.tokens('delta', sel, cam, co, per=40, strength=5.0, spx=2.4, lpx=30.0, spd=0.035, fade=(0.96, 0.99))
    R.glow_at('delta_land', np.array([p[-1] for p in sel]), cam, px=10.0)
    info['delta'] = dict(branches=len(sel))


def kf17():
    """the thesis: the station's electron stream and the cloud's token stream feed the same block (the port office)"""
    x0, x1, y0, y1, ph = G.PORT_OFFICE
    prelit_po = R.prelit_boxes('portoffice', [(((x0 + x1) / 2, (y0 + y1) / 2, ph / 2), (x1 - x0, y1 - y0, ph), 0.0)], shade='#3E3856', sun='#E0A07E', roof='#5C5676')
    po = np.array([(x0 + x1) / 2, (y0 + y1) / 2, ph + 0.5])
    tops = [np.array([x, y, 26.0]) for (x, y) in R.FEED] + [po + np.array([0, 0, 2.0])]
    line = [np.array([-20.0, -760.0, 12.0])]
    for a, b_ in zip([line[0]] + tops[:-1], tops):
        for t in np.linspace(0, 1, 16)[1:]:
            p = a + (b_ - a) * t
            p[2] -= 4.0 * math.sin(math.pi * t)
            line.append(p)
    electron_line('electrons', np.array(line))
    u0, u1, bv = base_span()
    s0 = cloud_base_dest(u1 - 30)
    tok = R.arc(s0, po + np.array([0, 0, 3.0]), rise=0.10, n=120)
    R.tokens('thesis_tok', [tok], cam, co, per=60, strength=6.0, spx=2.6, lpx=34.0, spd=0.025, fade=(0.96, 0.99))
    R.glow_at('po_glow', po + np.array([0, 0, 3.0]), cam, px=22.0, col='#FFE0B0', strength=3.0)
    R.prelit_boxes('collier', [((300.0, -1160.0, 3.0), (14.0, 70.0, 7.0), 18.0), ((303.0, -1185.0, 10.0), (11.0, 10.0, 8.0), 18.0)], shade='#26243A', sun='#7A4E54', roof='#3A3850')
    check_streams([np.array(line), tok])


def kf18():
    """humanity and its machines at this scale: city, harbour, station, ships, the cloud, the coast running on"""
    R.prelit_boxes('ships', [((900.0, -900.0, 3.0), (12.0, 60.0, 6.0), 30.0), ((520.0, -620.0, 3.0), (10.0, 46.0, 5.0), 75.0),
                             ((1300.0, -400.0, 3.0), (14.0, 80.0, 7.0), 10.0)], shade='#26243A', sun='#7A4E54', roof='#3A3850')
    P = city_flow(n_max=10, region=(200, 600, 1700, 1000), zmin=600, zmax=4500, lift=90.0)
    check_streams(P)


def kf22():
    """time runs back: the streams climb away into a thinning cloud; one thread comes down into the 2017 window"""
    hw = np.array(HOUSE['hero_window']) + np.array([0, -0.4, 0])
    u0, u1, bv = base_span()
    s0 = cloud_base_dest(u1 - 40)
    th = K.bezier_pts(s0, s0 + np.array([600.0, -200.0, -120.0]), hw + np.array([30.0, -60.0, 160.0]), hw, 140)
    R.tokens('stay', [th], cam, co, per=50, strength=6.0, spx=2.6, lpx=34.0, spd=0.03, fade=(0.97, 0.995))
    R.glow_at('hw_glow', hw, cam, px=16.0, col='#FFD9A0', strength=3.0)
    P = city_flow(n_max=6, region=(60, 300, 1500, 900), zmin=200, zmax=2400, extra=[th], per=10)
    check_streams(P + [th])


def kf23():
    """the trail leads back to one window in 2017: the thread enters it"""
    hw = np.array(HOUSE['hero_window']) + np.array([0, 0.6, 0])
    D.mesh('office_in', np.array([(-1352.1, -7.2, 7.9), (-1350.9, -7.2, 7.9), (-1350.9, -7.2, 9.4), (-1352.1, -7.2, 9.4)]), [[0, 1, 2, 3]],
           mat=A.mat_glow('office_in_m', '#FFCF8E', strength=1.6))
    th = K.bezier_pts(hw + np.array([-40.0, -30.0, 70.0]), hw + np.array([-14.0, -16.0, 24.0]), hw + np.array([-1.2, -3.0, 2.0]), hw, 80)
    R.tokens('trail', [th], cam, co, per=40, strength=6.0, spx=2.4, lpx=26.0, spd=0.04, fade=(0.98, 0.999))
    R.glow_at('trail_glow', hw + np.array([0, -0.2, 0]), cam, px=40.0, col='#FFE2B0', strength=2.5)


def kf30():
    """today: the motes leave the 2017 window, carry a clean T over the old roofs and rise into the cloud reborn"""
    hw = np.array(HOUSE['hero_window'])
    Lm, s = probe()
    ob, loc, em_m, pl = R.place_text('T', 'T', cam, (1250, 110, 1800, 520), 260.0, 160.0, CREAM, Lmap=Lm, scale=s)
    TEXTS.append((ob, loc, em_m, 'T')); info['place'] = pl
    bb = B.text_bbox(cam, ob)
    tb = cam.pos + cam.ray((bb[0] + bb[2]) / 2, bb[3] + 30) * (260.0 / float(cam.ray((bb[0] + bb[2]) / 2, bb[3] + 30) @ cam.fwd))
    tt = cam.pos + cam.ray((bb[0] + bb[2]) / 2, bb[1] - 30) * (260.0 / float(cam.ray((bb[0] + bb[2]) / 2, bb[1] - 30) @ cam.fwd))
    up = K.bezier_pts(hw + np.array([0, -0.5, 0]), hw + np.array([0, -8.0, 30.0]), tb + np.array([0, 0, -40.0]), tb, 90)
    u0, u1, bv = base_span()
    up2 = K.bezier_pts(tt, tt + np.array([0, 0, 60.0]), cloud_base_dest((u0 + u1) / 2) + np.array([0, 0, -150.0]), cloud_base_dest((u0 + u1) / 2), 90)
    R.tokens('motes', [up, up2], cam, co, per=40, strength=5.5, spx=2.4, lpx=26.0, spd=0.04)
    up = np.concatenate([up, up2])      # one stream through the T (in at its foot, out at its head)
    up2 = up
    D.mesh('chat_win', np.array([(-1290.0, -8.4, 5.0), (-1288.8, -8.4, 5.0), (-1288.8, -8.4, 6.5), (-1290.0, -8.4, 6.5)]), [[0, 1, 2, 3]],
           mat=A.mat_glow('chat_m', '#CFE4F4', strength=2.0))
    check_streams([up])


def kf31():
    """one ability grows into another: one stream reaches the lane; from where it lands a second, branching flow grows
    along the streets to the roofs"""
    hw = np.array(HOUSE['hero_window'])
    land = np.array([-1350.0, -14.0, 3.0])
    u0, u1, bv = base_span()
    s0 = cloud_base_dest((u0 + u1) / 2 + 100)
    one = K.bezier_pts(s0, s0 + np.array([300.0, -200.0, -100.0]), land + np.array([0, -20.0, 140.0]), land, 140)
    R.tokens('next', [one], cam, co, per=56, strength=6.0, spx=2.6, lpx=32.0, spd=0.03)
    ground_paths = []
    for (ex, ey) in ((-1150.0, -20.0), (-1550.0, -25.0), (-1250.0, -180.0), (-1450.0, -190.0)):
        roof = None
        for b in blds:
            c = np.array([(b['x0'] + b['x1']) / 2, (b['y0'] + b['y1']) / 2, b['h'] + 1.0])
            if math.hypot(c[0] - ex, c[1] - ey) < 60:
                roof = c; break
        if roof is None:
            continue
        mid = np.array([(land[0] + roof[0]) / 2, (land[1] + roof[1]) / 2, 4.0])
        ground_paths.append(K.bezier_pts(land, mid, roof + np.array([0, 0, 30.0]), roof, 80))
    R.tokens('grow', ground_paths, cam, co, per=26, strength=4.5, spx=2.2, lpx=24.0, spd=0.05)
    R.glow_at('grow_land', np.array([land] + [p[-1] for p in ground_paths]), cam, px=10.0)
    check_streams([one] + ground_paths)


def kf32():
    """next-word prediction became agentic systems doing jobs: one kind of thread starts each job at the harbour"""
    targets = [np.array(HARB['crane_box']), np.array(HARB['trucks'][0]), np.array(HARB['screen']), np.array(HARB['roof'])]
    u0, u1, bv = base_span()
    tu = np.array([cam.px(t)[0] for t in targets])
    du = np.linspace(u0 + 60, u1 - 40, len(targets))
    paths = []
    for rank, i in enumerate(np.argsort(tu)):
        s0 = cloud_base_dest(du[rank])
        t = targets[i]
        paths.append(K.bezier_pts(s0, s0 + (t - s0) * 0.4 + np.array([0, 0, -40.0]), t + np.array([0, 0, 90.0]), t, 110))
    R.tokens('jobs', paths, cam, co, per=40, strength=5.5, spx=2.4, lpx=30.0, spd=0.035)
    R.glow_at('job_glow', np.array([p[-1] for p in paths]), cam, px=12.0)
    check_streams(paths)


def kf33():
    """from 2017 to today: her block near and lit, the river running back to the old town under the cloud"""
    P = city_flow(n_max=7, region=(60, 400, 1300, 900), zmin=300, zmax=3500, per=14)
    check_streams(P)


def kf36():
    """the open question: "river" rises over the real river"""
    Lm, s = probe()
    ob, loc, em_m, pl = R.place_text('river', 'river', cam, (140, 200, 1200, 760), 38.0, 112.0, CREAM, Lmap=Lm, scale=s)
    TEXTS.append((ob, loc, em_m, 'river')); info['place'] = pl


FRAMES = {2: kf02, 3: kf03, 4: kf04, 5: kf05, 6: kf06, 7: kf07, 8: kf08, 9: kf09, 10: kf10, 15: kf15, 16: kf16, 17: kf17,
          18: kf18, 22: kf22, 23: kf23, 30: kf30, 31: kf31, 32: kf32, 33: kf33, 36: kf36}
FRAMES[ID]()
R.quiet_stage(cam, [B.text_bbox(cam, t[0]) for t in TEXTS])
D.bloom(threshold=0.9, size=7, glare='BLOOM', strength=0.55)
info['build_s'] = round(time.time() - T0, 1)
R.render(k, info, TEXTS, blend='--blend' in sys.argv)
