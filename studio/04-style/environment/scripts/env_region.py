"""Region view in the spirit of concept KF20 (the industrial line): one power station inland, glowing feeder lines
running out to six towns, the hero town on the river's bend, a field pattern with hedgerows and woods, hills going
to haze, the bay on the right. No moon, one plant only (concepts.md: what we do not take from KF20).

Every placement is a stated rule with the fixed hash (no random generator):
  terrain   a 260 x 260 grid over 44 km; height = far hills (rising with distance north, value noise 2.6 km and
            900 m) + a coastal fall to the bay east of x = 5600 + 900 sin(y / 3300); fields = Voronoi cells (420 m)
            coloured from 6 muted dusk field tones by the cell's own random colour; hedgerows where the cell edge is
            near (dark lines); EnvPaint strokes on everything
  river     a ribbon 90 m wide on a meander: enters lower left, loops round the hero town, runs up and east to the bay
  woods     tree blobs (flattened icospheres 26-44 m) along the river (every 140 m, both banks, 70 % by hash) and in
            9 copses at fixed places
  towns     6 towns, each houses on a golden-angle spiral round its centre (count 26-90), gabled, a church with a spire;
            house walls lit by the rule h(town, house) < 0.42, so each town glows as a cluster; the hero town (on the
            bend) also has a warm pool of light where its feeder arrives (KF20's lit square)
  station   turbine hall, boiler house, two 150 m chimneys with red bands, a smoke plume of 14 blobs drifting east
  feeders   station -> each town: a polyline with two bends (perpendicular offsets by the hash), draped on the
            terrain 12 m up, a 9 m wide emissive ribbon (warm #FFB860, strength 5) with pylons every 600 m
python3.13 env_region.py [--pct 100]"""
import os
import sys
import math
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import env_paint as EP  # noqa: E402
import env_kit as K  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402

h = EP.h
S = E.S
LENS = 30.0
CAM = dict(pos=(-600.0, -10500.0, 2700.0), bearing=8.0, pitch=-13.5)
STATION = (-300.0, 1200.0)
HERO = (-1700.0, -3300.0)
TOWNS = [HERO, (-5400.0, 700.0), (2600.0, 300.0), (3200.0, 5600.0), (-3400.0, 6400.0), (4500.0, -2600.0)]
TOWN_N = [90, 46, 52, 34, 30, 60]


def vnoise2(x, y, cell, k):
    gx, gy = x / cell, y / cell
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = EP.hv(ix, iy, k), EP.hv(ix + 1, iy, k)
    c, d = EP.hv(ix, iy + 1, k), EP.hv(ix + 1, iy + 1, k)
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy


def coast_x(y):
    y = np.asarray(y, float)
    return 5600.0 + 900.0 * np.sin(y / 3300.0) + 500.0 * (vnoise2(y * 0 + 11.0, y, 1400.0, 9.0) - 0.5)


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    far = np.clip((y + 2000.0) / 14000.0, 0.0, 1.0)
    hz = (vnoise2(x, y, 2600.0, 1.0) - 0.3) * 90.0 + (vnoise2(x, y, 900.0, 2.0) - 0.5) * 30.0
    hills = far ** 1.6 * ((vnoise2(x, y, 3400.0, 3.0)) * 650.0 + vnoise2(x, y, 1300.0, 4.0) * 180.0)
    z = np.maximum(hz, 0.0) * 0.6 + hills + 8.0
    d = coast_x(y) - x
    fall = np.clip(d / 700.0, -1.0, 1.0)
    z = np.where(d < 700.0, z * np.clip(fall, 0, 1) - 40.0 * np.clip(-fall, 0, 1), z)
    return z


def river_path():
    """the meander as a polyline (x, y), 40 m steps"""
    ctrl = [(-9500.0, -5200.0), (-6500.0, -4700.0), (-4200.0, -4200.0), (-2600.0, -4400.0), (-900.0, -4000.0),
            (-400.0, -3000.0), (-1200.0, -2200.0), (-2300.0, -1600.0), (-1800.0, -500.0), (200.0, -200.0),
            (1800.0, -900.0), (3300.0, -600.0), (4600.0, 300.0), (6400.0, 500.0)]
    P = np.array(ctrl)
    # Catmull-Rom through the control points
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        L = np.linalg.norm(p2 - p1)
        n = max(2, int(L / 40.0))
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return np.array(out)


