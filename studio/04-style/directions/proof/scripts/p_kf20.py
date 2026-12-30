"""Proof KF20 v2 (film 76.4 s, line 25 first half "If the industrial revolution multiplied humanity's physical power,").
The region at night (colour script act 3: blue hour into night), from 7 km over the land. Two of the three power
stations are in frame (ours on the coast south of the harbour, right; the inland one on the river, left, 16 % inside
the frame), each a hot white core with red-tipped stacks and a big steam plume lit from below by the works: the
"industrial". Their power lines run along the roads (an electric web that follows the road network, a tree out from
each station, never crossing), dim until "multiplied" (75.85-76.37), when a wave runs out along them from each station
and the towns come up behind it; at the key (76.4) it has reached the last town. Villages and farms sit along the
roads (no uniform scatter). The one cloud (v3) hangs over our city, moonlit, lifted: its moon shadow lies on the land
under it. The coast is drawn in the shader from a signed distance (smooth, no steps); the sea holds the sky's colour.
The move (moving test 2): 60 frames, 75.40-77.37 film, a dolly forward in depth at 420 m/s and 25 m/s down, the key at
frame 31.
usage: python3.13 p_kf20.py still [pct] [spp] [film_t]
       python3.13 p_kf20.py move [pct] [spp] [first last]     (frames under frames/kf20/, timings logged)"""
import sys
import os
import math
import time
import json
import heapq
import numpy as np
import bpy
from mathutils import Matrix
import pkit as K
import pcloud as PC
import pregion as PR

D, L, A, B, G = K.D, K.L, K.A, K.B, K.G
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
pct = int(sys.argv[2]) if len(sys.argv) > 2 else 100
spp = int(sys.argv[3]) if len(sys.argv) > 3 else 16
TF = float(sys.argv[4]) if (len(sys.argv) > 4 and MODE == 'still') else 76.4
t0 = time.time()
sc = K.scene('P_KF20', spp=spp, glossy=1, transparent=8, pct=pct, blur=(MODE == 'move'))
NF, F_KEY = 60, 31
T_KEY = 76.4


def film_t(f):
    return T_KEY + (f - F_KEY) / K.FPS


# ---------------------------------------------------------------- camera: moved 3 km west and 4 km back (v2) so the inland
# station sits well inside the frame's left edge and ours 10 % inside the right; 30 mm; the dolly in depth for the move
CP = np.array([-12000.0, -30000.0, 7000.0])
KB, KPT, LENS = 356.5, -10.0, 30.0
SPD, SINK = 420.0, 25.0


def cam_at(f):
    t = film_t(f) - T_KEY
    c0 = D.Cam(CP, KB, KPT, LENS)
    fh = np.array([c0.fwd[0], c0.fwd[1], 0.0]); fh /= np.linalg.norm(fh)
    return D.Cam(CP + fh * SPD * t - np.array([0, 0, SINK * t]), KB, KPT, LENS)


cam = D.Cam(CP, KB, KPT, LENS)
co = D.camera(cam, clip=(10.0, 7.0e5))
# v3 (moving test 3): the region move on the layout's own path and timing (keys3 KF19 -> KF20 -> KF21, path3's Hermite
# path and PCHIP image-travel timing), re-anchored on this key's framing (pregion.layout_region_cams): film 75.40-77.37
_LC = PR.layout_region_cams([film_t(f) for f in range(1, NF + 1)], dict(pos=CP, bearing=KB, pitch=KPT, lens=LENS))
CAMS = [D.Cam(p_, b_, q_, l_) for (p_, b_, q_, l_) in _LC]
sc.frame_start, sc.frame_end = 1, NF
if MODE == 'control':
    # v3: the wave's timing measured apart from the move: the key camera held, film time animated (frames/kf20_control)
    sc.render.use_motion_blur = False
if MODE == 'move':
    for f in range(1, NF + 1):
        c = CAMS[f - 1]
        R, U, Fw, p = c.right, c.up, c.fwd, c.pos
        co.matrix_world = Matrix(((R[0], U[0], -Fw[0], p[0]), (R[1], U[1], -Fw[1], p[1]), (R[2], U[2], -Fw[2], p[2]), (0, 0, 0, 1)))
        co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
        co.data.lens = c.lens; co.data.keyframe_insert('lens', frame=f)
    sc.frame_set(F_KEY)
R_EFF = 4.0 * L.R_EARTH            # the drop at four earth radii: the horizon reads flat, as from a few km up


def curv(X, Y):
    return ((X - CP[0]) ** 2 + (Y - CP[1]) ** 2) / (2 * R_EFF)


# ---------------------------------------------------------------- colour script act 3 (G7): blue hour into night
# a blue sky with a thin, muted remnant of the afterglow on the horizon (no longer the lilac-orange of act 1)
D.world_gradient([(-8, '#1E2240'), (-2.0, '#4A4A70'), (-0.6, '#8A7890'), (0.6, '#6E6A92'), (3, '#464E82'), (9, '#2E3668'), (22, '#1E2452'),
                  (50, '#141838'), (80, '#0E1028')], az=(300.0, 2.5, '#B88A84', 0.40))
A.PAL['haze_cool'] = '#252A4C'
A.PAL['haze_warm'] = '#3E3858'
A.GLOW_B = 300.0
A.haze_group(D_m=95000.0, start=0.0, maxf=0.97)

# ---------------------------------------------------------------- terrain and sea in one mesh (polar grid round the camera)
rs = np.geomspace(6000.0, 420000.0, 700)
az = np.radians(np.linspace(KB - 42, KB + 42, 1000))
R_, AZ = np.meshgrid(rs, az, indexing='ij')
X = CP[0] + R_ * np.sin(AZ); Y = CP[1] + R_ * np.cos(AZ)


