"""U5-SPEC-EXTRACT: write unit5-build/spec/*.json (kit/build_unit.py layers) from the accepted v7 dump.

Pure Python + numpy, no Blender. Every value is read from:
  - unit5-build/dump/dump-v7.json  (object census of the 754 build objects, check_dump v7 PASS)
  - unit5-build/dump/v7.json + v7.{mw,col,pres}.f32/u8  (Blender-evaluated every frame 1-3236)
  - work/u5-gen-inputs/retime.json (reviewed right way 14:03 Dec 26: 17 voice inserts, 3236 -> 3380)
  - work/u5-gen-inputs/FINDINGS.md must-fix F1-F15 (each applied below or owned by a named job)
  - unit5-build/audio/sound.json (U5-AUDIO output)

Method (why it is not the Unit 3/4 extractor):
  v7 has no keyed animation worth reading: 9,286 fcurves are per-frame bakes (8.95 M keys) and absence
  is shrink-to-zero / zero alpha. So channels are re-derived from the EVALUATED dump (world matrix and
  object colour every frame), sampled on the GEN timeline (retime holds = the v7 frame before the insert),
  and refit to minimal exact piecewise polynomial keys (kit/sparse_keys.fit_keys with explicit greedy
  breaks; tolerances below). Absence becomes CONSTANT hide_render runs (u5-hide-render.json), never scale 0.
F1: one film frame. v7 built its data frame from camera rotations (TURN, 55.8 deg off world Z). The frame
  axes are measured here from the three axis rod families (lines through O, SVD), and every placement is
  rotated rigidly about O so X=SIZE, Y=HISTORY, Z=SPEED=world up. The camera path is rotated the same way
  (picture identical before the F11 camera fixes, which the U5-CAM-RIG owner applies).
Run: render-slot/cpulock --job U5-SPEC-EXTRACT -- nice -n 15 python3 unit5-build/extract_spec_u5.py
"""
import collections, hashlib, json, math, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
SPEC = os.path.join(HERE, 'spec')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S  # noqa: E402
import timing  # noqa: E402