def terrain(mats):
    n = 260
    xs = np.linspace(-22000.0, 22000.0, n)
    ys = np.linspace(-9000.0, 30000.0, n)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = height(X, Y)
    # carve the river bed (3 m below the banks within 80 m of the path)
    rp = river_path()
    from scipy.spatial import cKDTree
    tr = cKDTree(rp)
    dd, _ = tr.query(np.stack([X.ravel(), Y.ravel()], -1))
    Z = Z - (np.clip(1.0 - dd / 200.0, 0, 1) * 6.0).reshape(Z.shape)
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1)
    F = []
    for i in range(n - 1):
        for j in range(n - 1):
            a = i * n + j
            F.append([a, a + n, a + n + 1, a + 1])
    ob = E.D.mesh('terrain', V, np.array(F, np.int32), mat=mats['fields'], smooth=True)
    return ob


def fields_mat():
    """field pattern as the base colour of EnvPaint: Voronoi cells (420 m) -> 6 dusk field tones; hedgerows dark"""
    def base(nt):
        N = nt.nodes
        tc = N.new('ShaderNodeTexCoord')
        # fields: Chebyshev Voronoi (square-ish cells, the patchwork of the paintings, not hexagons), cells 240 m,
        # stretched 1.7 x along the valley (x), so fields read as strips
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0 / 1.7, 1.0, 1.0)
        mp.inputs['Rotation'].default_value = (0.0, 0.0, 0.35)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.0 / 240.0
        vo.voronoi_dimensions = '2D'; vo.distance = 'CHEBYCHEV'
        nt.links.new(mp.outputs['Vector'], vo.inputs['Vector'])
        vd = N.new('ShaderNodeTexVoronoi'); vd.feature = 'DISTANCE_TO_EDGE'; vd.voronoi_dimensions = '2D'
        vd.distance = 'CHEBYCHEV'
        vd.inputs['Scale'].default_value = 1.0 / 240.0
        nt.links.new(mp.outputs['Vector'], vd.inputs['Vector'])
        sep = N.new('ShaderNodeSeparateColor'); nt.links.new(vo.outputs['Color'], sep.inputs[0])
        cr = N.new('ShaderNodeValToRGB'); r = cr.color_ramp; r.interpolation = 'CONSTANT'
        tones = ['#463C54', '#524458', '#3E3C50', '#4A4846', '#56485A', '#444640']
        r.elements[0].position = 0.0; r.elements[0].color = E.lin(tones[0])
        r.elements[1].position = 1.0 / 6; r.elements[1].color = E.lin(tones[1])
        for i in range(2, 6):
            el = r.elements.new(i / 6.0); el.color = E.lin(tones[i])
        nt.links.new(sep.outputs[0], cr.inputs[0])
        hedge = N.new('ShaderNodeMapRange'); hedge.interpolation_type = 'SMOOTHSTEP'
        hedge.inputs[1].default_value = 0.012; hedge.inputs[2].default_value = 0.035
        hedge.inputs[3].default_value = 0.40; hedge.inputs[4].default_value = 1.0
        nt.links.new(vd.outputs['Distance'], hedge.inputs[0])
        sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'
        nt.links.new(cr.outputs['Color'], sc.inputs[0]); nt.links.new(hedge.outputs[0], sc.inputs['Scale'])
        return sc.outputs['Vector']
    return E.paint_mat('fields', None, base_socket=base, key=(250.0, 14.0), lens=LENS, haze_scale=9.0,
                       Stroke_Px=20.0, Value_Jitter=0.09, Shadow_Tint=(0.62, 0.56, 0.80, 1.0))


def ribbon(name, P, width, zoff, mat, drape=True):
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-d[:, 1], d[:, 0]], -1)
    A = P + nrm * width / 2
    B = P - nrm * width / 2
    za = height(A[:, 0], A[:, 1]) + zoff if drape else np.full(len(A), zoff)
    zb = height(B[:, 0], B[:, 1]) + zoff if drape else np.full(len(B), zoff)
    V = np.concatenate([np.c_[A, za], np.c_[B, zb]])
    n = len(P)
    F = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
    return E.D.mesh(name, V, F, mat=mat)