def coast_sd(x, y):
    """a signed distance-like field (m), positive at sea: the open coast and the northern bay (dlayout's rules)"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    s_open = x - L.coast_x(y)
    sy = 8000.0 + np.maximum(0, -x + 40) * math.tan(math.radians(22)) + 900 * np.sin(x / 5200.0)
    ny = 34000.0 + 3000 * np.sin(x / 9000.0) - np.maximum(0, -x - 4000) * 0.45
    xin = -17000 + 2500 * np.sin(y / 4000.0)
    s_bay = np.minimum(np.minimum(y - sy, ny - y), x - xin)
    return np.maximum(s_open, s_bay)


def ground_z(x, y):
    """the land's height easing to sea level over its last 600 m to the coast (no cliff at the shore)"""
    return np.maximum(L.terrain(x, y) * np.clip(-coast_sd(x, y) / 600.0, 0, 1), 1.0)


SD = coast_sd(X, Y)
Zt = L.terrain(X, Y)
Z = np.where(SD > 0, 0.5, ground_z(X, Y)) - curv(X, Y)
nr, na = X.shape
V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
idx = np.arange(nr * na).reshape(nr, na)
Fq = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
dr = np.gradient(R_, axis=0)
dzr = np.gradient(Zt, axis=0) / dr
moon = np.array([math.sin(math.radians(120)) * 0.6, math.cos(math.radians(120)) * 0.6, 0.8]); moon /= np.linalg.norm(moon)
# the land (v2): a lighter blue-slate (A's value, the night's hue), slopes facing the moon a step lighter, broad fields
land = D.lin3('#171A30'); land_lit = D.lin3('#272B4A')
# v3 (review-proof-v2 KF20 fix 2: "the bottom half is empty"): shaded relief from the terrain's true gradient in both
# directions under the moon (slopes exaggerated 6x so the gentle land reads: mid relief 2-4 % in the lower frame), a
# faint patchwork of fields (value steps on a 1.1 km field noise), and the broad value washes
_dzdr = np.gradient(Zt, axis=0) / np.gradient(R_, axis=0)
_dzda = np.gradient(Zt, axis=1) / np.maximum(np.gradient(AZ, axis=1) * R_, 1.0)
_er = np.stack([np.sin(AZ), np.cos(AZ)], -1); _ea = np.stack([np.cos(AZ), -np.sin(AZ)], -1)
gx_ = (_dzdr[..., None] * _er + _dzda[..., None] * _ea)[..., 0]; gy_ = (_dzdr[..., None] * _er + _dzda[..., None] * _ea)[..., 1]
EXAG = 14.0
nrm_ = np.stack([-EXAG * gx_, -EXAG * gy_, np.ones_like(gx_)], -1); nrm_ /= np.linalg.norm(nrm_, axis=-1, keepdims=True)
hs_ = np.clip(nrm_ @ moon, 0, 1)
mlit = np.clip((hs_ - np.median(hs_)) * 3.0 + 0.5, 0, 1)
col = land[None] * (1 - mlit.ravel()[:, None]) + land_lit[None] * mlit.ravel()[:, None]
vn = L.value_noise(X, Y, 4200.0, 2.0) * 0.6 + L.value_noise(X, Y, 1300.0, 3.0) * 0.4
fields = np.floor(L.value_noise(X, Y, 1100.0, 5.0) * 5.0) / 5.0
col = col * (0.80 + 0.40 * vn.ravel()[:, None]) * (0.93 + 0.14 * fields.ravel()[:, None])
# the cloud's moon shadow on the land (it shows the cloud hangs in the air: the gap between its base and its shadow)
CVm, CTm, CHm, CAOm = PC.mesh_arrays()
CLOUD_LIFT = float(os.environ.get('K20LIFT', '1400'))     # v3: 1400 m: its floor clears both the city's glow and the far coast's edge behind it (1000 m sat on that edge)
foot = CVm[CVm[:, 2] < K.CBASE + 200]
tt_ = (foot[:, 2] + CLOUD_LIFT - 30.0) / moon[2]
sh_xy = foot[:, :2] - moon[None, :2] * tt_[:, None]
sh_c = sh_xy.mean(0)
sh_r = float(np.percentile(np.linalg.norm(sh_xy - sh_c, axis=1), 92))
dsh = np.hypot(X.ravel() - sh_c[0], Y.ravel() - sh_c[1]) / sh_r
shadow = np.clip((1.25 - dsh) / 0.5, 0, 1)
shadow = shadow * shadow * (3 - 2 * shadow)
col = col * (1 - 0.45 * shadow[:, None])
sdv = SD.ravel().astype(np.float32)