def P(p): return os.path.join(ROOT, p)
def load(p): return json.load(open(P(p)))
def sha256(p):
    h = hashlib.sha256()
    with open(P(p), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def R9(v): return [round(float(x), 9) for x in v]

DD = 'unit5-build/dump/'
INPUTS = [DD + 'dump-v7.json', DD + 'v7.json', DD + 'v7.mw.f32', DD + 'v7.col.f32', DD + 'v7.pres.u8',
          'work/u5-gen-inputs/retime.json', 'work/u5-gen-inputs/chunks-gen.json', 'unit5-build/audio/sound.json',
          'unit5-build/build-objects.json']
for p in INPUTS:
    assert os.path.exists(P(p)), ('input missing (refused by name)', p)
inv = load(DD + 'dump-v7.json'); ev = load(DD + 'v7.json')
retime = load('work/u5-gen-inputs/retime.json'); chunks = load('work/u5-gen-inputs/chunks-gen.json')
F0, F1 = inv['frames']; assert (F0, F1) == (1, 3236), inv['frames']
assert ev['sha256_before'] == ev['sha256_after'], 'reference blend changed during the dump'
assert ev['n_frames'] == F1 and ev['not_evaluated'] == [] and ev['unreadable'] == {}, 'dump incomplete'
for fn, want in ev['files_sha256'].items():
    assert sha256(DD + fn) == want, ('dump array differs from its accepted hash', fn)
objs = {o['name']: o for o in inv['objects']}
assert len(objs) == inv['counts']['objects'] == 754
K = ev['keys']; NK = len(K); kidx = {n: i for i, n in enumerate(K)}
mw = np.fromfile(P(DD + 'v7.mw.f32'), np.float32).reshape(F1, NK, 3, 4).astype(np.float64)
col = np.fromfile(P(DD + 'v7.col.f32'), np.float32).reshape(F1, NK, 4).astype(np.float64)
pres = np.fromfile(P(DD + 'v7.pres.u8'), np.uint8).reshape(F1, NK)
assert set(objs) <= set(K), sorted(set(objs) - set(K))[:5]
wsc = np.linalg.norm(mw[:, :, :, :3], axis=2).max(axis=2)
# drawn = evaluated present AND world scale above 1e-3 AND object-colour alpha above 0.01: every v7 material
# is 'Glass * object emission' / 'Print / *' mixing transparency by Object Info alpha (dump materials).
for mn, m in inv['materials'].items():
    assert 'ShaderNodeObjectInfo' in m['nodes']['types'] and 'ShaderNodeBsdfTransparent' in m['nodes']['types'], mn
VIS = (pres > 0) & (wsc > 1e-3) & (col[:, :, 3] > 0.01)

# ---------------------------------------------------------------- timeline: v7 -> GEN (F14)
EDITS = [tuple(e) for e in retime['edits']]
W = timing.remap_fn(EDITS)
G1 = W(F1); assert G1 == retime['total_new'] == 3380, G1
GEN2V7 = np.zeros(G1 + 1, dtype=int)          # GEN frame -> v7 frame shown (inserted frames hold the frame before)
for f in range(1, F1 + 1):
    GEN2V7[W(f)] = f
for g in range(1, G1 + 1):
    if GEN2V7[g] == 0: GEN2V7[g] = GEN2V7[g - 1]
assert GEN2V7[1] == 1 and all(GEN2V7[W(f)] == f for f in range(1, F1 + 1))
GF = np.arange(1, G1 + 1)
GV = GEN2V7[1:] - 1                             # index into v7 arrays for every GEN frame

# ---------------------------------------------------------------- F1 film frame (measured)
def axis_dir(prefix, f=900):
    ix = [kidx[n] for n in K if n.startswith(prefix + ' ') and '#' not in n and VIS[f - 1, kidx[n]]]
    Pt = mw[f - 1, ix, :, 3]; c = Pt.mean(0); u, s, vt = np.linalg.svd(Pt - c)
    return c, vt[0], s, len(ix)
cX, dX, sX, nX = axis_dir('Axis size'); cY, dY, sY, nY = axis_dir('Axis history'); cZ, dZ, sZ, nZ = axis_dir('Axis speed')
# O: least-squares meeting point of the three axis lines
A = np.zeros((3, 3)); b = np.zeros(3)
for c, d in ((cX, dX), (cY, dY), (cZ, dZ)):
    Mp = np.eye(3) - np.outer(d, d); A += Mp; b += Mp @ c
O = np.linalg.solve(A, b)
line_err = max(np.linalg.norm(np.cross(O - c, d)) for c, d in ((cX, dX), (cY, dY), (cZ, dZ)))
# orient each axis toward its '+' rods
def plus_sign(prefix, d, f=900):
    ix = [kidx[n] for n in K if n.startswith(prefix + ' + ') and '#' not in n]
    return d if np.dot(mw[f - 1, ix, :, 3].mean(0) - O, d) > 0 else -d
dX, dY, dZ = plus_sign('Axis size', dX), plus_sign('Axis history', dY), plus_sign('Axis speed', dZ)
ortho = max(abs(np.dot(dX, dY)), abs(np.dot(dX, dZ)), abs(np.dot(dY, dZ)))
assert line_err < 1e-4 and ortho < 1e-3, ('v7 axis rods are not one orthogonal frame', line_err, ortho)
RV = np.array([dX, dY, dZ])                    # rows: v7 frame axes; RV @ v = coordinates in the film frame
U, _, Vt = np.linalg.svd(RV); RV = U @ Vt      # nearest proper rotation
assert np.linalg.det(RV) > 0.999, ('v7 frame is not right-handed (X x Y != Z)', np.linalg.det(RV))
tilt_deg = math.degrees(math.acos(min(1.0, abs(float(dZ[2])))))
def to_gen_point(p): return O + RV @ (p - O)

# ---------------------------------------------------------------- classification (consumer-led)
def fam(n):
    return re.split(r' \||\s•|\s[+−]\s|\s\d', n)[0].strip()
drawn = {n: bool(VIS[:, kidx[n]].any()) for n in objs}
KIT_ARROW = ('Arc', 'Shaft', 'Head', 'Arrow base', 'Pin', 'Nucleus', 'Glow run', 'Common run', 'Mean')
KIT_LABEL = ('Tag',)
cls = {}
for n, o in objs.items():
    f = fam(n)
    if o['type'] == 'CAMERA': cls[n] = 'camera'
    elif not drawn[n]: cls[n] = 'not_drawn'
    elif f in KIT_ARROW or n.startswith(KIT_ARROW): cls[n] = 'kit_arrow'
    elif f in KIT_LABEL: cls[n] = 'kit_label'
    else: cls[n] = 'library'
kept = sorted(n for n, c in cls.items() if c in ('library', 'kit_label'))
census = collections.Counter(cls.values())

# ---------------------------------------------------------------- per-object GEN tracks
def gen_world(n):
    i = kidx[n]
    M = mw[GV, i]                                # (G1,3,4) v7 world matrices on the GEN timeline
    Rw = np.einsum('ij,fjk->fik', RV, M[:, :, :3])
    t = O + (M[:, :, 3] - O) @ RV.T
    return Rw, t
def gen_vis(n): return VIS[GV, kidx[n]]
def runs_of(v):
    out, s0 = [], None
    for g, x in enumerate(v, 1):
        if x and s0 is None: s0 = g
        if not x and s0 is not None: out.append([s0, g - 1]); s0 = None
    if s0 is not None: out.append([s0, len(v)])
    return out

def mat_to_quat(m):
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2; w = .25 * s; x = (m[2, 1] - m[1, 2]) / s; y = (m[0, 2] - m[2, 0]) / s; z = (m[1, 0] - m[0, 1]) / s
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; w = (m[2, 1] - m[1, 2]) / s; x = .25 * s; y = (m[0, 1] + m[1, 0]) / s; z = (m[0, 2] + m[2, 0]) / s
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; w = (m[0, 2] - m[2, 0]) / s; x = (m[0, 1] + m[1, 0]) / s; y = .25 * s; z = (m[1, 2] + m[2, 1]) / s
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; w = (m[1, 0] - m[0, 1]) / s; x = (m[0, 2] + m[2, 0]) / s; y = (m[1, 2] + m[2, 1]) / s; z = .25 * s
    q = np.array([w, x, y, z]); return q / np.linalg.norm(q)

def decompose(Rw):
    # Blender world matrix: column k = scaled local axis k; norm over rows (axis 1 of (F,3,3)) = per column
    s = np.sqrt((Rw ** 2).sum(axis=1))
    q = np.zeros((len(Rw), 4)); prev = None
    for f in range(len(Rw)):
        if s[f].min() < 1e-12:
            q[f] = prev if prev is not None else [1, 0, 0, 0]; continue
        r = Rw[f] / s[f]
        qq = mat_to_quat(r)
        if prev is not None and np.dot(qq, prev) < 0: qq = -qq
        q[f] = qq; prev = qq
    return s, q

# ---------------------------------------------------------------- sparse refit (greedy exact breaks)
def _fits(xs, ys, tol, max_deg=2):
    for deg in range(0, max_deg + 1):
        if len(xs) <= deg: return True
        p = np.polyfit(xs - xs[0], ys, deg)
        if np.abs(np.polyval(p, xs - xs[0]) - ys).max() <= tol: return True
    return False
def greedy_breaks(xs, ys, tol, max_deg=2):
    n = len(xs); br = [0]; i = 0
    while i < n - 1:
        lo, hi = i + 1, n - 1           # largest j with an exact fit on [i, j] (exponential then binary search)
        step = 1; j = i + 1
        while j < n - 1 and _fits(xs[i:min(n, i + 2 * step) + 1], ys[i:min(n, i + 2 * step) + 1], tol, max_deg):
            j = min(n - 1, i + 2 * step); step *= 2
        lo, hi = j, min(n - 1, i + 2 * step)
        while lo < hi:
            m = (lo + hi + 1) // 2
            if _fits(xs[i:m + 1], ys[i:m + 1], tol, max_deg): lo = m
            else: hi = m - 1
        i = max(lo, i + 1); br.append(i)
    return [float(xs[k]) for k in br]
TOL = {'location': 2e-5, 'rotation_quaternion': 2e-5, 'scale': 2e-5, 'color': 2e-4}
def refit(xs, ys, tol):
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    if np.abs(ys - ys[0]).max() <= tol: return None, float(ys[0]), 0.0
    br = greedy_breaks(xs, ys, tol)
    keys, rep = S.fit_keys(list(xs), list(ys), breaks=br, tol=tol * 1.0001)
    err, wf = S.max_error(keys, list(xs), list(ys))
    # least-squares piece + exact end values: bound 2.5 tol (colour 5e-4 = 0.13 of an 8-bit step)
    assert err <= tol * 2.5, ('refit error over tolerance', err, wf, tol)
    S.validate_keys(keys)
    return keys, None, err

def hold_hidden(v, vis):
    """Values on hidden frames are not drawn: hold the nearest drawn value so the fit never spends keys on a
    shrink-to-zero the hide_render run already removes (F: absence = hide_render, never scale 0)."""
    v = v.copy(); idx = np.flatnonzero(vis)
    if len(idx) == 0: return v
    near = idx[np.clip(np.searchsorted(idx, np.arange(len(v))), 0, len(idx) - 1)]
    prev = idx[np.clip(np.searchsorted(idx, np.arange(len(v))) - 1, 0, len(idx) - 1)]
    pick = np.where(np.abs(prev - np.arange(len(v))) <= np.abs(near - np.arange(len(v))), prev, near)
    v[~vis] = v[pick[~vis]]
    return v

# ---------------------------------------------------------------- F5: story-order shifts (GEN frames)
MOM = load('work/u5-gen-inputs/moments.json')
SPEED_WORD_GEN = [m['gen'] for m in MOM if m.get('word') == 'speed'][0]  # reviewed moments.json; speed axis grows on it
assert SPEED_WORD_GEN == W([m['v7'] for m in MOM if m.get('word') == 'speed'][0])
first_speed_axis = min(runs_of(gen_vis(n))[0][0] for n in objs if n.startswith('Axis speed ') and drawn[n])
SHIFT = {'Axis speed': SPEED_WORD_GEN - first_speed_axis}

def shifted(xs_vals, vis, sh):
    if sh == 0: return xs_vals, vis
    out = np.roll(xs_vals, sh, axis=0); vv = np.roll(vis, sh)
    if sh < 0: out[sh:] = xs_vals[-1]; vv[sh:] = vis[-1]
    else: out[:sh] = xs_vals[0]; vv[:sh] = vis[0]
    return out, vv

# ---------------------------------------------------------------- build layers
layout, channels, static, hide = {}, [], [], {}
fit_report = collections.Counter(); worst = collections.defaultdict(float)
ONLY_ARROWS = '--only-arrows' in sys.argv   # U5-ARROW-3D-2: rewrite arrows.json only (camera/anim untouched)
for n in ([] if ONLY_ARROWS else kept):
    o = objs[n]
    if o['parent']: raise SystemExit('parented kept object needs local decomposition: %s' % n)
    Rw, t = gen_world(n); vis = gen_vis(n)
    sh = SHIFT.get(fam(n), 0)
    s, q = decompose(Rw)
    c = col[GV, kidx[n]]
    tr = dict(location=t, rotation_quaternion=q, scale=s, color=c)
    for k in tr:
        tr[k], vv = shifted(tr[k], vis, sh)
    vis = vv
    hide[n] = dict(runs=runs_of(vis), group='u5_props:' + fam(n))
    first = np.flatnonzero(vis)[0]
    layout[n] = dict(type=o['type'], group='u5_props:' + fam(n), collection='U5 | ' + fam(n), parent=None,
                     parent_type='OBJECT', mpi=[[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
                     loc=R9(tr['location'][first]), rot_mode='QUATERNION', rot_quaternion=R9(tr['rotation_quaternion'][first]),
                     scale=R9(tr['scale'][first]), delta=None, hide_render=False, hide_viewport=False, visible=True,
                     color=R9(tr['color'][first]), cycles_vis=o.get('cycles_vis'), holdout=False, shadow_catcher=False,
                     materials=o['materials'], mat_link=o['mat_link'], data=o['data'], modifiers=[], constraints=[],
                     custom_props={}, label_kit=(cls[n] == 'kit_label'))
    for path, arr in tr.items():
        for idx in range(arr.shape[1]):
            ys = hold_hidden(arr[:, idx], vis)
            keys, val, err = refit(GF, ys, TOL[path])
            worst[path] = max(worst[path], err)
            row = dict(action=n + ' | GEN', owner_kind='OBJECT', owner=n, data=None, path=path, index=idx,
                       extend='CONSTANT', source='v7 eval (refit)', fix='F1 film frame' + (', F5 shift %+d' % sh if sh else ''))
            if keys is None:
                row.update(keys=None, value=round(val, 9)); static.append(row); fit_report['static'] += 1
            else:
                row['keys'] = keys; channels.append(row); fit_report['keys'] += len(keys); fit_report['animated'] += 1

# F8 tags: style B growth at their own GEN entrance (kit grow from a 3% dot, apex 16 f), exit shrink (F13);
# leader pieces are dropped (2 tags on screen with their arrows -> no leader lines, story-order rule).
TAG_DROPPED = sorted(n for n in kept if fam(n) == 'Tag' and 'leader' in n)
kept_tags = sorted(n for n in kept if fam(n) == 'Tag' and n not in TAG_DROPPED)
for n in TAG_DROPPED:
    layout.pop(n, None); hide.pop(n, None)
channels = [c for c in channels if c['owner'] not in TAG_DROPPED]
static = [c for c in static if c['owner'] not in TAG_DROPPED]
tag_growth = {}
for n in ([] if ONLY_ARROWS else kept_tags):
    L = hide[n]['runs'][0][0]
    tag_growth[n] = dict(launch=L, apex=L + 16, method='kit/sparse_keys.grow_keys(L, 16, dot=0.03) on the scale '
                         'multiplier; flight kit/motion ballistic arc 16 f from the arrow tip (sensible origin: '
                         'in place at the tip)', exit='shrink (Units 3-4 labels, F13)')

# ---------------------------------------------------------------- arrows (kit-built, F2 F3 F4 F6 F9 F10)
BOATS = sorted({n.split(' | ')[1] for n in objs if n.startswith('Head | ') and ' • ' not in n})
O_gen = O.copy()
D4 = np.array([-1.0, -1.0, 1.0]) / math.sqrt(3.0)
FAR_gen = O_gen - 1.023 * D4
tips = {}
for b in BOATS:
    n = 'Head | %s' % b
    Rw, t = gen_world(n); vis = gen_vis(n)
    tr = {}
    for idx in range(3):
        keys, val, err = refit(GF, hold_hidden(t[:, idx], vis), TOL['location'])
        tr[('x', 'y', 'z')[idx]] = keys if keys is not None else round(val, 9)
    sh_n = 'Shaft | %s' % b
    # shaft diameter from the v7 shaft's own recorded world radius (custom prop arrow_world 'Rs ...',
    # kit/arrows upgrade record); head is rebuilt from the kit standard off this diameter (F9)
    rs = float(re.search(r'Rs ([0-9.eE+-]+)', objs[sh_n]['custom_props']['arrow_world']).group(1))
    tips[b] = dict(head_object_v7=n, drawn_runs=runs_of(gen_vis(sh_n)), tip_keys=tr, shaft_d=round(2 * rs, 9),
                   material=dict(shaft='Glass \u2022 object emission', head='Glass \u2022 object emission'),
                   v7_shaft_world_scale_max=round(float(wsc[:, kidx[sh_n]].max()), 9))
    # Object.color identity/fade for the built shaft/head meshes (one shared material; colour is per
    # object in v7 and in GEN -- anim_problems allows only these channels on a tip rig)
    for on in (() if ONLY_ARROWS else (sh_n, n)):   # colour rows feed anim.json only (not written in --only-arrows)
        vis_o = gen_vis(on); c_o = col[GV, kidx[on]]
        for idx in range(4):
            ys = hold_hidden(c_o[:, idx], vis_o)
            keys, val, err = refit(GF, ys, TOL['color'])
            worst['color'] = max(worst['color'], err)
            row = dict(action=on + ' | GEN', owner_kind='OBJECT', owner=on, data=None, path='color',
                       index=idx, extend='CONSTANT', source='v7 eval (refit)', fix='F9 tip arrow colour')
            if keys is None:
                row.update(keys=None, value=round(val, 9)); static.append(row); fit_report['static'] += 1
            else:
                row['keys'] = keys; channels.append(row); fit_report['keys'] += len(keys)
                fit_report['animated'] += 1

# ---------------------------------------------------------------- arrow tails (U5-ARROW-3D-2, REV-U5-ARROW-3D MF1/MF2)
# The tail follows the measured v7 tail (Shaft origin, F1 rotation): on O, one slide O -> FAR, on FAR to the
# end -- never the grid windows (the local view's meaning is carried by the arcs, U5-ARCS-DASHES). The slide
# keeps v7's own motion (same frames, same per-frame path shape) and lands exactly on the F3 FAR: the
# v7 path is shifted to start on O and its end error vs F3 FAR is distributed by arc-length fraction.
TAIL_NOISE = 6e-3   # v7 rest motion before the slide: a 5 mm tail bob during the arrows' fade-up (GEN ~302-895,
                    # max 4.96 mm, 12 boats; returns to O). Not reproduced: the tail stays on Hub | local (named
                    # limit, U5-ARROW-3D-2 README); the slide itself is 1.023 u.
def tail_track(b):
    _Rw, t = gen_world('Shaft | %s' % b)
    st = np.r_[0.0, np.linalg.norm(np.diff(t, axis=0), axis=1)]      # st[g-1] = step into GEN frame g
    # The slide is the one continuous motion run that carries the tail off O (v7 GEN 896-1042, one-frame
    # pause at 992): it starts the frame after the tail was last back on its start rest (<= 0.1 mm) before
    # first going 1 cm off it. Before it only the fade-up bob (<= TAIL_NOISE, returns to O); after it, none.
    d0 = np.linalg.norm(t - t[0], axis=1); dE = np.linalg.norm(t - t[-1], axis=1)
    g1 = int(np.flatnonzero(d0 > 0.01).min())                          # 0-based
    first = int(np.flatnonzero(d0[:g1] <= 1e-4).max()) + 2             # GEN frame after the last rest frame
    last = int(np.flatnonzero(dE > 1e-4).max()) + 1
    assert d0[:first - 1].max() <= TAIL_NOISE and dE[last:].max() <= 1e-4, \
        '%s: v7 tail moves outside its one slide [%d, %d]' % (b, first, last)
    # F3 moved FAR (equal-angle d4), so v7's slide ends elsewhere; GEN keeps v7's TIMING exactly (fraction
    # of its path travelled on every frame) along the straight O -> F3 FAR line (v7's path is a near-straight
    # line O -> its FAR: chord 1.023 of 1.044 path), so no frame steps further than v7's did.
    P = t[first - 2:last + 1]                                          # GEN first-1 .. last+1
    arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s_ = arc / arc[-1]
    corr = (FAR_gen - O_gen) - (P[-1] - P[0])                          # reported: how far F3 moved the end
    Tr = O_gen[None, :] + s_[:, None] * (FAR_gen - O_gen)[None, :]
    v7_straightness = float(np.linalg.norm(P[-1] - P[0]) / arc[-1])
    pre_noise = float(d0[:first - 1].max())
    xs = np.arange(first - 1, last + 2)
    keys = {}
    for i, c in enumerate('xyz'):
        k, val, err = refit(xs, Tr[:, i], TOL['location'])
        assert k is not None, '%s tail %s flat across the slide' % (b, c)
        end = {first - 1: (O_gen[i]), last + 1: (FAR_gen[i])}
        for kk in (k[0], k[-1]):                    # exact hub values at the slide ends (refit ends are exact
            f0 = kk['co'][0]; want = round(float(end[int(round(f0))]), 9)   # to float noise; pin to the 9-dp hub)
            assert abs(kk['co'][1] - want) <= 1e-6, (b, c, kk['co'], want)
            d = want - kk['co'][1]
            kk['co'] = [kk['co'][0], want]
            for h in ('hl', 'hr'):
                if h in kk: kk[h] = [kk[h][0], kk[h][1] + d]
        keys[c] = k
    return dict(first=first, last=last, keys=keys,
                v7_max_step=round(float(st[first - 1:last + 1].max()), 6), v7_rest_noise=round(pre_noise, 6),
                v7_chord_over_path=round(v7_straightness, 6),
                built_max_step=round(float(np.linalg.norm(np.diff(Tr, axis=0), axis=1).max()), 6),
                end_correction=round(float(np.linalg.norm(corr)), 6))
TAILS = {b: tail_track(b) for b in BOATS}
TAIL_PROOF = {b: {k: v for k, v in TAILS[b].items() if k != 'keys'} for b in BOATS}
def arrows_doc():
    return dict(layer='arrows', kit='kit/arrow_layer.py tip_arrows (U5-ARROW-3D, tails U5-ARROW-3D-2)',
      rules=dict(head='kit standard head off shaft_d, capped at 35% of the shortest drawn length (F9)',
                 sizing='world only',
                 tail='the measured v7 tail: on Hub | local, one tail_slides slide to Hub | distant (v7 motion, '
                      'landing on the F3 FAR), on Hub | distant to the end; never the grid windows (REV-U5-ARROW-3D)'),
      tip_arrows=dict(items=[dict(id=b, shaft_d=tips[b]['shaft_d'], material=tips[b]['material'],
                                  hub_spans=[[1, TAILS[b]['first'] - 1, 'Hub | local'],
                                             [TAILS[b]['last'] + 1, G1, 'Hub | distant']],
                                  tail_slides=[dict(first=TAILS[b]['first'], last=TAILS[b]['last'],
                                                    keys=TAILS[b]['keys'])],
                                  drawn_runs=tips[b]['drawn_runs'],
                                  tip_keys=tips[b]['tip_keys']) for b in BOATS]))
if ONLY_ARROWS:
    # arrows.json only: every other spec file, camera.json included, is left untouched. The recomputed tip
    # tracks/runs/shaft_d/material must equal the live file's (same dump, same code) or the run refuses.
    _ap = os.path.join(SPEC, 'arrows.json'); _old = json.load(open(_ap))
    _new = json.loads(json.dumps(arrows_doc()))
    for _o, _n in zip(_old['tip_arrows']['items'], _new['tip_arrows']['items']):
        for _k in ('id', 'shaft_d', 'material', 'drawn_runs', 'tip_keys'):
            assert _o[_k] == _n[_k], 'ONLY_ARROWS: %s %s differs from the live arrows.json' % (_o['id'], _k)
    assert len(_old['tip_arrows']['items']) == len(_new['tip_arrows']['items'])
    # U5-ARCS-DASHES sections are owned by extract_arcs_u5.py: carry them (and the layer/rules
    # lines naming them) over untouched, never silently drop a built bend passage.
    for _k in ('arcs', 'dashes', 'glow_runs', 'mean_arrow', 'axis_dashes'):
        if _k in _old: _new[_k] = _old[_k]
    if 'arcs' in _old:
        _new['layer'] = _old['layer']
        for _k in ('arc', 'dash', 'glow_mean'):
            if _k in _old.get('rules', {}): _new['rules'][_k] = _old['rules'][_k]
    with open(_ap, 'w') as f: json.dump(dict(_status=_old['_status'], **_new), f, indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, 'spec-pending', 'u5-tail-slides-proof.json'), 'w') as f:
        json.dump(dict(_status='NOT LOADED by build_unit: U5-ARROW-3D-2 tail slide measurements', **TAIL_PROOF), f, indent=1)
    print('ONLY_ARROWS wrote spec/arrows.json', json.dumps(TAIL_PROOF)); sys.exit(0)

# ---------------------------------------------------------------- camera (rotated path; rig owned by U5-CAM-RIG)
cam = [o for o in inv['objects'] if o['type'] == 'CAMERA'][0]
Rc, tc = gen_world(cam['name'])
cam_path = {}
for idx in range(3):
    keys, val, err = refit(GF, tc[:, idx], TOL['location'])
    cam_path['location_%d' % idx] = keys if keys is not None else round(val, 9)
fwd = -Rc[:, :, 2] / np.linalg.norm(Rc[:, :, 2], axis=1)[:, None]
up = Rc[:, :, 1] / np.linalg.norm(Rc[:, :, 1], axis=1)[:, None]
roll_deg = np.degrees(np.arccos(np.clip(up[:, 2], -1, 1)))
static_runs = []
dpos = np.r_[1.0, np.abs(np.diff(tc, axis=0)).max(axis=1) + np.abs(np.diff(fwd, axis=0)).max(axis=1)]
s0 = None
for g in range(G1):
    still = dpos[g] < 1e-7
    if still and s0 is None: s0 = g
    if (not still or g == G1 - 1) and s0 is not None:
        e = g if still else g - 1
        if e - s0 + 1 >= 60: static_runs.append([s0 + 1, e + 1])
        s0 = None

# ---------------------------------------------------------------- hubs + grids (F2 F3 F4 F5; kit multi-hub schema)
import grid_asset  # noqa: E402  (DEFAULT_EXIT: the kit grid's exit dissolve length)
HUBS = {'Hub | local': O_gen, 'Hub | distant': FAR_gen}
HUB_WHY = {'Hub | local': 'O = least-squares meeting point of the three v7 axis rod lines (line error %.2e), fixed by the F1 rotation about O' % line_err,
           'Hub | distant': 'F3 equal-angle: FAR = O - 1.023 * d4, d4 = (-1,-1,1)/sqrt3 in the film frame (FINDINGS F3)'}
F4_WIN = {'Hub | local': [[217, 929], [1815, 2295], [3116, 3380]], 'Hub | distant': [[930, 1814], [2296, 3115]]}
EXIT = grid_asset.DEFAULT_EXIT
def tip_at(b, g):
    i = kidx['Head | %s' % b]; return O + RV @ (mw[GEN2V7[g] - 1, i, :, 3] - O)
def grid_size(hub, a, z):
    mid = (a + z) // 2
    drawn_b = [b for b in BOATS if VIS[GEN2V7[mid] - 1, kidx['Head | %s' % b]]] or BOATS   # tips exist even when undrawn
    L = [np.linalg.norm(tip_at(b, mid) - HUBS[hub]) for b in drawn_b]
    GRID_SIZE_FROM[(hub, a)] = '%d drawn heads' % len(drawn_b) if len(drawn_b) < len(BOATS) or VIS[GEN2V7[mid] - 1, kidx['Head | %s' % BOATS[0]]] else 'all 13 tips (no head drawn at GEN %d)' % mid
    return round(float(np.median(L)), 6)
GRIDS = []; GRID_SIZE_FROM = {}
for hub, wins in F4_WIN.items():
    for k, (a, z) in enumerate(wins):
        leave = min(G1, z + EXIT) if z < G1 else G1      # leaving grid dissolves over the arriving one (slide overlap)
        size = grid_size(hub, a, z)
        assert size, ('no drawn arrow to size the grid', hub, a, z)
        za = a >= SPEED_WORD_GEN
        GRIDS.append(dict(name='Grid • %s %d' % (hub.split(' | ')[1], k + 1), hub=hub, env='computer', size=size,
                          appear=a, leave=leave, pulses=[], level=1.0, z_axis=za,
                          z_axis_reason=('Z axis re-given on "speed" GEN %d (F5) before this window opens' % SPEED_WORD_GEN) if za else
                          ('window opens GEN %d before "speed" GEN %d: the speed axis asset grows Z on its word (F5), the grid draws no Z' % (a, SPEED_WORD_GEN)),
                          reason='F4 window [%d-%d] on %s; leave +%d f = kit exit dissolve overlapping the arriving grid at the slide (grid grammar); size from %s' % (a, z, hub, EXIT, GRID_SIZE_FROM[(hub, a)])))
GRID_NOTE = ('size = median |tip - hub| of the drawn arrows at the window middle (kit grid: unit grid x size = L); pulses none '
             '(v7 drew no grid, so no pulse words exist in the reference; per-grid pulses stay a build choice for review)')
with open(os.path.join(HERE, 'spec-hub-fill.json'), 'w') as f:
    json.dump(dict(job='U5-SPEC-EXTRACT', hubs={h: R9(v) for h, v in HUBS.items()}, why=HUB_WHY), f, indent=1, ensure_ascii=False)

# ---------------------------------------------------------------- write
os.makedirs(SPEC, exist_ok=True)
STATUS = 'filled U5-SPEC-EXTRACT Dec 26 2026 from accepted v7 dump (CHECK_DUMP v7 PASS, 3236 f -> GEN 3380 f); owned TODO rows name their job'
TODO = 'TODO_DUMP:'
todo_rows = []
def todo(path, note, owner):
    todo_rows.append((path, note, owner)); return TODO + note + ' owner ' + owner

def write_pending(name, obj):
    os.makedirs(os.path.join(HERE, 'spec-pending'), exist_ok=True)
    with open(os.path.join(HERE, 'spec-pending', name), 'w') as f: json.dump(dict(_status='NOT LOADED by build_unit: ' + STATUS, **obj), f, indent=1, ensure_ascii=False)
for stale in ('leaders.json', 'boats_map.json', 'fades.json'):
    if os.path.exists(os.path.join(SPEC, stale)): os.remove(os.path.join(SPEC, stale))
def write(name, obj):
    obj = dict(_status=STATUS, **obj) if isinstance(obj, dict) and '_status' not in obj else obj
    with open(os.path.join(SPEC, name), 'w') as f: json.dump(obj, f, indent=1, ensure_ascii=False)

chunk_markers = [[c['chunk'].split('-')[1] + ' ' + '+'.join(c['beats']), c['gen_start']] for c in chunks]
write('render.json', dict(layer=0, preset='kit/render_preset.PRESET (Cycles, 3 samples, filter 1.5 Blackman-Harris)',
      name='05 • Two origins', frame_start=1, frame_end=G1, fps=30, resolution=[1280, 720], percent=100,
      view_transform='Standard', look='None', exposure=0.0, gamma=1.0, film_transparent=False, motion_blur=False,
      compositor=False, view_layers=['ViewLayer'], v7_engine=inv['scene']['engine'], v7_view_transform=inv['scene']['view_transform'],
      camera=cam['name'], world=dict(name=inv['world']['name'], color=R9(inv['world']['color']), use_nodes=False),
      markers=chunk_markers, scene_props={'unit': 5, 'retime': 'work/u5-gen-inputs/retime.json'},
      intended='v7 EEVEE Next + AgX -> kit Cycles preset + Standard (one production method film-wide)'))
write('sets.json', dict(job='U5-SPEC-EXTRACT', library=None,
      library_reason='Unit 5 is inside the computer (Interior • midnight world, no workshop object in the 754-object census); '
                     'the LANGUAGE MODELS sign appears only inside photo 02 (F12)',
      groups=dict(rigged_assets={}, rigid_movers={}),
      hubs={h: R9(v) for h, v in HUBS.items()}, hub_why=HUB_WHY, z_story_frame=int(SPEED_WORD_GEN), grids=GRIDS,
      grid_note=GRID_NOTE))
groups = collections.defaultdict(list)
for n in layout: groups[layout[n]['group']].append(n)
write('assets.json', dict(layer=2, library='unit5-build/assets/u5_props.blend',
      library_job='U5-PROPS-LIB: extract once from unit5-build/ref/u5-v7-build-ref.blend (geometry, materials, rest transforms, no actions), only the %d layout objects; F7 hearth world size + card facing constraint' % len(layout),
      how='linked, never appended; GEN frame rest transforms from layout.json',
      groups={g: dict(collection='U5 | ' + g.split(':', 1)[1], members=sorted(m), animated=True) for g, m in sorted(groups.items())},
      animated_root=dict(collection='U5 | props', groups=sorted(groups)), procedural=[], label_rescale=None,
      desk_words=dict(job='U5-SPEC-EXTRACT', decision='omit', library='kit/assets/desk_words.blend', how='no workshop desk in Unit 5', words={})))
write('layout.json', dict(layer=3, precision='rest = first drawn GEN frame of the evaluated v7 world matrix, rotated about O into the film frame (F1)',
      delta_objects=[], objects=layout, excluded=dict(
          kit_arrow=sorted(n for n, c in cls.items() if c == 'kit_arrow'),
          not_drawn=sorted(n for n, c in cls.items() if c == 'not_drawn'),
          tag_leaders_dropped=TAG_DROPPED,
          reasons={'kit_arrow': 'F9/F2/F3/F6/F10: built by the arrow layer from arrows.json (tails on their hub by construction)',
                   'not_drawn': 'evaluated drawn on 0 of 3236 v7 frames (present x world scale > 1e-3 x object alpha > 0.01): building them adds picture v7 never had',
                   'tag_leaders_dropped': 'F8 story-order leader rule: two tags on screen with their arrows need no leader lines'})))
write('anim.json', dict(layer=4, channels=channels, static=static, rigs=[], pending=[], refused=[
      'per-frame baked keys (v7 bake refit to exact piecewise polynomials, tolerances %s)' % TOL,
      'scale-to-zero absence (hide_render runs in u5-hide-render.json)'], tag_growth=tag_growth))
write('u5-hide-render.json', dict(job='U5-SPEC-EXTRACT', method='Absent = keyed Constant hide_render (asset_place.add_presence), never scale ~0',
      builder_call='kit.asset_place.add_presence(obj, runs)  # CONSTANT hide_render keys', objects=hide,
      always_visible=sorted(n for n, h in hide.items() if h['runs'] == [[1, G1]]), always_hidden=[], intended_diff_frames=[]))
write('look.json', dict(layer=5, attr_contract="Attribute node VIEW_LAYER reads property 'prop' (Unit 2 contract)", params=[],
      note='v7 colour lives on Object.color (Object Info in all 3 materials); keyed as OBJECT color channels in anim.json'))
write_pending('u5-fades-note.json', dict(no_gen_fade=[dict(what='photo / overlay fades (F13)', objects=[], reason='carried by object-colour alpha keys in anim.json (Object Info alpha -> transparency mix), the v7 method, one material route')]))
write('camera.json', dict(layer=6, job='U5-CAM-RIG', object=cam['name'],
      data=dict(name=cam['data']['name'], lens=cam['data']['lens'], sensor=cam['data']['sensor'], type=cam['data']['type'],
                clip=R9(cam['data']['clip']), shift=R9(cam['data']['shift']), dof=False),
      rig=todo('camera.json.rig', 'Unit 2 dolly rig fitted to reference_path; Track To Hub | local, world-Z up; slow drift on the long holds; O steady on the look-back landing (F11)', 'U5-CAM-RIG'),
      reference_path=dict(what='v7 camera location rotated about O into the film frame, refit sparse (GEN frames)', keys=cam_path,
                          holds_gen=static_runs, roll_deg_from_world_up=dict(min=round(float(roll_deg.min()), 2), max=round(float(roll_deg.max()), 2))),
      proof=dict(tol_px=0.05, worst_px=todo('camera.json.proof.worst_px', 'rig projected error vs reference_path', 'U5-CAM-RIG'), by='U5-CAM-RIG')))
snd = load('unit5-build/audio/sound.json')
write('sound.json', snd)
write('arrows.json', arrows_doc())
write_pending('u5-tail-slides-proof.json', TAIL_PROOF)
write_pending('u5-arrows-pending.json', dict(layer='arrows', kit='kit/arrow_layer.py (arcs/dashes: U5-ARCS-DASHES)',
      arcs=todo('spec-pending/u5-arrows-pending.json.arcs', '13 curved lines from FAR that read straight locally (429 v7 rods -> one kit curve per boat), recomputed for the F3 FAR', 'U5-ARCS-DASHES'),
      dashes=dict(straight=dict(frames=[1715, 1942], sets=['FAR -> tip | %s' % b for b in BOATS], method='FA-J32 GN screen-constant dashes'),
                  landed_axes=dict(frames=[3219, 3380], half_axes=6, length='1.5 x L', px=[20, 16]),
                  glow_runs=dict(objects=['Glow run | %s' % b for b in BOATS], how='kept, re-keyed onto FAR -> tip (not dashes)'),
                  owner=todo('spec-pending/u5-arrows-pending.json.dashes.owner', 'GN dash objects per F6', 'U5-ARCS-DASHES')),
      known_bad=['a tail off its hub by more than 1e-4 u', 'a Z spindle drawn before GEN 393', 'a dash set with screen dash length varying']))
write('photo.json', dict(prints=[dict(name='Memory 01 (B033 print)', reexpose_from=todo('photo.json.prints[0].reexpose_from', 'Unit 3 GEN capture frame', 'U5-PHOTO-REEXPOSE')),
                                 dict(name='Memory 02 (B040 print)', gen_frames=[574, 756], reexpose_from=todo('photo.json.prints[1].reexpose_from',
                                      'Unit 4 GEN capture frame with the LANGUAGE MODELS sign visible (F12); C1 shows its first 3 frames 574-576', 'U5-PHOTO-REEXPOSE'))]))
MUSTFIX = {
 'F1': 'applied: frame measured from axis rods (tilt %.2f deg), every placement + camera path rotated about O' % tilt_deg,
 'F2': 'applied in spec: sets.hubs Hub | local / Hub | distant; built by KIT-MULTI-HUB',
 'F3': 'applied in spec: FAR = O - 1.023 d4; shaft tails on hub_spans (U5-ARROW-3D); arcs owned by U5-ARCS-DASHES',
 'F4': 'applied in spec: sets.grids windows + overlap_at_slides; sizes owned by KIT-MULTI-HUB',
 'F5': 'applied: speed axis family shifted %+d f to grow on "speed" GEN 393; local grid z_from 393' % SHIFT['Axis speed'],
 'F6': 'declared: spec-pending dashes (owner U5-ARCS-DASHES); 242 v7 rods not in the census (replaced)',
 'F7': 'partly: all sizes come from world geometry (no camera input anywhere in this extractor); hearth size and pill facing constraint owned by U5-PROPS-LIB',
 'F8': 'applied in spec: tag growth plan (anim.tag_growth), %d leader pieces dropped' % len(TAG_DROPPED),
 'F9': 'applied: arrows.tip_arrows built by kit/arrow_layer.py (U5-ARROW-3D); arcs/mean arrow owned by U5-ARCS-DASHES',
 'F10': 'declared: bend is arc motion (owner U5-ARCS-DASHES); tip track itself is the v7 track retimed',
 'F11': 'declared: camera.rig (owner U5-CAM-RIG); holds measured in reference_path.holds_gen',
 'F12': 'declared: photo.json (owner U5-PHOTO-REEXPOSE, depends on Unit 4 GEN capture)',
 'F13': 'applied: photos/overlays keep their alpha fades; tags exit by shrink (tag_growth.exit)',
 'F14': 'applied: GEN timeline from kit/timing.remap_fn(retime.edits), inserts hold; sound.json from U5-AUDIO',
 'F15': 'owned: word re-alignment on take A by U5-AUDIO (sound.json line_take A)'}
write('intended-differences.json', dict(must_fix=MUSTFIX))
order = ['render', 'sets', 'assets', 'arrows', 'layout', 'anim', 'look', 'camera', 'sound', 'u5-hide-render', 'photo', 'intended-differences']
write('INDEX.json', dict(order=order, reference=dict(blend='unit5-build/ref/u5-v7-build-ref.blend', sha256=ev['sha256_before'],
      watched='unit5-ravi-v2/project/Direction-05-Ravi-v7-land.blend'), inputs={p: sha256(p) for p in INPUTS},
      gen_frames=G1, chunks=[dict(chunk=c['chunk'], frames=[c['gen_start'], c['gen_end']]) for c in chunks]))
with open(os.path.join(SPEC, 'TODO-FILL.tsv'), 'w') as f:
    for p, note, owner in todo_rows: f.write('%s\t%s\t%s\n' % (p, note.replace('\t', ' '), owner))
report = dict(frame=dict(O=R9(O), X=R9(dX), Y=R9(dY), Z=R9(dZ), tilt_deg=round(tilt_deg, 3), line_err=line_err, ortho=ortho,
                         rods=[nX, nY, nZ]),
              census=dict(census), kept=len(layout), tags=kept_tags, tag_leaders_dropped=TAG_DROPPED,
              fit=dict(fit_report), worst_err={k: float(v) for k, v in worst.items()}, shift=SHIFT, boats=BOATS,
              far=R9(FAR_gen), cam_holds=static_runs, cam_roll=[float(roll_deg.min()), float(roll_deg.max())],
              todo=[r[0] + ' -> ' + r[2] for r in todo_rows])
os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
json.dump(report, open(os.path.join(HERE, 'proof', 'u5-spec-extract.json'), 'w'), indent=1, ensure_ascii=False)
print('U5-SPEC-EXTRACT', json.dumps(report, ensure_ascii=False)[:3000])
