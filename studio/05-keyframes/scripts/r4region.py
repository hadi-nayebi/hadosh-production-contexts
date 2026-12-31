"""Round 4 region key frames KF19, KF20, KF21 (05-keyframes): a copy of the proof's p_kf20.py (04-style/directions/
proof/scripts) with these round-4 changes only: the camera from keys4.py (KF=<id>); the one cloud at its locked place
and size (K.CC, scale 1.0, base 420 m: no per-shot scaling or lift, R4-G1); the output to thumbs/ and measure4/; for
KF21 (cognitive) honey light rising from each town in frame as a soft column (the same towns the current reached in
KF20) and the electron web dimmed. usage: KF=<id> python3.13 r4region.py still [pct] [spp]
The proof's own docstring follows.
Proof KF20 v2 (film 76.4 s, line 25 first half "If the industrial revolution multiplied humanity's physical power,").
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
sys.path.insert(0, '/home/claude/q4/wt/studio/04-style/directions/proof/scripts')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pkit as K
import r4lib as R4
KID = int(os.environ['KF'])
KK = R4.keys4.BY_ID[KID]
import pcloud as PC
import pregion as PR

D, L, A, B, G = K.D, K.L, K.A, K.B, K.G
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
pct = int(sys.argv[2]) if len(sys.argv) > 2 else 100
spp = int(sys.argv[3]) if len(sys.argv) > 3 else 16
TF = float(sys.argv[4]) if (len(sys.argv) > 4 and MODE == 'still') else KK['t']
t0 = time.time()
sc = K.scene('P_KF20', spp=spp, glossy=1, transparent=48, pct=pct, blur=(MODE == 'move'))
# v4.1 (review-proof-v4 KF20 fix 6: "the left plume's top stipples in motion"): the plume's thin top is many overlapping
# transparent puffs; past a few layers Cycles' Russian roulette ended paths at random, so the top was sampled noise.
# No roulette inside the transparent stack (all 48 layers always followed)
sc.cycles.min_transparent_bounces = int(os.environ.get('K20MINTR', '48'))   # v4: 48 (8 ran out inside the overlapping puffs: the plume's hard dark top)
NF, F_KEY = 60, 31
T_KEY = KK['t']


def film_t(f):
    return T_KEY + (f - F_KEY) / K.FPS


# ---------------------------------------------------------------- camera: moved 3 km west and 4 km back (v2) so the inland
# station sits well inside the frame's left edge and ours 10 % inside the right; 30 mm; the dolly in depth for the move
CP = np.array(KK['pos'])
KB, KPT, LENS = KK['bearing'], KK['pitch'], KK['lens']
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
def action_fcurves(idb):
    """v4 (12-31): an ID's F-curves under Blender 5's layered actions (layers > strips > channel bags), or the old list"""
    ad = idb.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    if hasattr(act, 'fcurves'):
        return list(act.fcurves)
    out = []
    for lay in act.layers:
        for st in lay.strips:
            for cb in st.channelbags:
                out += list(cb.fcurves)
    return out


FILM_T_CHECK = []
if MODE == 'move':
    for f in range(1, NF + 1):
        c = CAMS[f - 1]
        R, U, Fw, p = c.right, c.up, c.fwd, c.pos
        co.matrix_world = Matrix(((R[0], U[0], -Fw[0], p[0]), (R[1], U[1], -Fw[1], p[1]), (R[2], U[2], -Fw[2], p[2]), (0, 0, 0, 1)))
        co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
        co.data.lens = c.lens; co.data.keyframe_insert('lens', frame=f)
    # v4 (12-31): the camera's curves run on past frames 1 and 60 (linear), so the 180 deg blur of the first and last
    # frames sees the move on both sides (held keys there gave half-length blur: the end frames' lights sharper)
    for fc in action_fcurves(co) + action_fcurves(co.data):
        fc.extrapolation = 'LINEAR'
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


# v4 (review-proof-v3 KF20 fix 5: "far coast jagged, near bay smooth"): the open coast drawn with the same smooth hand as
# the bay: dlayout's coastline low-passed along its length with a Gaussian whose width grows with distance up the coast
# (150 m by our city, where the stations and towns sit on it; 4.5 km 45 km north, 8 km from 70 km: seen at 3-5 deg the
# y axis is foreshortened 20-50x, so any headland under ~20 km long draws as a horizontal spike), so its far teeth (1-2 km
# wiggles foreshortened into sawtooth at 60-120 km) become the long, soft headlands the near bay has
# (low-passing a sum of sines is exact: each term's amplitude times exp(-0.5 (sigma / wavelength)^2)), so the numpy
# field here and the shader's field (mat_land_sea, evaluated per pixel from the world position: no mesh steps at any
# distance) are the same coast
_SIG_K = ([0.0, 12000.0, 30000.0, 45000.0, 70000.0, 150000.0], [150.0, 600.0, 2000.0, 4500.0, 8000.0, 16000.0])
_CT = ((2600.0, 9000.0, 0.3, 6000.0), (1200.0, 3100.0, 1.1, 2500.0), (380.0, 900.0, 2.0, 1200.0))


def coast_x_s(y):
    y = np.asarray(y, float)
    sg = np.interp(y, *_SIG_K)
    out = 40.0
    for (amp, lam, ph, env) in _CT:
        out = out + amp * np.sin(y / lam + ph) * (1 - np.exp(-(y / env) ** 2)) * np.exp(-0.5 * (sg / lam) ** 2)
    return out


COAST_K = float(os.environ.get('K20CK', '1800'))
COAST_SOFT = float(os.environ.get('K20CS', '0.006'))      # v4.1: the shore's land-to-sea blend, half-width as a share of the distance


def coast_sd(x, y):
    """a signed distance-like field (m), positive at sea: the open coast and the northern bay (dlayout's rules)"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    s_open = x - coast_x_s(y)
    sy = 8000.0 + np.maximum(0, -x + 40) * math.tan(math.radians(22)) + 900 * np.sin(x / 5200.0)
    ny = 34000.0 + 3000 * np.sin(x / 9000.0) - np.maximum(0, -x - 4000) * 0.45
    xin = -17000 + 2500 * np.sin(y / 4000.0)
    s_bay = np.minimum(np.minimum(y - sy, ny - y), x - xin)
    # v4.1 (review-proof-v4 KF20 fix 4: "a vertical cut face on the far headland"): the headland between the bay and the
    # open sea met in a sharp corner (a max of two fields), and its open-coast side runs 5 km straight along the
    # camera's line of sight (bearing 8 deg from the camera), so it drew as a vertical face over a flat bottom edge: a
    # slab. The two shores now meet in a rounded tip (smooth max, radius COAST_K)
    return 0.5 * (s_open + s_bay + np.sqrt((s_open - s_bay) ** 2 + COAST_K ** 2))


def ground_z(x, y):
    """the land's height easing to sea level over its last 600 m to the coast (no cliff at the shore)"""
    return np.maximum(L.terrain(x, y) * np.clip(-coast_sd(x, y) / 600.0, 0, 1), 1.0)


SD = coast_sd(X, Y)
Zt = L.terrain(X, Y)
# v4: on the mesh the land eases to the sea over max(600 m, 1.4 % of the distance) (at 80 km the mesh's rings are ~1 km
# apart: a 600 m ease fell between two rings, so hills stood on the shore and their ring-stepped sides drew the far coast
# as horizontal teeth against the sea behind)
# and past 35 km the hills are lowered (to 15 % by 85 km): seen at 3-5 deg, every coastal hill stood up against the sea
# behind it as a horizontal finger (their relief is lost in the haze there anyway)
_ease = np.maximum(600.0, 0.03 * R_)
_flat = np.clip(1.0 - (R_ - 35000.0) / 50000.0, 0.15, 1.0)
Z = np.where(SD > 0, 0.5, np.maximum(Zt * _flat * np.clip(-SD / _ease, 0, 1), 1.0)) - curv(X, Y)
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
# v4 (review-proof-v3 KF20 fix 3: "a navy screen with dots" at 390 px): the near land (the lower 40 % of the frame, 7-22
# km out) lifted by a soft moonlit grade, about 2.5 levels at the frame's foot easing to none by 26 km, and its relief
# and fields given more of that light, so the lower half reads as moonlit country at phone size
_near = np.clip((26000.0 - R_) / 17000.0, 0, 1); _near = (_near * _near * (3 - 2 * _near)).ravel()
_NL = float(os.environ.get('K20NL', '1.9'))      # v4 (12-31): 0.95 lifted the lower 40 % by 7 levels only (luma 43 -> 50, still a navy field at 390 px); 1.9 + a stronger moonlit floor
col = col * (1.0 + _NL * _near[:, None] * (0.75 + 0.5 * mlit.ravel()[:, None]) * (0.9 + 0.2 * fields.ravel()[:, None])) + D.lin3('#262C52')[None] * (0.60 * _near)[:, None]
# the cloud's moon shadow on the land (it shows the cloud hangs in the air: the gap between its base and its shadow)
CVm, CTm, CHm, CAOm = PC.mesh_arrays()
CLOUD_LIFT = float(os.environ.get('K20LIFT', '1400'))     # v3: 1400 m: its floor clears both the city's glow and the far coast's edge behind it (1000 m sat on that edge)
# v4.1 (review-proof-v4 KF20 fix 1, item 4: "the cloud is over the sea, not over our city"; "a smudge" at phone size):
# the cloud stands over our city's centre (HOME, the brightest cluster), scaled CL20_S for this shot (the 1.75 km
# cloud drew 113 px from 30 km; the brief asks about 150 px), and lowered so its belly hangs CL20_GAP px over the
# top of the city's bright cluster on screen (the lift solved by bisection on the key camera)
HOME = np.array([float(v) for v in os.environ.get('K20HOME', '-700,200').split(',')])
CL20_S = 1.0                     # R4-G1: the one cloud at its one size
CL20_GAP = float(os.environ.get('K20GAP', '30'))
_zc = -float(curv(HOME[0], HOME[1]))


CLOUD_XY = np.array([K.CC[0], K.CC[1]])          # R4-G1: its locked place   # over the city's west half: clear of our station's plume (east)


def cloud_xf(Vl, lift):
    Vl = np.asarray(Vl, float)
    out = (Vl - np.array([K.CC[0], K.CC[1], K.CBASE])) * CL20_S
    return out + np.array([CLOUD_XY[0], CLOUD_XY[1], K.CBASE + lift + _zc])


_rr = np.linspace(0, 2500.0, 12); _aa = np.linspace(0, 2 * math.pi, 36, endpoint=False)
_disc = np.array([[CLOUD_XY[0] + r_ * math.cos(a_), CLOUD_XY[1] + r_ * math.sin(a_)] for r_ in _rr for a_ in _aa])
_dz = ground_z(_disc[:, 0], _disc[:, 1]) - curv(_disc[:, 0], _disc[:, 1])
CITY_TOP_V = float(np.percentile(cam.px(np.concatenate([_disc, _dz[:, None]], 1))[1], 10))
_lo, _hi = -300.0, 4000.0
for _ in range(40):
    _mid = 0.5 * (_lo + _hi)
    _vb = float(cam.px(cloud_xf(CVm, _mid))[1].max())
    if CITY_TOP_V - _vb > CL20_GAP:
        _hi = _mid
    else:
        _lo = _mid
CLOUD_LIFT = 0.0                 # R4-G1: base at 420 m (the proof solved a per-shot lift)
CLW = cloud_xf(CVm, CLOUD_LIFT)
foot = CLW[CVm[:, 2] < K.CBASE + 200]
tt_ = (foot[:, 2] - (ground_z(foot[:, 0], foot[:, 1]) - curv(foot[:, 0], foot[:, 1])) - 30.0) / moon[2]
sh_xy = foot[:, :2] - moon[None, :2] * tt_[:, None]
sh_c = sh_xy.mean(0)
sh_r = float(np.percentile(np.linalg.norm(sh_xy - sh_c, axis=1), 92))
dsh = np.hypot(X.ravel() - sh_c[0], Y.ravel() - sh_c[1]) / sh_r
shadow = np.clip((1.75 - dsh) / 1.5, 0, 1)          # v4: the moon shadow's soft edge 3x wider and lighter (v3: a dark blob)
shadow = shadow * shadow * (3 - 2 * shadow)
col = col * (1 - 0.28 * shadow[:, None])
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
    # v4: the coast field evaluated per pixel from the world position (the same formula as coast_sd: dlayout's coast,
    # low-passed by distance up the coast, and the bay), so the coastline is smooth at every distance (v3 read the field
    # interpolated on the polar mesh: far away its rings 0.5-1 km apart drew the coast as horizontal teeth)
    geo = N.new('ShaderNodeNewGeometry'); sxyz = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'], sxyz.inputs[0])
    px_, py_ = sxyz.outputs['X'], sxyz.outputs['Y']

    def M(op, a_, b_=None):
        n_ = N.new('ShaderNodeMath'); n_.operation = op
        for i_, v_ in enumerate((a_, b_)):
            if v_ is None:
                continue
            if isinstance(v_, (int, float)):
                n_.inputs[i_].default_value = float(v_)
            else:
                Lk(v_, n_.inputs[i_])
        return n_.outputs[0]

    def MR(v_, a0, a1, b0, b1):
        n_ = N.new('ShaderNodeMapRange'); n_.clamp = True
        Lk(v_, n_.inputs[0]); n_.inputs[1].default_value = a0; n_.inputs[2].default_value = a1; n_.inputs[3].default_value = b0; n_.inputs[4].default_value = b1
        return n_.outputs[0]
    ks, vs = _SIG_K
    sg = vs[0]
    for i_ in range(len(ks) - 1):
        sg = M('ADD', MR(py_, ks[i_], ks[i_ + 1], 0.0, vs[i_ + 1] - vs[i_]), sg)
    cx = 40.0
    for (amp, lam, ph, env) in _CT:
        sn = M('SINE', M('ADD', M('DIVIDE', py_, lam), ph))
        q1 = M('DIVIDE', py_, env); q2 = M('DIVIDE', sg, lam)
        en = M('SUBTRACT', 1.0, M('EXPONENT', M('MULTIPLY', -1.0, M('MULTIPLY', q1, q1))))
        at_ = M('EXPONENT', M('MULTIPLY', -0.5, M('MULTIPLY', q2, q2)))
        cx = M('ADD', M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', sn, en), at_), amp), cx)
    s_open = M('SUBTRACT', px_, cx)
    sy_ = M('ADD', M('ADD', 8000.0, M('MULTIPLY', M('MAXIMUM', M('ADD', M('MULTIPLY', px_, -1.0), 40.0), 0.0), math.tan(math.radians(22)))), M('MULTIPLY', M('SINE', M('DIVIDE', px_, 5200.0)), 900.0))
    ny_ = M('SUBTRACT', M('ADD', 34000.0, M('MULTIPLY', M('SINE', M('DIVIDE', px_, 9000.0)), 3000.0)), M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', M('MULTIPLY', px_, -1.0), 4000.0), 0.0), 0.45))
    xin_ = M('ADD', -17000.0, M('MULTIPLY', M('SINE', M('DIVIDE', py_, 4000.0)), 2500.0))
    s_bay = M('MINIMUM', M('MINIMUM', M('SUBTRACT', py_, sy_), M('SUBTRACT', ny_, py_)), M('SUBTRACT', px_, xin_))
    _dd = M('SUBTRACT', s_open, s_bay)
    sdv_ = M('MULTIPLY', M('ADD', M('ADD', s_open, s_bay), M('SQRT', M('ADD', M('MULTIPLY', _dd, _dd), COAST_K * COAST_K))), 0.5)
    # v4.1: the land fades into the sea over a band that grows with distance (12 m near, COAST_SOFT of the distance far:
    # about 1 px wide at any range, 2-3 px where a shore runs along the line of sight), so no shore can draw as a cut face
    _cd = N.new('ShaderNodeVectorMath'); _cd.operation = 'DISTANCE'; Lk(geo.outputs['Position'], _cd.inputs[0]); _cd.inputs[1].default_value = tuple(float(q) for q in CP)
    _hw = M('MAXIMUM', M('MULTIPLY', _cd.outputs['Value'], COAST_SOFT), 12.0)
    st = N.new('ShaderNodeMapRange'); st.interpolation_type = 'SMOOTHSTEP'
    Lk(M('MULTIPLY', _hw, -1.0), st.inputs[1]); Lk(_hw, st.inputs[2])
    Lk(sdv_, st.inputs[0])
    if os.environ.get('K20DIAG'):
        el = N.new('ShaderNodeEmission'); el.inputs['Color'].default_value = (0, 1, 0, 1)
        mw = N.new('ShaderNodeEmission'); mw.inputs['Color'].default_value = (1, 0, 0, 1)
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


def mat_brook(name):
    """v4: the Brook holds the sky: an emission a step lighter than the moonlit land (the night sky it mirrors at this
    angle), lighter still toward its mouth, its banks soft (alpha falls over the outer 35 % of its width: no hard edge)"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N_ = nt.nodes; Lk = nt.links.new
    av = N_.new('ShaderNodeAttribute'); av.attribute_name = 'v'
    at = N_.new('ShaderNodeAttribute'); at.attribute_name = 't'
    c0 = N_.new('ShaderNodeMix'); c0.data_type = 'RGBA'; Lk(at.outputs['Fac'], c0.inputs[0])
    c0.inputs[6].default_value = D.lin('#3E4678'); c0.inputs[7].default_value = D.lin('#5A6494')
    hz = N_.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']; Lk(c0.outputs[2], hz.inputs['Color'])
    e = N_.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color'])
    ab = N_.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; Lk(av.outputs['Fac'], ab.inputs[0])
    fe = N_.new('ShaderNodeMapRange'); fe.interpolation_type = 'SMOOTHSTEP'; fe.inputs[1].default_value = 0.65; fe.inputs[2].default_value = 1.0
    fe.inputs[3].default_value = 1.0; fe.inputs[4].default_value = 0.0; Lk(ab.outputs[0], fe.inputs[0])
    tr = N_.new('ShaderNodeBsdfTransparent')
    mx = N_.new('ShaderNodeMixShader'); Lk(fe.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
    o = N_.new('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs['Surface'])
    return m


BRK, BHW = PR.brook_polyline()
_lb = coast_sd(BRK[:, 0], BRK[:, 1]) < 40.0
BRK, BHW = BRK[_lb], BHW[_lb]
_tb = np.stack([np.gradient(BRK[:, 0]), np.gradient(BRK[:, 1])], 1); _tb /= np.linalg.norm(_tb, axis=1, keepdims=True)
_nb = np.stack([-_tb[:, 1], _tb[:, 0]], 1)
_db = np.hypot(BRK[:, 0] - CP[0], BRK[:, 1] - CP[1])
_wb = np.maximum(BHW, np.where(BHW > 1.0, _db * 0.9 / cam.fpx, 0.0))     # never under ~2 px wide once it has begun
_zb = ground_z(BRK[:, 0], BRK[:, 1]) - curv(BRK[:, 0], BRK[:, 1]) + 3.5
BV_, BF_, BVa, BTa = [], [], [], []
_nv = 5
for k in range(len(BRK)):
    for j in range(_nv):
        vv_ = -1.0 + 2.0 * j / (_nv - 1)
        BV_.append((BRK[k, 0] + _nb[k, 0] * _wb[k] * vv_, BRK[k, 1] + _nb[k, 1] * _wb[k] * vv_, _zb[k])); BVa.append(vv_); BTa.append(k / (len(BRK) - 1))
for k in range(len(BRK) - 1):
    for j in range(_nv - 1):
        a = k * _nv + j
        BF_.append([a, a + 1, a + _nv + 1, a + _nv])
D.mesh('brook', np.array(BV_), BF_, mat=mat_brook('brookm'), pattrs={'v': np.array(BVa, np.float32), 't': np.array(BTa, np.float32)})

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

# v4 (review-proof-v3 KF20 fix 2: "a line between two power plants: where does the power go?"): the power leaves each
# station as a star of transmission lines, one to each of its nearest towns (in its own cell, at least 28 deg apart, at
# most six, within 20 km; toward the other station only to 0.45 of the distance between them, so the two webs never
# meet), each ending at its town's edge with a taper; from each of those towns one hop further along a road, outward
# only (the far town farther from the station and within 40 deg of the line's bearing): the web branches out from the
# stations and every line ends in a town, never at the other station
LINE_END_K = float(os.environ.get('K20LEND', '0.35'))   # v4.1 (review-proof-v4 KF20 fix 5: "a floating stroke"): lines stopped 0.5-1.4 km short of their towns
adj = {}
for ei, (a, b, pts) in enumerate(EDG):
    ln = float(np.sum(np.hypot(*np.diff(pts, axis=0).T)))
    adj.setdefault(a, []).append((b, ei, ln)); adj.setdefault(b, []).append((a, ei, ln))
lines = []                      # (polyline (n,2), net distance at each point (n,), station, share of the line (n,))
SEP = float(np.hypot(STATIONS[0][0] - STATIONS[1][0], STATIONS[0][1] - STATIONS[1][1]))
PARENT = []                     # v4: a hop's star line (a hop whose star line is dropped goes too)
STAR = {}
for si, (sx, sy) in enumerate(STATIONS):
    ox_, oy_ = STATIONS[1 - si]
    to_o = math.atan2(oy_ - sy, ox_ - sx)
    cand = []
    for ti in np.where(owner == si)[0]:
        dx_, dy_ = TP[ti, 0] - sx, TP[ti, 1] - sy
        d_ = math.hypot(dx_, dy_)
        if TS[ti] < 0.12 or d_ < 2500.0:
            continue
        ang = math.atan2(dy_, dx_)
        toward = abs((ang - to_o + math.pi) % (2 * math.pi) - math.pi) < math.radians(35)
        if d_ > (0.45 * SEP if toward else 20000.0):
            continue
        cand.append((d_ / (0.6 + TS[ti]), ti, ang, d_))
    acc = []
    for (_, ti, ang, d_) in sorted(cand):
        if len(acc) >= 6:
            break
        if all(abs((ang - a2 + math.pi) % (2 * math.pi) - math.pi) >= math.radians(28) for (_, a2, _) in acc):
            acc.append((ti, ang, d_))
    STAR[si] = acc
    for k, (ti, ang, d_) in enumerate(acc):
        dvec = np.array([math.cos(ang), math.sin(ang)]); nvec = np.array([-dvec[1], dvec[0]])
        L1 = d_ - LINE_END_K * (500.0 + 900.0 * TS[ti])         # v4.1: LINE_END_K 0.35: each line runs on into its town's glow
        ns = max(8, int(L1 / 220.0))
        u_ = np.linspace(0.0, 1.0, ns)
        bow = 0.035 * L1 * np.sin(math.pi * u_)          # a gentle sag, bowed to whichever side keeps it over land
        Pa = np.array([sx, sy])[None] + dvec[None] * (u_ * L1)[:, None] + nvec[None] * bow[:, None]
        Pb = np.array([sx, sy])[None] + dvec[None] * (u_ * L1)[:, None] - nvec[None] * bow[:, None]
        P = Pa if coast_sd(Pa[:, 0], Pa[:, 1]).max() <= coast_sd(Pb[:, 0], Pb[:, 1]).max() else Pb
        P = P[u_ * L1 > 380.0]                                                        # starts at the yard's edge
        seg = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]) + 380.0
        lines.append((P, seg, si, seg / seg[-1]))
        PARENT.append(-1); pidx = len(lines) - 1
        # one hop on from that town, outward along a road
        for (v, ei, ln) in adj.get(int(ti), []):
            if owner[v] != si or TS[v] < 0.12 or any(v == t2 for (t2, _, _) in acc):
                continue
            dv_ = math.hypot(TP[v, 0] - sx, TP[v, 1] - sy)
            av_ = math.atan2(TP[v, 1] - sy, TP[v, 0] - sx)
            if dv_ < d_ + 1500.0 or abs((av_ - ang + math.pi) % (2 * math.pi) - math.pi) > math.radians(40):
                continue
            a, b, pts = EDG[ei]
            Pp = pts if a == ti else pts[::-1]
            sg = np.hypot(*np.diff(Pp, axis=0).T); cum = np.concatenate([[0], np.cumsum(sg)])
            tg = np.gradient(Pp, axis=0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
            offv = np.stack([-tg[:, 1], tg[:, 0]], 1) * 220.0
            keep = (cum > 700 * LINE_END_K) & (cum < cum[-1] - LINE_END_K * (500.0 + 900.0 * TS[v]))
            if keep.sum() < 3:
                continue
            c2 = cum[keep] - cum[keep][0]
            lines.append(((Pp + offv)[keep], seg[-1] + 700.0 * LINE_END_K + c2, si, c2 / c2[-1]))
            PARENT.append(pidx)
CVk = CVm + np.array([0, 0, -float(curv(K.CC[0], K.CC[1]))])
keepL = []
n_drop_cloud = n_drop_cross = 0
# v4: no line is dropped for passing behind the cloud on screen (the lines lie on the ground, the cloud floats 1.8 km
# over it and simply hides them); v3's rule left our station with one line
for i, (P, nd, si, sh_) in enumerate(lines):
    if PARENT[i] >= 0 and PARENT[i] not in keepL:
        n_drop_cross += 1
        continue
    if any(K.seg_cross(P, lines[j][0]) for j in keepL):
        n_drop_cross += 1
        continue
    keepL.append(i)
lines = [lines[i] for i in keepL]
MAXND = max(float(nd.max()) for (P, nd, si, sh_) in lines)
if MODE == 'plan':
    # v4: a plan dump (no render): the lines, towns, roads, stations, tributaries and the key camera's footprint
    _cf = []
    for (u_, v_) in ((0, 1080), (1920, 1080), (1920, 300), (0, 300)):
        r_ = cam.ray(float(u_), float(v_)); t_ = -cam.pos[2] / min(r_[2], -1e-3); _cf.append([float(cam.pos[0] + r_[0] * t_), float(cam.pos[1] + r_[1] * t_)])
    json.dump(dict(lines=[dict(P=P.tolist(), nd=nd.tolist(), si=int(si)) for (P, nd, si, sh_) in lines], towns=TP.tolist(), ts=TS.tolist(),
                   roads=[p_.tolist() for (p_, s_) in RD], stations=STATIONS, owner=owner.tolist(), tribs=[t_.tolist() for t_ in PR.trib_polylines()],
                   foot=_cf, cam=CP.tolist(), px_coast=[np.stack(cam.px(np.stack([coast_x_s(np.array([yy_]))[0] * np.ones(1), np.array([yy_]), np.array([-float(curv(coast_x_s(np.array([yy_]))[0], yy_))])], 1)), 1)[0].tolist() for yy_ in np.arange(-20000.0, 300000.0, 250.0)], raw_coast=[np.stack(cam.px(np.stack([L.coast_x(np.array([yy_])), np.array([yy_]), np.array([-float(curv(float(L.coast_x(np.array([yy_]))[0]), yy_))])], 1)), 1)[0].tolist() for yy_ in np.arange(-20000.0, 300000.0, 250.0)], px_towns=np.stack(cam.px(np.concatenate([TP, (ground_z(TP[:, 0], TP[:, 1]) - curv(TP[:, 0], TP[:, 1]))[:, None]], 1)), 1).tolist(),
                   px_lines=[np.stack(cam.px(np.concatenate([P, (ground_z(P[:, 0], P[:, 1]) - curv(P[:, 0], P[:, 1]) + 40.0)[:, None]], 1))[:2], 1).tolist() for (P, nd, si, sh_) in lines],
                   px_tribs=[np.stack(cam.px(np.concatenate([t_, (ground_z(t_[:, 0], t_[:, 1]) - curv(t_[:, 0], t_[:, 1]))[:, None]], 1))[:2], 1).tolist() for t_ in PR.trib_polylines()]),
              open('/tmp/pf/kf20_plan.json', 'w'))
    _pix = [tuple(float(q) for q in pp.split(',')) for pp in os.environ['K20PIX'].split(';')] if os.environ.get('K20PIX') else ((1200, 340), (1150, 322), (1280, 380), (1205, 346))
    for (u_, v_) in _pix:
        r_ = cam.ray(float(u_), float(v_))
        lo, hi = 1000.0, 600000.0
        for _ in range(60):
            mid = 0.5 * (lo + hi); q_ = cam.pos + r_ * mid
            if q_[2] > -curv(q_[0], q_[1]):
                lo = mid
            else:
                hi = mid
        q_ = cam.pos + r_ * lo
        dg_ = bpy.context.evaluated_depsgraph_get()
        hit_ = bpy.context.scene.ray_cast(dg_, tuple(float(c_) for c_ in cam.pos), tuple(float(c_) for c_ in r_), distance=7e5)
        print('HIT', hit_[0], [round(c_) for c_ in hit_[1]], hit_[4].name if hit_[4] else None, round(float(coast_sd(hit_[1][0], hit_[1][1]))) if hit_[0] else None)
        print('PIX', u_, v_, [round(float(c_)) for c_ in q_], 'sd', round(float(coast_sd(q_[0], q_[1]))), 'cxs', round(float(coast_x_s(q_[1]))), 'raw', round(float(L.coast_x(q_[1]))))
    print('PLAN dumped'); sys.exit(0)
# v3 (moving test 3 / review-proof-v2 section 7): the wave leaves the stations at the onset of "multiplied" (75.85) and
# its front runs out along the lines for 0.95 s (28 frames) to the farthest town, a bright leading edge on each line,
# the towns coming up in order of their distance as it passes; the far towns beyond the web rise later (below)
T_WAVE = float(os.environ.get('K20TW', '1.10'))   # v4 (12-31, after the linear film time fix): 1.70 s gave a true 0.92 s front (~28 frames); 1.10 for ~17. Earlier (Bezier time, compressed): 1.50 s measured 16 frames, 1.70 18. v4: the web's farthest point (23 km) in 1.50 s: 0.80 s measured a 10-frame front, 1.35 s 15 frames (pixels' first-on times 10-90 %, held camera); 1.50 s for 16-17
WAVE_V = MAXND / T_WAVE


def film_value(mat, name='T'):
    """a Value node holding the film time: keyed at frames 1 and 60 with linear interpolation for the move, set once
    for a still"""
    vn_ = mat.node_tree.nodes.new('ShaderNodeValue'); vn_.name = name
    if MODE in ('move', 'control'):
        for f in (1, NF):
            vn_.outputs[0].default_value = film_t(f)
            vn_.outputs[0].keyframe_insert('default_value', frame=f)
        # v4 (12-31): Blender 5's layered actions have no action.fcurves: v3's try/except here failed silently and the
        # film time ran on the default Bezier between frames 1 and 60 (a smoothstep: 1.5x fast mid-clip), so every move
        # and control pass before 12-31 showed the wave compressed in frames. Now set through the channel bags, checked
        for fc in action_fcurves(mat.node_tree):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
            fc.extrapolation = 'LINEAR'
            FILM_T_CHECK.append([round(fc.evaluate(f) - film_t(f), 5) for f in (1, 16, 31, 46, 60)])
    else:
        vn_.outputs[0].default_value = TF
    return vn_.outputs[0]


def mat_wave_line(name, glow=0.0):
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
    # v4: each line ends at its town with a taper (alpha falls over the line's last 22 %): the line goes into the town's
    # lights, it does not stop at a point or run on to another station
    ash = N_.new('ShaderNodeAttribute'); ash.attribute_name = 'sh'
    fe = N_.new('ShaderNodeMapRange'); fe.interpolation_type = 'SMOOTHSTEP'; fe.inputs[1].default_value = 0.78; fe.inputs[2].default_value = 1.0
    fe.inputs[3].default_value = 1.0; fe.inputs[4].default_value = 0.0; Lk(ash.outputs['Fac'], fe.inputs[0])
    al3 = N_.new('ShaderNodeMath'); al3.operation = 'MULTIPLY'; Lk(al2.outputs[0], al3.inputs[0]); Lk(fe.outputs[0], al3.inputs[1])
    # v4.1 (review-proof-v4 KF20 fix 2, item 5): across the stroke ('xv' -1..1): the core keeps a soft 1 px shoulder;
    # the glow (a second, 15 px ribbon) falls off smoothly from its centre at low alpha
    axv = N_.new('ShaderNodeAttribute'); axv.attribute_name = 'xv'
    axa = N_.new('ShaderNodeMath'); axa.operation = 'ABSOLUTE'; Lk(axv.outputs['Fac'], axa.inputs[0])
    prof = N_.new('ShaderNodeMapRange'); prof.interpolation_type = 'SMOOTHSTEP'; Lk(axa.outputs[0], prof.inputs[0])
    prof.inputs[1].default_value = 0.0 if glow else 0.62; prof.inputs[2].default_value = 1.0
    prof.inputs[3].default_value = 1.0; prof.inputs[4].default_value = 0.0
    pk = N_.new('ShaderNodeMath'); pk.operation = 'MULTIPLY'; Lk(prof.outputs[0], pk.inputs[0]); pk.inputs[1].default_value = glow if glow else 1.0
    al4 = N_.new('ShaderNodeMath'); al4.operation = 'MULTIPLY'; al4.use_clamp = True; Lk(al3.outputs[0], al4.inputs[0]); Lk(pk.outputs[0], al4.inputs[1])
    al3 = al4
    tr = N_.new('ShaderNodeBsdfTransparent')
    mx = N_.new('ShaderNodeMixShader'); Lk(al3.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2])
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
mwg = mat_wave_line('web_glow', glow=float(os.environ.get('K20GLOW', '0.30')))
LINE_CORE_PX = float(os.environ.get('K20CORE', '5.0'))
LINE_GLOW_PX = float(os.environ.get('K20GLOWPX', '15.0'))


def _xv(ob, n):
    D.set_pattr(ob, 'xv', np.concatenate([-np.ones(n, np.float32), np.ones(n, np.float32)]))


for li, (P, nd, si, sh_) in enumerate(lines):
    zz = ground_z(P[:, 0], P[:, 1]) - curv(P[:, 0], P[:, 1]) + 40.0
    P3l = np.concatenate([P, zz[:, None]], 1)
    # v4.1 (item 5: "0.5 px at 390"): a 5 px core (v4: 2.6 -> 1.8 px) and a 15 px soft glow at low alpha, the same timing
    _xv(PR.ribbon(f'web{li}', P3l, cam, LINE_CORE_PX, mw, attrs={'tr': T_MUL0 + nd / WAVE_V, 'sh': sh_}), len(P3l))
    _xv(PR.ribbon(f'webg{li}', P3l + np.array([0, 0, -2.0]), cam, LINE_GLOW_PX, mwg, attrs={'tr': T_MUL0 + nd / WAVE_V, 'sh': sh_}), len(P3l))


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
                # v4 (item 1: "a cut-off plume"): the steam thins to nothing at its top: alpha falls with the puff's
                # place in the column (zero at the last puff) and with height inside the top puffs (no edge anywhere)
                hv_ = float(np.clip(h + 0.10 * max(nz, 0.0) * h, 0.0, 1.0))
                fade_ = 1.0 - (lambda x: x * x * (3 - 2 * x))(float(np.clip((hv_ - 0.40) / 0.60, 0.0, 1.0)))
                PA.append(float(np.clip(0.85 - 0.40 * h, 0.15, 1.0)) * fade_)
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
VILLAGES = []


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
            Ps.append(p[None] + tt[None] * al[:, None] + nn[None] * lt[:, None]); Ws.append(np.full(m, 0.38)); Ks.append(np.full(m, 3, int))   # v4.1: villages tagged 3
            VILLAGES.append((float(p[0]), float(p[1]), m))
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
Wt = Wt * (1 - 0.22 * np.clip((1.75 - dshl) / 1.5, 0, 1))          # the cloud's moon shadow dims the lights under it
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
td_ = np.full(len(dn), 0.20)          # v4: each light inside the web rises over 6 frames (v3 0.08 s: the near road towns popped in 3 frames)
far_ = dn > MAXND
if far_.any():
    dmax = float(dn[far_].max())
    q_ = (dn[far_] - MAXND) / max(dmax - MAXND, 1.0)
    # v4: the far front overlaps the web's last 30 % and runs on to 77.70 (inside "power,", ends 77.84), each far light
    # rising over 0.45 s, so the far band climbs over ~25 frames with no frame-to-frame step
    tr_[far_] = T_MUL0 + 0.70 * T_WAVE + (77.70 - T_MUL0 - 0.70 * T_WAVE) * q_ ** 0.8
    td_[far_] = 0.45
tr_ = np.where(ours, -1.0e6, tr_)
DMAX_FAR = float(dn[far_].max()) if far_.any() else None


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


# v4.1 (review-proof-v4 KF20 fix 3, item 5: "dust or frost"; "dashed single-pixel strings" that also became the dive's
# dashed streaks): every town and village is a soft glow pool on the ground (pool_mesh: a disc, its light falling off
# from the centre, sized by the place's size, the home city the largest and brightest), and over it only a few points:
# one per POINT_CELL px cell on screen (its brightest), drawn a little larger; the road lamps and the farms (the dashed
# strings) are gone. The pools rise with the same front as the points (tr, td per pool).
POINT_CELL = float(os.environ.get('K20CELL', '9'))
POOL_K = float(os.environ.get('K20POOL', '2.2'))
_keep_pts = (Kd != 1) & (Kd != 2) & (Kd != 3)          # v4.1: road lamps, farms and the villages' strung points out
_pu, _pv, _ = cam.px(P3)
_csz = np.where(ours, 4.0, POINT_CELL)                    # the home city a denser field of points than the towns
_cell = np.floor(_pu / _csz).astype(np.int64) * 100000 + np.floor(_pv / _csz).astype(np.int64) + np.where(ours, 7 * 10 ** 12, 0)
_ord = np.lexsort((-Wt, _cell))
_first = np.zeros(len(P3), bool)
_cs = _cell[_ord]
_first[_ord[np.concatenate([[True], _cs[1:] != _cs[:-1]])]] = True
_keep_pts &= _first
N_PTS_V4 = int(len(P3))
P3, rad, colp, Wt, tr_, td_, far_, Kd, P2 = P3[_keep_pts], rad[_keep_pts] * 1.25, colp[_keep_pts], Wt[_keep_pts] * 1.35, tr_[_keep_pts], td_[_keep_pts], far_[_keep_pts], Kd[_keep_pts], P2[_keep_pts]
D.points('lights', P3, rad, mat_timed_lights('lights', 4.0), attrs={'col': colp, 'w': Wt, 'tr': tr_.astype(np.float32), 'td': td_.astype(np.float32)})
LIGHT_TR = (tr_, td_, far_)


def mat_pool(name):
    """a town's glow on the ground: emission of 'col' x 'w', its alpha and light falling off from the centre
    ((1 - r^2)^2 on the disc's radius 'r'), risen 0.35 -> 1 between film times tr and tr + td"""
    m = bpy.data.materials.new(name)
    nt = D.nodes(m); N_ = nt.nodes; Lk = nt.links.new
    T_ = film_value(m)
    ac = N_.new('ShaderNodeAttribute'); ac.attribute_name = 'col'
    aw = N_.new('ShaderNodeAttribute'); aw.attribute_name = 'w'
    ar = N_.new('ShaderNodeAttribute'); ar.attribute_name = 'r'
    atr = N_.new('ShaderNodeAttribute'); atr.attribute_name = 'tr'
    atd = N_.new('ShaderNodeAttribute'); atd.attribute_name = 'td'
    def M(op, a_, b_=None):
        n_ = N_.new('ShaderNodeMath'); n_.operation = op
        for i_, v_ in enumerate((a_, b_)):
            if v_ is None:
                continue
            if isinstance(v_, (int, float)):
                n_.inputs[i_].default_value = float(v_)
            else:
                Lk(v_, n_.inputs[i_])
        return n_.outputs[0]
    r2 = M('MULTIPLY', ar.outputs['Fac'], ar.outputs['Fac'])
    f1 = M('MAXIMUM', M('SUBTRACT', 1.0, r2), 0.0)
    fall = M('MULTIPLY', f1, f1)
    t1 = M('ADD', atr.outputs['Fac'], atd.outputs['Fac'])
    mr = N_.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['To Min'].default_value = 0.35
    Lk(T_, mr.inputs['Value']); Lk(atr.outputs['Fac'], mr.inputs['From Min']); Lk(t1, mr.inputs['From Max'])
    hz = N_.new('ShaderNodeGroup'); hz.node_tree = bpy.data.node_groups['A_Haze']; Lk(ac.outputs['Color'], hz.inputs['Color'])
    e = N_.new('ShaderNodeEmission'); Lk(hz.outputs[0], e.inputs['Color'])
    # additive: the glow adds light to the ground under it, never darkens it (a first test with an alpha mix drew the
    # small, not yet risen pools as dark holes)
    Lk(M('MULTIPLY', M('MULTIPLY', aw.outputs['Fac'], mr.outputs['Result']), fall), e.inputs['Strength'])
    tr = N_.new('ShaderNodeBsdfTransparent')
    ad = N_.new('ShaderNodeAddShader'); Lk(tr.outputs[0], ad.inputs[0]); Lk(e.outputs[0], ad.inputs[1])
    o = N_.new('ShaderNodeOutputMaterial'); Lk(ad.outputs[0], o.inputs['Surface'])
    return m


def pool_mesh(name, places, mat, seg=28):
    """places: [(x, y, radius m, colour lin3, strength, tr, td)] -> one mesh of ground discs"""
    V_, F_, A_ = [], [], {k: [] for k in ('r', 'w', 'tr', 'td')}
    C_ = []
    for (x, y, rm, cc, w_, t_r, t_d) in places:
        o = len(V_)
        rings = (0.0, 0.35, 0.7, 1.0)
        for ri, rr in enumerate(rings):
            nseg = 1 if ri == 0 else seg
            for k in range(nseg):
                a_ = 2 * math.pi * k / nseg
                px_, py_ = x + rr * rm * math.cos(a_), y + rr * rm * math.sin(a_)
                V_.append((px_, py_, float(ground_z(np.array([px_]), np.array([py_]))[0]) - float(curv(px_, py_)) + 45.0))   # 45 m: over the terrain mesh's facets (6 m let hill facets cut holes in a glow)
                A_['r'].append(rr); A_['w'].append(w_); A_['tr'].append(t_r); A_['td'].append(t_d); C_.append(cc)
        for k in range(seg):
            F_.append([o, o + 1 + k, o + 1 + (k + 1) % seg])
        for ri in range(1, len(rings) - 1):
            b0 = o + 1 + (ri - 1) * seg; b1 = b0 + seg
            for k in range(seg):
                F_.append([b0 + k, b0 + (k + 1) % seg, b1 + (k + 1) % seg, b1 + k])
    pa = {k: np.array(v, np.float32) for k, v in A_.items()}
    pa['col'] = np.array(C_, np.float32)
    return D.mesh(name, np.array(V_), F_, mat=mat, pattrs=pa)


LINE_TOWNS = set(int(np.argmin(np.hypot(TP[:, 0] - P[-1, 0], TP[:, 1] - P[-1, 1]))) for (P, nd, si, sh_) in lines) | \
    set(int(np.argmin(np.hypot(TP[:, 0] - P[0, 0], TP[:, 1] - P[0, 1]))) for (P, nd, si, sh_) in lines)
POOLS = []
_cool, _warmw, _home = D.lin3('#C8D8F4'), D.lin3('#FFD9A8'), D.lin3('#FFE4C0')
for ti, (x, y, s_) in enumerate(T):
    dct = math.hypot(x - CP[0], y - CP[1])
    if dct > 160000 or coast_sd(x, y) > -100:
        continue
    if not B.frustum_keep(cam, np.array([[x, y, 0.0]]), margin=0.10, maxd=6.0e5)[0]:
        continue
    o_ = int(np.argmin([math.hypot(x - sx, y - sy) for (sx, sy) in STATIONS]))
    dn_ = math.hypot(x - STATIONS[o_][0], y - STATIONS[o_][1]) * 1.15
    if dn_ <= MAXND:
        t_r, t_d = T_MUL0 + dn_ / WAVE_V, 0.20
    else:
        dmax_ = DMAX_FAR if DMAX_FAR else dn_
        q_ = (dn_ - MAXND) / max(dmax_ - MAXND, 1.0)
        t_r, t_d = T_MUL0 + 0.70 * T_WAVE + (77.70 - T_MUL0 - 0.70 * T_WAVE) * min(q_, 1.0) ** 0.8, 0.45
    rm = (450.0 + 1700.0 * s_)
    rm = min(rm, 0.85 * float(-coast_sd(x, y)))                    # a glow stays on its land (far pools smeared over the sea)
    wk = 0.10 + 0.32 * s_
    if ti in LINE_TOWNS:
        wk = max(wk, 0.22)                                         # every power line ends in a lit place (no floating stroke)
        rm = max(rm, 900.0)
    POOLS.append((x, y, rm, _cool, POOL_K * wk, t_r, t_d))
# villages: one small pool each (their dashed strings gone)
VP = []
for (vx, vy, vm) in VILLAGES:
    if coast_sd(vx, vy) > -60 or math.hypot(vx - CP[0], vy - CP[1]) > 120000:
        continue
    if not B.frustum_keep(cam, np.array([[vx, vy, 0.0]]), margin=0.05, maxd=6.0e5)[0]:
        continue
    o_ = int(np.argmin([math.hypot(vx - sx, vy - sy) for (sx, sy) in STATIONS]))
    dn_ = math.hypot(vx - STATIONS[o_][0], vy - STATIONS[o_][1]) * 1.15
    if dn_ <= MAXND:
        t_r, t_d = T_MUL0 + dn_ / WAVE_V, 0.20
    else:
        dmax_ = DMAX_FAR if DMAX_FAR else dn_
        t_r, t_d = T_MUL0 + 0.70 * T_WAVE + (77.70 - T_MUL0 - 0.70 * T_WAVE) * min((dn_ - MAXND) / max(dmax_ - MAXND, 1.0), 1.0) ** 0.8, 0.45
    POOLS.append((vx, vy, min(260.0 + 4.0 * vm, 0.85 * float(-coast_sd(vx, vy))), _cool, POOL_K * (0.05 + 0.0008 * vm), t_r, t_d))
    VP.append((vx, vy, t_r, t_d))
# each village keeps one light at its centre (a single soft point over its small glow)
if VP:
    VP = np.array(VP)
    _vz = ground_z(VP[:, 0], VP[:, 1]) - curv(VP[:, 0], VP[:, 1]) + 4.0
    _V3 = np.stack([VP[:, 0], VP[:, 1], _vz], 1)
    D.points('village_lights', _V3, np.linalg.norm(_V3 - CP, axis=1) * 1.35 / cam.fpx, mat_timed_lights('vlights', 4.0),
             attrs={'col': np.repeat(D.lin3('#D6E6FF')[None], len(_V3), 0), 'w': np.full(len(_V3), 0.55, np.float32),
                    'tr': VP[:, 2].astype(np.float32), 'td': VP[:, 3].astype(np.float32)})
# the home city: the largest, warmest, brightest pool, on throughout
POOLS.append((HOME[0], HOME[1], min(2600.0, 0.85 * float(-coast_sd(HOME[0], HOME[1])) + 900.0), _home, POOL_K * 0.36, -1.0e6, 0.1))
pool_ob = pool_mesh('town_pools', POOLS, mat_pool('pools'))
if os.environ.get('K20NOPOOL'):
    pool_ob.hide_render = True
N_POOLS = len(POOLS)

# ---------------------------------------------------------------- the one cloud (v3), at night: moonlit, no underglow, lifted
# v3 (review-proof-v2 KF20 fix 6: "parked on the ground"): the cloud lifted CLOUD_LIFT over the city here (a dark gap of
# sky between its floor and the city's glow), a moonlit rim on its edge, its moon shadow on the land (computed with the
# lift)
# v4.1 (item 4): the v4.1 cloud (pcloud.cloud41: each lobe's edge soft in the surface, no compositor feather), placed
# over our city by cloud_xf; moonlit: the body as v4 (a cool night body, crevices at most 25 % darker), its rim of
# moonlight on the edges that turn toward the moon (high, south-east: the top and right edges), at least 1.4x the body
def _night_colours(Vl, CN_, H_, AO_):
    nsoft = PC.soft_normals(Vl, CN_, H_[H_[:, 4] < 2])
    hgt = np.clip((Vl[:, 2] - K.CBASE) / 900.0, 0, 1)
    # v4.1 (item 4: "a moonlit top rim at least 1.4x the body"): the moon (high, south-east) lights the lobes' tops
    # sharply (lam^3.5, 0.6) on a darker body, so the crowns read as a moonlit rim over a shadowed mass at phone size
    lam = np.clip((nsoft @ MOON_TOP + 0.10) / 1.10, 0, 1) ** float(os.environ.get('K20MPOW', '3.5'))
    body = D.lin3('#262A4E')[None] * (1 - hgt[:, None]) + D.lin3('#363C6C')[None] * hgt[:, None]
    body = body + D.lin3('#C4CCF0')[None] * (lam * float(os.environ.get('K20MK', '0.60')))[:, None]
    occ = np.clip((AO_ - 0.30) / 0.65, 0, 1)
    body = body * (0.75 + 0.25 * occ)[:, None]
    down = np.clip(-CN_[:, 2], 0, 1) ** 2
    body = body * (1 - down[:, None]) + D.lin3('#262A4C')[None] * down[:, None]
    return body.astype(np.float32), nsoft.astype(np.float32)


CL20_BAND = float(os.environ.get('K20BAND', '5'))
# the moon stands high (elevation 53 deg): its light rims the cloud's upper outline; the rim's direction is the moon's
# lifted halfway to the zenith, so the silver edge runs over the tops, not round the belly
MOON_TOP = (moon + np.array([0.0, 0.0, 1.0])); MOON_TOP = MOON_TOP / np.linalg.norm(MOON_TOP)
cl, H, CAO, CL41 = PC.cloud41('cloudn', cam.pos, cam.fpx, CL20_BAND, colours=_night_colours, cam=cam,
                              xform=lambda V_: cloud_xf(V_, CLOUD_LIFT), hscale=CL20_S,
                              mat_kw=dict(sun=MOON_TOP, rim_col='#E8ECFF', rim_k=float(os.environ.get('K20RIM', '1.0')), rim_lo=1.0, rim_in=0.6, rim_out=4.0, haze_scale=1.0))
# (v4.1: the moon rim's band reaches into the opaque skin: 1.0-3.2 x the edge band; at 0.35-2.4 (KF02's sun rim) it sat
#  where the edge is already thin and measured 0.83x the body)
# R4 (KF21, cognitive): honey light rising from each town in frame as a soft column toward one forming haze
if KID == 21:
    _hm = bpy.data.materials.new('honeycol'); _nt = D.nodes(_hm); _N = _nt.nodes; _Lk = _nt.links.new
    _e = _N.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = D.lin('#FFC870'); _e.inputs['Strength'].default_value = 0.9
    _at = _N.new('ShaderNodeAttribute'); _at.attribute_name = 'w'; _Lk(_at.outputs['Fac'], _e.inputs['Strength'])
    _tr = _N.new('ShaderNodeBsdfTransparent'); _ad = _N.new('ShaderNodeAddShader'); _Lk(_tr.outputs[0], _ad.inputs[0]); _Lk(_e.outputs[0], _ad.inputs[1])
    _o = _N.new('ShaderNodeOutputMaterial'); _Lk(_ad.outputs[0], _o.inputs['Surface'])
    _ncol = 0
    for _ti, (_tx, _ty) in enumerate(TP):
        _u, _v, _z = cam.px(np.array([_tx, _ty, 0.0]))
        if not (20 < _u < 1900 and 200 < _v < 1060 and _z > 0) or TS[_ti] < 0.25:
            continue
        _g = float(ground_z(_tx, _ty) - curv(_tx, _ty))
        _hc = 700.0 + 1600.0 * float(TS[_ti])
        _hh = np.linspace(0, _hc, 40)
        _P3 = np.stack([np.full(40, _tx), np.full(40, _ty), _g + _hh], 1)
        _w = (0.55 * (1 - _hh / _hc) ** 1.3).astype(np.float32)
        PR.ribbon('honeycol%d' % _ti, _P3, cam, 5.0 + 12.0 * float(TS[_ti]), _hm, attrs={'w': _w})
        _ncol += 1
    print('HONEY_COLUMNS', _ncol)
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
CV = np.array([v.co for v in cl.data.vertices])
uu, vv_, _ = cam.px(CV)
sh_u, sh_v, _ = cam.px(np.array([sh_c[0], sh_c[1], 30.0 - float(curv(sh_c[0], sh_c[1]))]))
info = dict(build_s=round(time.time() - t0, 1), spp=spp, film_t=TF, n_lights=int(len(P3)), n_farms=int((Kd == 2).sum()), n_lines=len(lines),
            lines_dropped_cloud=n_drop_cloud, lines_dropped_cross=n_drop_cross, wave_v=round(WAVE_V), stations_px=st_px,
            cloud_width_px=round(float(uu.max() - uu.min()), 1), cloud_base_px=round(float(vv_.max()), 1), cloud_lift_m=round(CLOUD_LIFT), city_top_v=round(CITY_TOP_V, 1), cloud41=CL41,
            cloud_shadow_px=[round(float(sh_u)), round(float(sh_v))], n_points_v4=N_PTS_V4, n_points=int(len(P3)), n_pools=N_POOLS, sea_fraction=round(sea_fraction(cam), 3), light_diam_px=2.3)
info['film_t_minus_linear'] = FILM_T_CHECK[:3]
print('INFO', info)
if os.environ.get('K20PROBE'):
    dg_ = bpy.context.evaluated_depsgraph_get()
    for pp in os.environ['K20PROBE'].split(';'):
        u_, v_ = (float(q) for q in pp.split(','))
        r_ = cam.ray(u_, v_); o_ = tuple(float(c_) for c_ in cam.pos)
        for _k in range(4):
            h_ = bpy.context.scene.ray_cast(dg_, o_, tuple(float(c_) for c_ in r_), distance=7e5)
            print('PROBE', pp, _k, h_[0], h_[4].name if h_[4] else None, [round(c_) for c_ in h_[1]])
            if not h_[0]:
                break
            o_ = tuple(float(c_) for c_ in (np.array(h_[1]) + r_ * 0.5))
    sys.exit(0)
OUT = K.PROOF + '/renders'
if MODE == 'still':
    TEST = os.environ.get('PTEST')                      # v3: test renders go to /tmp/pf, never over the deliverable
    out = R4.THUMBS + '/' + R4.tname(KK)
    info['render'] = D.render(out)
    print('RENDER', info['render'])
    info.update(id=KID, t=KK['t'], line=KK['line'], fam='region', cloud_px=[round(float(q)) for q in (np.ptp(cam.px(CLW)[0]),)], text=[])
    json.dump(info, open('%s/KF%02d.json' % (R4.MEAS, KID), 'w'), indent=1, default=float)
elif MODE == 'move':
    fr = [int(v) for v in sys.argv[4:6]] if len(sys.argv) > 5 else [1, NF]
    fdir = f'{K.PROOF}/frames/kf20'
    os.makedirs(fdir, exist_ok=True)
    info['cams'] = [dict(f=f, t=round(film_t(f), 4), pos=[round(float(q), 1) for q in c.pos], bearing=round(c.bearing, 3), pitch=round(c.pitch, 3), lens=round(c.lens, 3),
                         stations_px=[[round(float(q), 1) for q in c.px(np.array([sx, sy, 100.0]))[:2]] for (sx, sy) in STATIONS],
                         cloud_px=[round(float(q[0]), 1) for q in c.px(cloud_xf(np.array([[K.CC[0], K.CC[1], K.CBASE]]), CLOUD_LIFT))[:2]])
                    for f, c in enumerate(CAMS, 1)]
    info['stations_world'] = [list(map(float, st_)) for st_ in STATIONS]
    info['wave'] = dict(T_MUL0=T_MUL0, T_WAVE=T_WAVE, MAXND=MAXND, n_far=int(LIGHT_TR[2].sum()), far_rise=[T_MUL0 + 0.70 * T_WAVE, 77.70 + 0.45])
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