def blobs(name, pts, mat, squash=0.7, sub=1):
    bm = bmesh.new()
    for (x, y, z, r) in pts:
        m = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        for v in m['verts']:
            v.co.x += x; v.co.y += y; v.co.z = v.co.z * squash + z
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.shade_smooth(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def main():
    pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
    T0 = time.time()
    sc = E.scene('region', spp=16, pct=pct)
    M = {}
    M['fields'] = fields_mat()
    P = lambda n, c, **kw: E.paint_mat(n, c, key=(250.0, 14.0), lens=LENS, **dict(dict(haze_scale=9.0), **kw))
    M['wood'] = P('wood', '#3E4038', Curved=1.0, Shadow_Tint=(0.62, 0.55, 0.85, 1.0), Value_Jitter=0.10, Stroke_Px=14.0)
    M['house'] = P('house', '#B8A4A8')
    M['roof'] = P('roof', '#5A4E64')
    M['hall'] = P('hall', '#8E8296')
    M['chim'] = P('chim', '#7A6E80')
    M['band'] = P('band', '#A05048')
    M['smoke'] = P('smoke', '#A696AE', Curved=1.0, Lit_Tint=(1.30, 1.08, 0.92, 1.0), Shadow_Tint=(0.66, 0.60, 0.84, 1.0), Terminator=0.52,
                   Value_Jitter=0.07, Stroke_Px=30.0, haze_scale=12.0)
    M['river'] = P('river', '#8E86B4', up=(0.0, 1.0, 0.0), Light_Mul=0.0, Light_Add=0.6, Value_Jitter=0.10)
    M['sea'] = P('sea', '#5E5886', up=(0.0, 1.0, 0.0), Light_Mul=0.0, Light_Add=0.55, Value_Jitter=0.08, Stroke_Px=34.0)
    M['lit'] = K.glow_mat('lit_win', '#FFC070', 7.0)
    M['feed'] = K.glow_mat('feeder', '#FFB860', 5.0)
    M['pool'] = K.glow_mat('pool', '#FFC47A', 2.2)
    M['iron'] = P('pylon', '#2E2A38')
    terrain(M)
    E.D.mesh('sea', np.array([(4000.0, -30000, 0.0), (40000, -30000, 0.0), (40000, 40000, 0.0), (4000.0, 40000, 0.0)]),
             [[0, 1, 2, 3]], mat=M['sea'])
    rp = river_path()
    ribbon('river', rp, 150.0, 0.8, M['river'])
    # woods: along the river every 140 m on both banks (70 % by hash), and 9 copses at fixed places
    tp = []
    d = np.gradient(rp, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    for i in range(0, len(rp), 3):
        for side in (1, -1):
            if h(i, side, 1.1) < 0.7:
                off = 80.0 + 90.0 * h(i, side, 2.2)
                p = rp[i] + side * off * np.array([-d[i, 1], d[i, 0]])
                if p[0] < coast_x(p[1]) - 300:
                    r = 26.0 + 18.0 * h(i, side, 3.3)
                    tp.append((p[0], p[1], float(height(p[0], p[1])) + r * 0.5, r))
    cps = [(-4200, -1500), (900, 2200), (-2500, 2600), (3000, 3200), (-6500, 3500), (1600, -2600), (-3600, -3600),
           (4200, 2000), (-900, 5200)]
    # a second ring of copses on a 2.2 km lattice (kept where the hash < 0.45 and away from towns and the coast)
    for gx in np.arange(-9000, 9000, 2200.0):
        for gy in np.arange(-5000, 14000, 2200.0):
            if h(gx, gy, 7.0) < 0.45 and gx < coast_x(gy) - 600 and min(math.hypot(gx - a, gy - b) for a, b in TOWNS) > 900:
                cps.append((gx + 600 * (h(gx, gy, 1.0) - 0.5), gy + 600 * (h(gx, gy, 2.0) - 0.5)))
    for j, (cx, cy) in enumerate(cps):
        for k in range(36):
            a = k * 2.39996 + j
            rr = 60.0 * math.sqrt(k + 0.5)
            x, y = cx + rr * math.cos(a), cy + rr * 0.7 * math.sin(a)
            r = 28.0 + 14.0 * h(j, k, 4.4)
            tp.append((x, y, float(height(x, y)) + r * 0.5, r))
    blobs('woods', tp, M['wood'])
    # towns
    mb = K.MB()
    lit_q = K.MB()
    for ti, ((cx, cy), n) in enumerate(zip(TOWNS, TOWN_N)):
        for k in range(n):
            a = k * 2.39996 + ti
            rr = 46.0 * math.sqrt(k + 1.0)
            x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
            z = float(height(x, y))
            w, dd, hh = 18.0 + 8.0 * h(ti, k, 1.0), 13.0 + 5.0 * h(ti, k, 2.0), 11.0 + 6.0 * h(ti, k, 3.0)
            lit = h(ti, k, 5.5) < 0.42
            mb.box('house', x - w / 2, x + w / 2, y - dd / 2, y + dd / 2, z - 2, z + hh, 'nwet')
            (lit_q if lit else mb).box('lit' if lit else 'house', x - w / 2 - 0.05, x + w / 2 + 0.05, y - dd / 2 - 0.05,
                                       y - dd / 2, z + 1.0, z + hh - 1.0, 's')
            mb.quad('roof', (x - w / 2 - 0.6, y - dd / 2 - 0.6, z + hh), (x + w / 2 + 0.6, y - dd / 2 - 0.6, z + hh),
                    (x + w / 2 + 0.6, y, z + hh + dd * 0.55), (x - w / 2 - 0.6, y, z + hh + dd * 0.55))
            mb.quad('roof', (x + w / 2 + 0.6, y + dd / 2 + 0.6, z + hh), (x - w / 2 - 0.6, y + dd / 2 + 0.6, z + hh),
                    (x - w / 2 - 0.6, y, z + hh + dd * 0.55), (x + w / 2 + 0.6, y, z + hh + dd * 0.55))
        # church: nave and spire at the centre
        z = float(height(cx, cy))
        mb.box('house', cx - 9, cx + 9, cy - 5, cy + 5, z - 2, z + 14, 'all')
        mb.box('house', cx + 9, cx + 15, cy - 3, cy + 3, z - 2, z + 30, 'all')
        mb.tri('roof', (cx + 9, cy - 3, z + 30), (cx + 15, cy - 3, z + 30), (cx + 12, cy, z + 52))
        mb.tri('roof', (cx + 15, cy + 3, z + 30), (cx + 9, cy + 3, z + 30), (cx + 12, cy, z + 52))
        mb.tri('roof', (cx + 15, cy - 3, z + 30), (cx + 15, cy + 3, z + 30), (cx + 12, cy, z + 52))
        mb.tri('roof', (cx + 9, cy + 3, z + 30), (cx + 9, cy - 3, z + 30), (cx + 12, cy, z + 52))
    mb.build('town', M)
    lit_q.build('townlit', M)
    # the hero town's lit square where its feeder arrives
    hz = float(height(*HERO))
    ring = [(HERO[0] + 60.0 * math.cos(a), HERO[1] + 40.0 * math.sin(a), hz + 1.0) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    E.D.mesh('pool', np.array([(HERO[0], HERO[1], hz + 1.0)] + ring), [[0, i + 1, (i + 1) % 24 + 1] for i in range(24)], mat=M['pool'])
    # the station
    sx, sy = STATION
    sz = float(height(sx, sy))
    st = K.MB()
    # the station is drawn 1.8 x (the region view is a map-like picture; at 12 km a true 150 m stack is 10 px)
    st.box('hall', sx - 130, sx + 130, sy - 55, sy + 55, sz - 3, sz + 60, 'all')
    st.box('hall', sx - 70, sx + 40, sy + 55, sy + 125, sz - 3, sz + 95, 'all')
    st.box('lit', sx - 110, sx + 110, sy - 55.3, sy - 54.9, sz + 14, sz + 26, 's')
    for (cxx, cyy) in ((sx - 45, sy + 90), (sx + 10, sy + 90)):
        r = 13.0
        for kk in range(10):
            a0, a1 = kk * 2 * math.pi / 10, (kk + 1) * 2 * math.pi / 10
            for (z0, z1, mat) in ((sz, sz + 245, 'chim'), (sz + 245, sz + 270, 'band')):
                st.quad(mat, (cxx + r * math.cos(a0), cyy + r * math.sin(a0), z0), (cxx + r * math.cos(a1), cyy + r * math.sin(a1), z0),
                        (cxx + r * 0.85 * math.cos(a1), cyy + r * 0.85 * math.sin(a1), z1), (cxx + r * 0.85 * math.cos(a0), cyy + r * 0.85 * math.sin(a0), z1))
    st.build('station', M)
    # smoke: 14 blobs rising from the chimneys and drifting east, growing (radius 18 -> 95 m)
    sm = []
    # 11 billows per stack, spaced so neighbours overlap by about a third (v1's 26 overlapping blobs fused into one
    # white sausage); each billow rides the wind east and swells; a side puff every second billow, offset by the hash
    for j, off in enumerate((-45.0, 10.0)):
        for k in range(11):
            t = k / 10.0
            r = 28 + 150 * t ** 0.8
            x, y, z = sx + off + 700 * t ** 1.5 + 40 * j * t, sy + 90 + 90 * t, sz + 290 + 760 * t ** 0.85
            sm.append((x, y, z, r))
            if k % 2 == 1:
                a = 6.28 * h(j, k, 3.0)
                sm.append((x + 0.7 * r * math.cos(a), y + 0.5 * r * math.sin(a), z + 0.3 * r, r * 0.6))
    blobs('smoke', sm, M['smoke'], squash=0.9, sub=2)
    # feeders and pylons
    pyl = K.MB()
    for ti, (cx, cy) in enumerate(TOWNS):
        a = np.array([sx, sy]); b = np.array([cx, cy])
        dv = b - a
        L = np.linalg.norm(dv)
        nv = np.array([-dv[1], dv[0]]) / L
        c1 = a + dv * 0.33 + nv * (h(ti, 1.7) - 0.5) * 0.25 * L
        c2 = a + dv * 0.66 + nv * (h(ti, 2.9) - 0.5) * 0.25 * L
        pts = []
        for (p0, p1) in ((a, c1), (c1, c2), (c2, b)):
            seg = np.linalg.norm(p1 - p0)
            for t in np.linspace(0, 1, max(2, int(seg / 60.0)), endpoint=False):
                pts.append(p0 + (p1 - p0) * t)
        pts.append(b)
        pts = np.array(pts)
        # a light smoothing of the bends (3-tap average)
        pts[1:-1] = (pts[:-2] + pts[1:-1] * 2 + pts[2:]) / 4
        ribbon('feeder_%d' % ti, pts, 11.0 if ti == 0 else 8.0, 14.0, M['feed'])
        cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        for s_ in np.arange(300.0, cum[-1] - 200, 600.0):
            i = np.searchsorted(cum, s_)
            x, y = pts[i]
            z = float(height(x, y))
            pyl.box('iron', x - 2, x + 2, y - 2, y + 2, z, z + 26, 'swen')
    pyl.build('pylons', M)
    c = S.D.Cam(CAM['pos'], CAM['bearing'], CAM['pitch'], LENS)
    S.D.camera(c, clip=(1.0, 2.0e5))
    # comp: Fog Glow for the lights and feeders, then the paint finish
    ng = E.comp_tree(sc)
    rl = ng.nodes.new('CompositorNodeRLayers')
    fg = ng.nodes.new('CompositorNodeGlare'); fg.inputs['Type'].default_value = 'Fog Glow'
    fg.inputs['Threshold'].default_value = 1.0; fg.inputs['Size'].default_value = 7; fg.inputs['Strength'].default_value = 0.9
    ng.links.new(rl.outputs['Image'], fg.inputs['Image'])
    out = E.paint_finish(ng, fg.outputs['Image'], 4.0)
    go = ng.nodes.new('NodeGroupOutput'); ng.links.new(out, go.inputs[0])
    print('BUILD %.1f s' % (time.time() - T0), flush=True)
    E.render(os.path.join(E.RENDERS, 'region.png'), label='region')
    if '--save' in sys.argv:
        E.save_blend(os.path.join(E.BLEND, 'region.blend'))


if __name__ == '__main__':
    main()