def mat_land_sea(name):
    """land: the per-vertex painted colour; sea: the sky's mirror (glossy, one bounce) over a sky-coloured tint, by a
    smooth step on the interpolated coast field (sd): the coastline falls inside faces, so it is smooth (no steps)"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N = nt.nodes; Lk = nt.links.new
    ac = N.new('ShaderNodeAttribute'); ac.attribute_name = 'col'
    hz = N.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']; Lk(ac.outputs['Color'], hz.inputs['Color'])
    el = N.new('ShaderNodeEmission'); Lk(hz.outputs[0], el.inputs['Color'])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.14; gl.inputs['Color'].default_value = (0.80, 0.82, 0.95, 1)
    ew = N.new('ShaderNodeEmission'); ew.inputs['Color'].default_value = D.lin('#343C6C'); ew.inputs['Strength'].default_value = 1.0
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk(lw.outputs['Fresnel'], inv.inputs[1])
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.45; Lk(inv.outputs[0], mm.inputs[0])
    mw = N.new('ShaderNodeMixShader'); Lk(mm.outputs[0], mw.inputs[0]); Lk(gl.outputs[0], mw.inputs[1]); Lk(ew.outputs[0], mw.inputs[2])
    asd = N.new('ShaderNodeAttribute'); asd.attribute_name = 'sd'
    st = N.new('ShaderNodeMapRange'); st.interpolation_type = 'SMOOTHSTEP'; st.inputs[1].default_value = -12.0; st.inputs[2].default_value = 12.0
    Lk(asd.outputs['Fac'], st.inputs[0])
    mx = N.new('ShaderNodeMixShader'); Lk(st.outputs[0], mx.inputs[0]); Lk(el.outputs[0], mx.inputs[1]); Lk(mw.outputs[0], mx.inputs[2])
    o = N.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


D.mesh('terrain', V, Fq, mat=mat_land_sea('landsea'), pattrs={'col': col.astype(np.float32), 'sd': sdv})
RVt, RFt = [], []
for i in range(len(L.RIVERS)):
    xs = np.linspace(-160000, 2000, 2600)
    ys = L.river_path(i, xs)
    land_ = coast_sd(xs, ys) < -60
    xs, ys = xs[land_], ys[land_]
    if len(xs) < 2:
        continue
    t = np.stack([np.gradient(xs), np.gradient(ys)], 1); t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    dist = np.hypot(xs - CP[0], ys - CP[1])
    near_ = dist < 85000.0                     # v3: no river past 85 km (they read as faint grey map lines in the far band)
    xs, ys, dist = xs[near_], ys[near_], dist[near_]
    if len(xs) < 2:
        continue
    wdt = np.maximum(120.0, dist * 1.5 / cam.fpx)
    zs = ground_z(xs, ys) - curv(xs, ys) + 3.0
    o = len(RVt)
    for k in range(len(xs)):
        RVt.append((xs[k] - nrm[k, 0] * wdt[k], ys[k] - nrm[k, 1] * wdt[k], zs[k]))
        RVt.append((xs[k] + nrm[k, 0] * wdt[k], ys[k] + nrm[k, 1] * wdt[k], zs[k]))
    for k in range(len(xs) - 1):
        a = o + 2 * k
        RFt.append([a, a + 2, a + 3, a + 1])
# v3: two stated tributary streams through the near land (pregion.TRIBS), widening downstream, catching the sky
for P_ in PR.trib_polylines():
    xs, ys = P_[:, 0], P_[:, 1]
    land_ = coast_sd(xs, ys) < -60
    xs, ys = xs[land_], ys[land_]
    t = np.stack([np.gradient(xs), np.gradient(ys)], 1); t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    dist = np.hypot(xs - CP[0], ys - CP[1])
    wdt = np.maximum(np.linspace(60.0, 140.0, len(xs)), dist * 1.3 / cam.fpx)
    zs = ground_z(xs, ys) - curv(xs, ys) + 3.0
    o = len(RVt)
    for k in range(len(xs)):
        RVt.append((xs[k] - nrm[k, 0] * wdt[k], ys[k] - nrm[k, 1] * wdt[k], zs[k]))
        RVt.append((xs[k] + nrm[k, 0] * wdt[k], ys[k] + nrm[k, 1] * wdt[k], zs[k]))
    for k in range(len(xs) - 1):
        a = o + 2 * k
        RFt.append([a, a + 2, a + 3, a + 1])
D.mesh('rivers', np.array(RVt), RFt, mat=A.mat_water('riverw', tint='#3A4278', rough=0.12, mix_e=0.45))

# ---------------------------------------------------------------- towns, roads, the road graph
T = L.towns()
TP = np.array([(t[0], t[1]) for t in T]); TS = np.array([t[2] for t in T])
RD = L.roads(T)
EDG = []                        # (a, b, polyline (n,2))
for (pts, s_) in RD:
    ia = int(np.argmin(np.hypot(*(TP - pts[0]).T))); ib = int(np.argmin(np.hypot(*(TP - pts[-1]).T)))
    EDG.append((ia, ib, pts))
STATIONS = [(-90.0, -806.0), (-27000.0, float(L.river_path(0, -27000.0)) - 1500.0)]
ST_ALL = STATIONS + [(float(L.coast_x(-31000.0)) - 2600.0, -33500.0)]      # the third (behind the camera) keeps its cell
T_IND, T_MUL0, T_MUL1 = 74.63, 75.85, 76.37
owner = np.argmin(np.stack([np.hypot(TP[:, 0] - sx, TP[:, 1] - sy) for (sx, sy) in ST_ALL], 1), 1)

# the power lines: from each station a short line to its nearest town, then a shortest-path tree over the roads to the
# towns it feeds (its cell); each line runs 220 m beside its road (the road's lamps and the line stay apart, and it
# curves as the road does); a line that would cross another, or pass over the cloud on screen, is left out, never bent
adj = {}
for ei, (a, b, pts) in enumerate(EDG):
    ln = float(np.sum(np.hypot(*np.diff(pts, axis=0).T)))
    adj.setdefault(a, []).append((b, ei, ln)); adj.setdefault(b, []).append((a, ei, ln))
lines = []                      # (polyline (n,2), net distance at each point (n,), station)
for si, (sx, sy) in enumerate(STATIONS):
    cell = set(np.where(owner == si)[0].tolist())
    dd_ = np.hypot(TP[:, 0] - sx, TP[:, 1] - sy) + np.where(np.isin(np.arange(len(TP)), list(cell)), 0, 1e9)
    t0_ = int(np.argmin(dd_))
    d0 = float(np.hypot(TP[t0_, 0] - sx, TP[t0_, 1] - sy))
    ns = max(4, int(d0 / 250))
    spur = np.stack([np.linspace(sx, TP[t0_, 0], ns), np.linspace(sy, TP[t0_, 1], ns)], 1)
    keep_s = np.hypot(spur[:, 0] - TP[t0_, 0], spur[:, 1] - TP[t0_, 1]) > 500
    if keep_s.sum() >= 2:
        lines.append((spur[keep_s], np.linspace(0, d0, ns)[keep_s], si))
    dist_ = {t0_: d0}; prev = {}
    hq = [(d0, t0_)]
    while hq:
        d, u = heapq.heappop(hq)
        if d > dist_.get(u, 1e18) or d > 70000:
            continue
        for (v, ei, ln) in adj.get(u, []):
            if v not in cell or TS[v] < 0.18:
                continue
            nd = d + ln
            if nd < dist_.get(v, 1e18):
                dist_[v] = nd; prev[v] = (u, ei); heapq.heappush(hq, (nd, v))
    for v, (u, ei) in sorted(prev.items()):
        a, b, pts = EDG[ei]
        P = pts if a == u else pts[::-1]
        seg = np.hypot(*np.diff(P, axis=0).T)
        cum = np.concatenate([[0], np.cumsum(seg)])
        tg = np.gradient(P, axis=0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
        offv = np.stack([-tg[:, 1], tg[:, 0]], 1) * 220.0
        keep = (cum > 600) & (cum < cum[-1] - 600)          # the line meets the town's edge, not its centre
        if keep.sum() < 3:
            continue
        lines.append(((P + offv)[keep], dist_[u] + cum[keep], si))
CVk = CVm + np.array([0, 0, -float(curv(K.CC[0], K.CC[1]))])
keepL = []
n_drop_cloud = n_drop_cross = 0
for i, (P, nd, si) in enumerate(lines):
    z = ground_z(P[:, 0], P[:, 1]) - curv(P[:, 0], P[:, 1]) + 40.0
    over = False
    for c in (CAMS[0], cam, CAMS[-1]):
        cu_, cv_, _ = c.px(CVk)
        u, v, zc = c.px(np.concatenate([P, z[:, None]], 1))
        if np.any((u > cu_.min() - 10) & (u < cu_.max() + 10) & (v > cv_.min() - 10) & (v < cv_.max() + 14) & (zc > 0)):
            over = True
    if over:
        n_drop_cloud += 1
        continue
    if any(K.seg_cross(P, lines[j][0]) for j in keepL):
        n_drop_cross += 1
        continue
    keepL.append(i)
lines = [lines[i] for i in keepL]
MAXND = max(float(nd.max()) for (P, nd, si) in lines)
# v3 (moving test 3 / review-proof-v2 section 7): the wave leaves the stations at the onset of "multiplied" (75.85) and
# its front runs out along the lines for 0.95 s (28 frames) to the farthest town, a bright leading edge on each line,
# the towns coming up in order of their distance as it passes; the far towns beyond the web rise later (below)
T_WAVE = 0.95                 # v3b: 0.95 s (0.62 measured 7-11 frames of visible travel on the held camera)
WAVE_V = MAXND / T_WAVE


def film_value(mat, name='T'):
    """a Value node holding the film time: keyed at frames 1 and 60 with linear interpolation for the move, set once
    for a still"""
    vn_ = mat.node_tree.nodes.new('ShaderNodeValue'); vn_.name = name
    if MODE in ('move', 'control'):
        for f in (1, NF):
            vn_.outputs[0].default_value = film_t(f)
            vn_.outputs[0].keyframe_insert('default_value', frame=f)
        try:
            for fc in mat.node_tree.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
        except Exception:
            pass
    else:
        vn_.outputs[0].default_value = TF
    return vn_.outputs[0]


def mat_wave_line(name):
    """one warm 2 px stroke per power line (pregion.ribbon), dimmer than the road lamps: faint before the wave, a bright
    leading edge as the front passes (arrival time 'tr' per point), steady behind it"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N_ = nt.nodes; Lk = nt.links.new
    T_ = film_value(m)
    atr = N_.new('ShaderNodeAttribute'); atr.attribute_name = 'tr'
    x = N_.new('ShaderNodeMath'); x.operation = 'SUBTRACT'; Lk(T_, x.inputs[0]); Lk(atr.outputs['Fac'], x.inputs[1])
    lit = N_.new('ShaderNodeMapRange'); lit.interpolation_type = 'SMOOTHSTEP'; lit.inputs[1].default_value = -0.01; lit.inputs[2].default_value = 0.08
    Lk(x.outputs[0], lit.inputs[0])
    xs_ = N_.new('ShaderNodeMath'); xs_.operation = 'DIVIDE'; xs_.inputs[1].default_value = 0.07; Lk(x.outputs[0], xs_.inputs[0])
    sq = N_.new('ShaderNodeMath'); sq.operation = 'MULTIPLY'; Lk(xs_.outputs[0], sq.inputs[0]); Lk(xs_.outputs[0], sq.inputs[1])
    ng = N_.new('ShaderNodeMath'); ng.operation = 'MULTIPLY'; ng.inputs[1].default_value = -1.0; Lk(sq.outputs[0], ng.inputs[0])
    edge = N_.new('ShaderNodeMath'); edge.operation = 'EXPONENT'; Lk(ng.outputs[0], edge.inputs[0])
    k1 = N_.new('ShaderNodeMath'); k1.operation = 'MULTIPLY_ADD'; k1.inputs[1].default_value = 0.40; k1.inputs[2].default_value = 0.14
    Lk(lit.outputs[0], k1.inputs[0])
    k2 = N_.new('ShaderNodeMath'); k2.operation = 'MULTIPLY_ADD'; k2.inputs[1].default_value = 1.7; Lk(edge.outputs[0], k2.inputs[0]); Lk(k1.outputs[0], k2.inputs[2])
    hz = N_.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']
    rgb = N_.new('ShaderNodeRGB'); rgb.outputs[0].default_value = D.lin('#FFC48C'); Lk(rgb.outputs[0], hz.inputs['Color'])
    e = N_.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color']); Lk(k2.outputs[0], e.inputs['Strength'])
    al = N_.new('ShaderNodeMath'); al.operation = 'MULTIPLY_ADD'; al.use_clamp = True; al.inputs[1].default_value = 0.6; al.inputs[2].default_value = 0.40
    Lk(lit.outputs[0], al.inputs[0])
    al2 = N_.new('ShaderNodeMath'); al2.operation = 'ADD'; al2.use_clamp = True; Lk(al.outputs[0], al2.inputs[0]); Lk(edge.outputs[0], al2.inputs[1])
    tr = N_.new('ShaderNodeBsdfTransparent')
    mx = N_.new('ShaderNodeMixShader'); Lk(al2.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N_.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


# v3 (review-proof-v2 KF20 fix 2): a rail line from each station into its hinterland (the inland one along its river's
# north bank, ours along the coast inland of the towns), one dim 1.5 px stroke with signal lamps every 2.5 km and a lit
# yard at the station
mrail = A.mat_glow('rail', '#8E90AE', strength=0.42, haze_scale=1.0)     # cool grey: never read as a second power line
RAIL_L = []
for si, (sx, sy) in enumerate(STATIONS):
    if si == 1:
        xs = np.linspace(sx - 400.0, sx - 42000.0, 300)
        ys = L.river_path(0, xs) + 3600.0 + 400.0 * np.sin(xs / 7000.0)
    else:
        ys = np.linspace(sy - 300.0, sy - 40000.0, 300)
        xs = L.coast_x(ys) - 3200.0 - 600.0 * np.sin(ys / 6000.0)
    ok_ = coast_sd(xs, ys) < -400
    xs, ys = xs[ok_], ys[ok_]
    zz = ground_z(xs, ys) - curv(xs, ys) + 25.0
    PR.ribbon(f'rail{si}', np.stack([xs, ys, zz], 1), cam, 1.5, mrail)
    RAIL_L.append(np.stack([xs, ys, zz], 1))
mw = mat_wave_line('web')
for li, (P, nd, si) in enumerate(lines):
    zz = ground_z(P[:, 0], P[:, 1]) - curv(P[:, 0], P[:, 1]) + 40.0
    PR.ribbon(f'web{li}', np.concatenate([P, zz[:, None]], 1), cam, 2.0, mw, attrs={'tr': T_MUL0 + nd / WAVE_V})


# ---------------------------------------------------------------- the stations: hot cores, red-tipped stacks, plumes lit from below
def mat_soft_lights(name, strength, front=False):
    """a light point with a soft core (emission falls off toward the sphere's silhouette): a 2-3 px light has a bright
    centre and a soft edge, nothing hard to shimmer. front: brightness 0.35 -> 1 as the wave front passes (attr dn)"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N_ = nt.nodes; Lk = nt.links.new
    at = N_.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    aw = N_.new('ShaderNodeAttribute'); aw.attribute_name = 'w'
    hz = N_.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']; Lk(at.outputs['Color'], hz.inputs['Color'])
    lw = N_.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5
    inv = N_.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk(lw.outputs['Facing'], inv.inputs[1])
    Lk(inv.outputs[0], pw.inputs[0])
    sm = N_.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = strength; Lk(aw.outputs['Fac'], sm.inputs[0])
    w_ = sm.outputs[0]
    if front:
        frv = front_value(m, 'front_l')
        adn = N_.new('ShaderNodeAttribute'); adn.attribute_name = 'dn'
        sb = N_.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; Lk(frv, sb.inputs[0]); Lk(adn.outputs['Fac'], sb.inputs[1])
        dv = N_.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 9000.0; Lk(sb.outputs[0], dv.inputs[0])
        ad = N_.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = 0.35; Lk(dv.outputs[0], ad.inputs[0])
        cl = N_.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0.35; Lk(ad.outputs[0], cl.inputs[0])
        cl2 = N_.new('ShaderNodeMath'); cl2.operation = 'MINIMUM'; cl2.inputs[1].default_value = 1.0; Lk(cl.outputs[0], cl2.inputs[0])
        sm3 = N_.new('ShaderNodeMath'); sm3.operation = 'MULTIPLY'; Lk(w_, sm3.inputs[0]); Lk(cl2.outputs[0], sm3.inputs[1])
        w_ = sm3.outputs[0]
    sm2 = N_.new('ShaderNodeMath'); sm2.operation = 'MULTIPLY'; Lk(w_, sm2.inputs[0]); Lk(pw.outputs[0], sm2.inputs[1])
    e = N_.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color']); Lk(sm2.outputs[0], e.inputs['Strength'])
    tr = N_.new('ShaderNodeBsdfTransparent')
    mx = N_.new('ShaderNodeMixShader'); Lk(pw.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N_.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


def mat_plume(name):
    """the steam plume: per-vertex light (warm-white where the works light it from below, cooling and fading up) and
    a soft silhouette (transparent toward grazing angles and toward its top: no hard tube edge)"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N_ = nt.nodes; Lk = nt.links.new
    at = N_.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    aa = N_.new('ShaderNodeAttribute'); aa.attribute_name = 'al'
    hz = N_.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']; Lk(at.outputs['Color'], hz.inputs['Color'])
    e = N_.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color'])
    lw = N_.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    inv = N_.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk(lw.outputs['Facing'], inv.inputs[1])
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; Lk(inv.outputs[0], pw.inputs[0])
    mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.use_clamp = True; Lk(pw.outputs[0], mu.inputs[0]); Lk(aa.outputs['Fac'], mu.inputs[1])
    tr = N_.new('ShaderNodeBsdfTransparent')
    mx = N_.new('ShaderNodeMixShader'); Lk(mu.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N_.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


# v3 (review-proof-v2 KF20 fix 1: "two searchlights", "a landing pad"): each station an industrial form at 2.5x scale
# (pregion.station: a turbine hall, a boiler house, a coal store, three tall stacks), its walls lit warm from the yard
# below and fading to the night up their height, rows of lit windows, a ring of yard lamps, red lamps on the stacks;
# from every stack broken, billowing steam (pregion.steam_puffs), lit warm from below near the stack, cooling and thinning
# as it rises and drifts out to sea. No white disc, no smooth cone.
SP, SW, SC = [], [], []
BV, BF, BCc = [], [], []
PV, PF, PC_, PA = [], [], [], []
WIND = (1.0, 0.25)
ST_INFO = []
for si, (sx, sy) in enumerate(STATIONS):
    zg = float(ground_z(np.array([sx]), np.array([sy]))[0]) - float(curv(sx, sy))
    boxes, stacks, wins, yard = PR.station(si, sx, sy, zg, 360.0 - KB, cam, wind=WIND)
    for (cc, sz, yw) in boxes:
        c_, s_ = math.cos(math.radians(yw)), math.sin(math.radians(yw))
        hx_, hy_, hz_ = sz[0] / 2, sz[1] / 2, sz[2] / 2
        crn = [np.array([c_ * u - s_ * v, s_ * u + c_ * v]) for (u, v) in ((-hx_, -hy_), (hx_, -hy_), (hx_, hy_), (-hx_, hy_))]
        o = len(BV)
        for zz_ in (cc[2] - hz_, cc[2] + hz_):
            for q in crn:
                BV.append((cc[0] + q[0], cc[1] + q[1], zz_))
                lo = zz_ < cc[2]
                BCc.append(D.lin3('#B07A58') * 0.55 + D.lin3('#2A2C48') * 0.45 if lo else D.lin3('#282A46'))
        for (a, b, c3, d3) in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
            BF.append([o + a, o + b, o + c3, o + d3])
    for (b0, t0_, r) in stacks:
        o = len(BV)
        for zi, (pp, rr_) in enumerate(((b0, r), (t0_, r * 0.72))):
            for q in range(12):
                a = 2 * math.pi * q / 12
                BV.append((pp[0] + rr_ * math.cos(a), pp[1] + rr_ * math.sin(a), pp[2]))
                BCc.append(D.lin3('#A87452') * 0.6 + D.lin3('#2A2C48') * 0.4 if zi == 0 else D.lin3('#3A3C5E'))
        for q in range(12):
            BF.append([o + q, o + (q + 1) % 12, o + 12 + (q + 1) % 12, o + 12 + q])
        for dz_ in (0.0, -0.45):
            SP.append(t0_ + np.array([0, 0, dz_ * (t0_[2] - b0[2])])); SW.append(1.3); SC.append(D.lin3('#FF5A48'))
        for k, (pc, rad, h) in enumerate(PR.steam_puffs(si * 10 + len(ST_INFO), t0_ + np.array([0, 0, 30.0]), r, WIND)):
            V_, F_ = PR.ellipsoid_mesh([pc], [rad])
            o = len(PV)
            PV += [tuple(v) for v in V_]
            PF += [[o + i for i in f] for f in F_]
            for v in V_:
                nz = (v[2] - pc[2]) / rad[2]
                below = max(0.0, -nz)
                lit_b = (1 - h) ** 1.6
                PC_.append(D.lin3('#FFD8B0') * (lit_b * (0.35 + 0.85 * below)) + D.lin3('#8E96C0') * ((0.22 + 0.40 * max(nz, 0.0)) * (0.55 + 0.45 * h)))
                PA.append(float(np.clip(0.85 - 0.55 * h, 0.15, 1.0)))
        ST_INFO.append(si)
    for p_ in wins:
        SP.append(p_); SW.append(1.0); SC.append(D.lin3('#FFD49A'))
    for p_ in yard:
        SP.append(p_); SW.append(0.9); SC.append(D.lin3('#FFE6C2'))
D.mesh('station_blocks', np.array(BV), BF, mat=A.mat_prelit('stb', haze_scale=1.0), pattrs={'col': np.array(BCc, np.float32)})
D.mesh('steam', np.array(PV), PF, mat=mat_plume('steam'), pattrs={'col': np.array(PC_, np.float32), 'al': np.array(PA, np.float32)}, smooth=True)
P_ = np.array(SP); dsp = np.linalg.norm(P_ - CP, axis=1)
D.points('station_lights', P_, dsp * 1.2 / cam.fpx, mat_soft_lights('stl', 4.5), attrs={'col': np.array(SC), 'w': np.array(SW)})


# ---------------------------------------------------------------- the lights: towns, villages and farms along the roads
def region_lights_v2(T, RD):
    """dlayout's towns (dense cores on their street grids, sprawl out along their roads) and road lamps; v2 replaces
    the lattice villages and the uniform farm scatter (a starfield) with villages on the roads (every 5-9 km along each
    road by the fixed hash, a cluster stretched along it) and farms beside the roads (every 600-900 m, 150-500 m off
    it): every light sits on the road network"""
    P0, W0, K0 = L.region_lights(T, RD)
    # v3 (review-proof-v2 KF20 fix 3: "hash marks"): dlayout's town cores snap to a street grid (square dot lattices);
    # every town's lights are now pregion.organic_town's (bent spokes along its roads, wobbling rings, lanes), and the
    # lattice villages stay out; dlayout's road lamps are kept
    keep = (K0 == 1)
    Ps, Ws, Ks = [P0[keep]], [W0[keep]], [K0[keep]]
    _dirs = PR.town_dirs(T, RD)
    for ti, (x, y, s) in enumerate(T):
        if math.hypot(x - CP[0], y - CP[1]) > 260000:
            continue
        Pt, Wt_ = PR.organic_town(ti, x, y, s, _dirs[ti])
        Ps.append(Pt); Ws.append(Wt_); Ks.append(np.zeros(len(Pt), int))
    for ri, (pts, s_) in enumerate(RD):
        seg = np.hypot(*np.diff(pts, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)])
        tg = np.gradient(pts, axis=0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
        nr_ = np.stack([-tg[:, 1], tg[:, 0]], 1)
        d = 2000.0 + 1500 * L.h(ri, 1.0)
        vi = 0
        while d < cum[-1] - 1800:
            p = np.array([np.interp(d, cum, pts[:, 0]), np.interp(d, cum, pts[:, 1])])
            tt = np.array([np.interp(d, cum, tg[:, 0]), np.interp(d, cum, tg[:, 1])]); nn = np.array([-tt[1], tt[0]])
            m = int(30 + 90 * L.h(ri, vi, 2.0) ** 2)
            k = np.arange(m)
            al = (L.hn(k, ri * 31 + vi, 3.0) - 0.5) * 900 * (0.7 + 0.6 * L.h(ri, vi, 4.0))
            lt = (L.hn(k, ri * 31 + vi, 5.0) - 0.5) * 260
            Ps.append(p[None] + tt[None] * al[:, None] + nn[None] * lt[:, None]); Ws.append(np.full(m, 0.38)); Ks.append(np.zeros(m, int))
            d += 2600.0 + 2000 * L.h(ri, vi, 6.0)
            vi += 1
        d = 300.0; fi = 0
        while d < cum[-1] - 300:
            p = np.array([np.interp(d, cum, pts[:, 0]), np.interp(d, cum, pts[:, 1])])
            nn = np.array([np.interp(d, cum, nr_[:, 0]), np.interp(d, cum, nr_[:, 1])])
            side = 1 if L.h(ri, fi, 7.0) < 0.5 else -1
            Ps.append((p + nn * side * (150 + 350 * L.h(ri, fi, 8.0)))[None]); Ws.append(np.array([0.16])); Ks.append(np.array([2]))
            d += 380 + 220 * L.h(ri, fi, 9.0); fi += 1
    P_ = np.concatenate(Ps); W_ = np.concatenate(Ws); K_ = np.concatenate(Ks)
    land_ = coast_sd(P_[:, 0], P_[:, 1]) < -40
    return P_[land_], W_[land_], K_[land_]


P2, Wt, Kd = region_lights_v2(T, RD)
Pz = ground_z(P2[:, 0], P2[:, 1]) - curv(P2[:, 0], P2[:, 1]) + 4.0
P3 = np.concatenate([P2, Pz[:, None]], 1)
kk = np.zeros(len(P3), bool)
for c in (CAMS[0], CAMS[F_KEY - 1], CAMS[-1]):
    kk |= B.frustum_keep(c, P3, margin=0.02, maxd=6.0e5)
P3, Wt, Kd, P2 = P3[kk], Wt[kk], Kd[kk], P2[kk]
dist = np.linalg.norm(P3 - CP, axis=1)
keep = ~((Kd == 2) & (L.hn(P2[:, 0], P2[:, 1], 9.9) > np.clip(120000.0 / dist, 0.2, 1.0)))
# v3 (review-proof-v2 KF20 fix 5: "a map overlay"): road lamps (160 m apart) merge into faint grey lines far off; keep
# only as many as stay at least 6 px apart on screen, so a far road reads as a string of lights or not at all
keep &= ~((Kd == 1) & ((L.hn(P2[:, 0], P2[:, 1], 6.6) > np.clip(160.0 / (6.0 * dist / cam.fpx), 0.0, 1.0)) | (dist > 55000.0)))
P3, Wt, Kd, P2, dist = P3[keep], Wt[keep], Kd[keep], P2[keep], dist[keep]
rad = dist * 1.15 / cam.fpx                            # 2.3 px across at the key
warm = (L.hn(P3[:, 0], P3[:, 1], 3.0) < 0.06) & (Kd == 0)
colp = np.where(warm[:, None], D.lin3('#FFD7A0')[None], D.lin3('#D6E6FF')[None])
ours = np.hypot(P3[:, 0] + 700, P3[:, 1] - 200) < 4200
colp = np.where(ours[:, None], D.lin3('#FFE6C4')[None], colp)
dshl = np.hypot(P3[:, 0] - sh_c[0], P3[:, 1] - sh_c[1]) / sh_r
Wt = Wt * (1 - 0.35 * np.clip((1.25 - dshl) / 0.5, 0, 1))          # the cloud's moon shadow dims the lights under it
own = np.argmin(np.stack([np.hypot(P2[:, 0] - sx, P2[:, 1] - sy) for (sx, sy) in STATIONS], 1), 1)
dn = np.hypot(P2[:, 0] - np.array(STATIONS)[own, 0], P2[:, 1] - np.array(STATIONS)[own, 1]) * 1.15
Wt = np.where(Kd == 2, Wt * 1.5, np.where(Kd == 1, Wt * 1.7, Wt))
# v3: each light's rise in film time: inside the web's reach it comes up as the front passes (tr = 75.85 + dn / v, over
# 0.10 s); beyond it (the far towns) the rises are spread by distance from 76.30 to 77.25, each over 0.45 s, so the far
# band brightens smoothly inside "multiplied humanity's physical power" (ends 77.84) with no frame-to-frame jump; our
# city and the stations' own lights are on throughout
# v3b (after the held-camera control: the far-town ramp started at 76.30 for every light beyond the web, so the whole
# frame faded up at once): one front for every light. Inside the web's reach it runs with the lines' leading edge
# (75.85 -> 76.47, 0.62 s); beyond it the same front keeps running outward, slowing, to the farthest light by 77.70
# (inside "multiplied humanity's physical power", which ends 77.84); each light rises over 0.08 s inside the web and
# 0.30 s beyond it, so the far band's total climbs smoothly in order of distance
tr_ = T_MUL0 + dn / WAVE_V
td_ = np.full(len(dn), 0.08)
far_ = dn > MAXND
if far_.any():
    dmax = float(dn[far_].max())
    q_ = (dn[far_] - MAXND) / max(dmax - MAXND, 1.0)
    tr_[far_] = T_MUL0 + T_WAVE + (77.40 - T_MUL0 - T_WAVE) * q_ ** 0.8
    td_[far_] = 0.30
tr_ = np.where(ours, -1.0e6, tr_)


def mat_timed_lights(name, strength):
    """soft-core light points (as mat_soft_lights) whose brightness rises 0.35 -> 1 between film times tr and tr + td"""
    m = mat_soft_lights(name, strength)
    nt = m.node_tree; N_ = nt.nodes; Lk = nt.links.new
    T_ = film_value(m)
    atr = N_.new('ShaderNodeAttribute'); atr.attribute_name = 'tr'
    atd = N_.new('ShaderNodeAttribute'); atd.attribute_name = 'td'
    t1 = N_.new('ShaderNodeMath'); t1.operation = 'ADD'; Lk(atr.outputs['Fac'], t1.inputs[0]); Lk(atd.outputs['Fac'], t1.inputs[1])
    mr = N_.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['To Min'].default_value = 0.35
    Lk(T_, mr.inputs['Value']); Lk(atr.outputs['Fac'], mr.inputs['From Min']); Lk(t1.outputs[0], mr.inputs['From Max'])
    em = [n_ for n_ in N_ if n_.type == 'EMISSION'][0]
    src = em.inputs['Strength'].links[0].from_socket
    mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Lk(src, mu.inputs[0]); Lk(mr.outputs['Result'], mu.inputs[1])
    Lk(mu.outputs[0], em.inputs['Strength'])
    return m


D.points('lights', P3, rad, mat_timed_lights('lights', 4.0), attrs={'col': colp, 'w': Wt, 'tr': tr_.astype(np.float32), 'td': td_.astype(np.float32)})
LIGHT_TR = (tr_, td_, far_)

# ---------------------------------------------------------------- the one cloud (v3), at night: moonlit, no underglow, lifted
# v3 (review-proof-v2 KF20 fix 6: "parked on the ground"): the cloud lifted CLOUD_LIFT over the city here (a dark gap of
# sky between its floor and the city's glow), a moonlit rim on its edge, its moon shadow on the land (computed with the
# lift)
off = np.array([0.0, 0.0, -float(curv(K.CC[0], K.CC[1])) + CLOUD_LIFT])
cl, H, CAO = PC.cloud_object(PC.mat_cloud('cloudn', edge=0.34, edge_col='#C8D0F4', edge_k=0.55, haze_scale=1.0), offset=off)
CV, CT, CN = D.mesh_arrays(cl)
Vl = CV - off
nsoft = PC.soft_normals(Vl, CN, H[H[:, 4] < 2])
hgt = np.clip((Vl[:, 2] - K.CBASE) / 900.0, 0, 1)
lam = np.clip((nsoft @ moon + 0.25) / 1.25, 0, 1) ** 1.3
body = D.lin3('#262848')[None] * (1 - hgt[:, None]) + D.lin3('#424676')[None] * hgt[:, None]
body = body + D.lin3('#C8D0F0')[None] * (lam * 1.15)[:, None]
occ = np.clip((CAO - 0.30) / 0.65, 0, 1)
body = body * (0.55 + 0.45 * occ)[:, None]
down = np.clip(-CN[:, 2], 0, 1) ** 2
body = body * (1 - down[:, None]) + D.lin3('#181A34')[None] * down[:, None]
D.set_pattr(cl, 'col', body.astype(np.float32))
D.bloom(threshold=0.6, size=7, glare='BLOOM', strength=0.8)


def sea_fraction(c, step=8):
    us = np.arange(step / 2, D.W, step); vs = np.arange(step / 2, D.H, step)
    tot, n_sea = 0, 0
    for v in vs:
        for u in us:
            r = c.ray(u, v)
            tot += 1
            if r[2] >= -1e-4:
                continue
            tt = -c.pos[2] / r[2]
            x, y = c.pos[0] + r[0] * tt, c.pos[1] + r[1] * tt
            if np.hypot(x - c.pos[0], y - c.pos[1]) < 400000 and coast_sd(x, y) > 0:
                n_sea += 1
    return n_sea / tot


st_px = [[round(float(q)) for q in cam.px(np.array([sx, sy, 100.0]))[:2]] for (sx, sy) in STATIONS]
uu, vv_, _ = cam.px(CV)
sh_u, sh_v, _ = cam.px(np.array([sh_c[0], sh_c[1], 30.0 - float(curv(sh_c[0], sh_c[1]))]))
info = dict(build_s=round(time.time() - t0, 1), spp=spp, film_t=TF, n_lights=int(len(P3)), n_farms=int((Kd == 2).sum()), n_lines=len(lines),
            lines_dropped_cloud=n_drop_cloud, lines_dropped_cross=n_drop_cross, wave_v=round(WAVE_V), stations_px=st_px,
            cloud_width_px=round(float(uu.max() - uu.min()), 1), cloud_base_px=round(float(vv_.max()), 1),
            cloud_shadow_px=[round(float(sh_u)), round(float(sh_v))], sea_fraction=round(sea_fraction(cam), 3), light_diam_px=2.3)
print('INFO', info)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    TEST = os.environ.get('PTEST')                      # v3: test renders go to /tmp/pf, never over the deliverable
    out = f'{OUT}/P_KF20.png' if (pct == 100 and not TEST) else f'/tmp/pf/P_KF20_{pct}{TEST or ""}.png'
    info['render'] = D.render(out)
    print('RENDER', info['render'])
    if pct == 100 and not TEST:
        K.views(out)
        K.log(f'{OUT}/timings.json', {'P_KF20': info})
        K.save_blend(f'{K.PROOF}/P_KF20.blend')
elif MODE == 'move':
    fr = [int(v) for v in sys.argv[4:6]] if len(sys.argv) > 5 else [1, NF]
    fdir = f'{K.PROOF}/frames/kf20'
    os.makedirs(fdir, exist_ok=True)
    info['cams'] = [dict(f=f, t=round(film_t(f), 4), pos=[round(float(q), 1) for q in c.pos], bearing=round(c.bearing, 3), pitch=round(c.pitch, 3), lens=round(c.lens, 3),
                         stations_px=[[round(float(q), 1) for q in c.px(np.array([sx, sy, 100.0]))[:2]] for (sx, sy) in STATIONS],
                         cloud_px=[round(float(q), 1) for q in c.px(np.array([K.CC[0], K.CC[1], K.CBASE + CLOUD_LIFT]))[:2]])
                    for f, c in enumerate(CAMS, 1)]
    info['wave'] = dict(T_MUL0=T_MUL0, T_WAVE=T_WAVE, MAXND=MAXND, n_far=int(LIGHT_TR[2].sum()), far_rise=[T_MUL0 + T_WAVE, 77.40 + 0.30])
    json.dump(info, open(f'{fdir}/build.json', 'w'), indent=1, default=float)
    for f in range(fr[0], fr[1] + 1):
        sc.frame_set(f)
        sc.render.filepath = f'{fdir}/f{f:03d}.png'
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        tm = round(time.time() - t1, 2)
        print('FRAME', f, tm, flush=True)
        K.log(f'{fdir}/times.json', {str(f): tm})
elif MODE == 'control':
    fr = [int(v) for v in sys.argv[4:6]] if len(sys.argv) > 5 else [1, NF]
    fdir = f'{K.PROOF}/frames/kf20_control'
    os.makedirs(fdir, exist_ok=True)
    for f in range(fr[0], fr[1] + 1):
        sc.frame_set(f)
        sc.render.filepath = f'{fdir}/f{f:03d}.png'
        bpy.ops.render.render(write_still=True)
        print('CFRAME', f, flush=True)
