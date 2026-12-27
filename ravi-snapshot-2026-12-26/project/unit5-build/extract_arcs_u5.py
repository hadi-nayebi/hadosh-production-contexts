#!/usr/bin/env python3
"""U5-ARCS-DASHES fill: arcs + common run + straight GN dashes + landed dashed axes +
glow runs + mean arrow into spec/arrows.json, from the accepted v7 dump.

Sources (every number measured, none typed from notes):
  unit5-build/dump/{dump-v7.json,v7.json,v7.mw.f32,v7.col.f32,v7.pres.u8}
  work/u5-gen-inputs/{retime.json,moments.json}  (v7 -> GEN remap; bend word GEN 1816)
  unit5-ravi-v2/fix-v8/INSERT-LATER.md  (dash windows/radius/segment, landed 20/16 px phase 8,
                                         glow kept re-keyed onto FAR->tip)
  unit5-ravi-v2/REV5-CHECKLIST.md:110   (dashes fade in v7 1644-1701, out 1820-1871)
  work/u5-gen-inputs/FINDINGS.md F3/F6/F9/F10

Design (declared here, judged at review):
  arc = one quadratic-Bezier GN curve per boat, FAR -> control -> tip. Control starts at the
  FAR-tip midpoint (the curve IS the straight shaft, invisible hand-off when the shaft hides)
  and morphs to Hub|local over the bend, so the curve leaves FAR along the common direction
  and arrives at the tip along the local arrow direction (reads straight locally). Bend
  timing F10: starts on "bend" GEN 1816, lands GEN 1840; the morph profile is v7's own
  bend-front fraction (arc segment cluster FAR->O, v7 1743-1785) resampled onto 1816-1840.
  Arc drawn GEN 1814-2155 = v7 arc window 1743-2084 remapped = exactly the tip-shaft gap.
  common run = orange FAR->O tube growing with the same profile (v7 Common run).
  straight dashes overlay the shaft/arc as in v7 (fade in/out above), GN screen-constant
  20/16 px phase 8 (the FA-J32 dash vocabulary the landed axes declare; v7 segment length
  0.0393 u at radius 0.0006, INSERT-LATER), width 2.0 px (above the 1.5 px floor).
  landed axes = axis_dashes items O +/- 1.5L on the film axes (world X/Y/Z after F1),
  L = Grid local 3 size from sets.json, axis colours measured off the v7 axis rods,
  alpha in over GEN 3219-3280 (brief window start -> measured colour>0 start, remapped).
  glow = v7 Glow run segment re-keyed onto the F3 FAR->tip line by measured fraction.
  mean = tip-rig arrow FAR -> v7 Mean head tip; declared head dims measured; its v7 exit
  thinning (radius -> 0 over the look-back) is carried as alpha x radius-ratio in color_keys.

Writes ONLY spec/arrows.json (new keys + _status/layer/rules lines); tip_arrows preserved
byte-for-byte as parsed JSON (asserted). Run: nice -n 15 python3 unit5-build/extract_arcs_u5.py
"""
import hashlib, json, math, os, sys
import numpy as np
sys.path.insert(0, 'kit')
import timing, sparse_keys as S

def load(p): return json.load(open(p))
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def R9(v): return [round(float(x), 9) for x in v]

DD = 'unit5-build/dump/'
inv = load(DD + 'dump-v7.json'); ev = load(DD + 'v7.json')
for fn, want in ev['files_sha256'].items():
    assert sha(DD + fn) == want, ('dump array differs from its accepted hash', fn)
K = ev['keys']; kidx = {n: i for i, n in enumerate(K)}; NK = len(K); F1 = 3236
mw = np.fromfile(DD + 'v7.mw.f32', np.float32).reshape(F1, NK, 3, 4).astype(np.float64)
col = np.fromfile(DD + 'v7.col.f32', np.float32).reshape(F1, NK, 4).astype(np.float64)
pres = np.fromfile(DD + 'v7.pres.u8', np.uint8).reshape(F1, NK)
wsc = np.linalg.norm(mw[:, :, :, :3], axis=2).max(axis=2)
VIS = (pres > 0) & (wsc > 1e-3) & (col[:, :, 3] > 0.01)
retime = load('work/u5-gen-inputs/retime.json')
W = timing.remap_fn([tuple(e) for e in retime['edits']])
G1 = W(F1); assert G1 == 3380
GEN2V7 = np.zeros(G1 + 1, dtype=int)
for f in range(1, F1 + 1): GEN2V7[W(f)] = f
for g in range(1, G1 + 1):
    if GEN2V7[g] == 0: GEN2V7[g] = GEN2V7[g - 1]
GV = GEN2V7[1:] - 1
GF = np.arange(1, G1 + 1)

# F1 film frame (same measurement as extract_spec_u5.py)
def axis_dir(prefix, f=900):
    ix = [kidx[n] for n in K if n.startswith(prefix + ' ') and '#' not in n and VIS[f - 1, kidx[n]]]
    Pt = mw[f - 1, ix, :, 3]; c = Pt.mean(0); u, s, vt = np.linalg.svd(Pt - c)
    return c, vt[0]
cX, dX = axis_dir('Axis size'); cY, dY = axis_dir('Axis history'); cZ, dZ = axis_dir('Axis speed')
A = np.zeros((3, 3)); b = np.zeros(3)
for c, d in ((cX, dX), (cY, dY), (cZ, dZ)):
    Mp = np.eye(3) - np.outer(d, d); A += Mp; b += Mp @ c
O = np.linalg.solve(A, b)
def plus_sign(prefix, d, f=900):
    ix = [kidx[n] for n in K if n.startswith(prefix + ' + ') and '#' not in n]
    return d if np.dot(mw[f - 1, ix, :, 3].mean(0) - O, d) > 0 else -d
dX, dY, dZ = plus_sign('Axis size', dX), plus_sign('Axis history', dY), plus_sign('Axis speed', dZ)
RV = np.array([dX, dY, dZ]); U, _, Vt = np.linalg.svd(RV); RV = U @ Vt
def to_gen(p): return O + RV @ (np.asarray(p, float) - O)
sets = load('unit5-build/spec/sets.json')
assert np.linalg.norm(np.array(sets['hubs']['Hub | local']) - O) < 1e-6, 'sets Hub|local != measured O'
FAR = np.array(sets['hubs']['Hub | distant']); O = np.array(sets['hubs']['Hub | local'])
FARv = mw[1699, kidx['Shaft | canoe'], :3, 3]          # v7 shaft tail (old FAR), measured
BOATS = 'canoe carrack coracle cutter galleon houseboat hovercraft kayak longship runabout speedboat trireme yacht'.split()
MAT = 'Glass • object emission'

def gen_pos(n): return O + (mw[GV, kidx[n], :3, 3] - O) @ RV.T
def gen_col(n): return col[GV, kidx[n]]
def gen_scl(n): return np.linalg.norm(mw[GV, kidx[n], :3, :3], axis=1)
def runs_of(v):
    out, s0 = [], None
    for g, x in enumerate(v, 1):
        if x and s0 is None: s0 = g
        if not x and s0 is not None: out.append([s0, g - 1]); s0 = None
    if s0 is not None: out.append([s0, len(v)])
    return out

def color_keys(arr, lo, hi, tol=2e-4):
    """Sparse [[frame, [r,g,b,a]]] over [lo,hi], LINEAR between; max error asserted <= 4*tol."""
    keep = [lo, hi]
    def subdivide(a, b):
        if b - a < 2: return
        gs = np.arange(a, b + 1)
        t = (gs - a) / (b - a)
        lin = arr[a - 1] * (1 - t[:, None]) + arr[b - 1] * t[:, None]
        dev = np.abs(arr[gs - 1] - lin).max(axis=1)
        k = int(np.argmax(dev))
        if dev[k] > tol:
            keep.append(int(gs[k])); subdivide(a, int(gs[k])); subdivide(int(gs[k]), b)
    subdivide(lo, hi); keep = sorted(set(keep))
    err = 0.0
    for a, b in zip(keep, keep[1:]):
        for g in range(a, b + 1):
            t = 0 if b == a else (g - a) / (b - a)
            err = max(err, float(np.abs(arr[g - 1] - (arr[a - 1] * (1 - t) + arr[b - 1] * t)).max()))
    assert err <= 4 * tol, ('color_keys error', err)
    return [[int(g), R9(arr[g - 1])] for g in keep], err

def _fits(xs, ys, tol, max_deg=2):
    for deg in range(0, max_deg + 1):
        if len(xs) <= deg: return True
        p = np.polyfit(xs - xs[0], ys, deg)
        if np.abs(np.polyval(p, xs - xs[0]) - ys).max() <= tol: return True
    return False
def greedy_breaks(xs, ys, tol):
    n = len(xs); br = [0]; i = 0
    while i < n - 1:
        step = 1; j = i + 1
        while j < n - 1 and _fits(xs[i:min(n, i + 2 * step) + 1], ys[i:min(n, i + 2 * step) + 1], tol):
            j = min(n - 1, i + 2 * step); step *= 2
        lo, hi = j, min(n - 1, i + 2 * step)
        while lo < hi:
            m = (lo + hi + 1) // 2
            if _fits(xs[i:m + 1], ys[i:m + 1], tol): lo = m
            else: hi = m - 1
        i = max(lo, i + 1); br.append(i)
    return [float(xs[k]) for k in br]
def refit_xyz(frames, pts, tol=2e-5):
    out, worst = {}, 0.0
    for c, ax in enumerate('xyz'):
        ys = pts[:, c]
        if np.abs(ys - ys[0]).max() <= tol:
            out[ax] = [dict(co=[float(frames[0]), round(float(ys[0]), 9)], ipo='CONSTANT')]
            continue
        br = greedy_breaks(np.asarray(frames, float), ys, tol)
        keys, rep = S.fit_keys([float(f) for f in frames], [float(y) for y in ys], breaks=br, tol=tol * 1.0001)
        err, wf = S.max_error(keys, [float(f) for f in frames], [float(y) for y in ys])
        assert err <= tol * 2.5, ('refit error', ax, err, wf)
        out[ax] = keys; worst = max(worst, err)
    return out, worst

# ---- bend profile: v7 front fraction resampled onto GEN 1816-1840 (F10)
front = []
for f in range(1743, 1786):
    c = np.mean([mw[f - 1, kidx['Arc | canoe %d' % i], :3, 3] for i in range(32)], axis=0)
    front.append(float(np.dot(c - FARv, O - FARv) / np.dot(O - FARv, O - FARv)))
front = np.maximum.accumulate(np.clip(front, 0, 1))
bend_keys = []
for g in range(1816, 1841, 4):
    s = float(np.interp(1743 + (g - 1816) * 42 / 24, range(1743, 1786), front))
    bend_keys.append([g, round(min(s, 1.0), 6)])
bend_keys[0][1] = 0.0; bend_keys[-1] = [1840, 1.0]
print('bend_keys', bend_keys)
print('arc window GEN', W(1743), W(2084), 'dash GEN', W(1644), W(1871), 'fade', W(1701), W(1820),
      'glow GEN', W(1542), W(1583), 'mean GEN', W(2375), 'landed GEN', W(3075), W(3136))

arrows = load('unit5-build/spec/arrows.json')
tip_before = json.dumps(arrows['tip_arrows'], sort_keys=True)
tip_ids = [it['id'] for it in arrows['tip_arrows']['items']]
assert tip_ids == BOATS, tip_ids

arc_items, dash_items, glow_items = [], [], []
for boat in BOATS:
    ck, err = color_keys(gen_col('Arc | %s 32' % boat), 1814, 2155)
    arc_items.append(dict(id=boat, from_hub='Hub | distant', control_hub='Hub | local',
                          bend_keys=bend_keys, drawn_runs=[[1814, 2155]], material=MAT, color_keys=ck))
    ck, _ = color_keys(gen_col('Head | %s' % boat), 1715, 1942)
    dash_items.append(dict(id=boat, from_hub='Hub | distant', dash_px=20.0, gap_px=16.0, phase_px=8.0,
                           width_px=2.0, material=MAT, color_keys=ck,
                           alpha_keys=[[1715, 0.0015], [1772, 1.0], [1891, 1.0], [1942, 0.0015]],  # endpoints >0: gen_only alpha rule (U5-ARCS-DASHES-2)
                           drawn_runs=[[1715, 1942]]))
    # glow: measured fraction along v7 FAR->tip, re-keyed onto F3 FAR->tip (GEN head track)
    gpos = mw[:, kidx['Glow run | %s' % boat], :3, 3]
    hpos_v7 = mw[:, kidx['Head | %s' % boat], :3, 3]
    d = hpos_v7 - FARv
    frac = np.einsum('ij,ij->i', gpos - FARv, d) / np.einsum('ij,ij->i', d, d)
    alpha = col[GV, kidx['Glow run | %s' % boat], 3]
    runs = runs_of(alpha > 0.01)
    assert len(runs) == 1, (boat, runs)
    lo, hi = runs[0]
    tip_gen = gen_pos('Head | %s' % boat)
    centre = FAR + frac[GV][:, None] * (tip_gen - FAR)
    ck_xyz, werr = refit_xyz(list(range(lo, hi + 1)), centre[lo - 1:hi])
    ck, _ = color_keys(gen_col('Glow run | %s' % boat), lo, hi)
    glen = float(np.median(gen_scl('Glow run | %s' % boat)[lo - 1:hi, 2]))
    glow_items.append(dict(id=boat, from_hub='Hub | distant', length=round(glen, 9), material=MAT,
                           center_keys=ck_xyz, color_keys=ck, drawn_runs=[[lo, hi]]))
    print(boat, 'glow runs', runs, 'len', round(glen, 5), 'centre refit err', '%.2g' % werr)

common_col = gen_col('Common run')[1899]
# radius lifted from the v7 median (0.0003351, 0.703 px at worst in-picture depth) to
# 0.0007631 = 1.6 px at that depth, over the 1.5 px solid-line floor (U5-ARCS-DASHES-2)
common = dict(from_hub='Hub | distant', to_hub='Hub | local', radius=max(0.0007631, round(float(np.median(
    gen_scl('Common run')[1900:2100, 0])), 9)), material=MAT, grow_keys=bend_keys,
    color_keys=[[1814, R9(common_col)], [2155, R9(common_col)]], drawn_runs=[[1814, 2155]])
print('common radius', common['radius'], 'color', R9(common_col))

# landed dashed axes: O +/- 1.5L on film axes X(size)/Y(history)/Z(speed)
L = [g['size'] for g in sets['grids'] if g['name'] == 'Grid • local 3'][0]
axis_col = {}
for nm, fam in (('size', 'Axis size + 0'), ('history', 'Axis history + 0'), ('speed', 'Axis speed + 0')):
    axis_col[nm] = col[799, kidx[fam]]
landed = []
for nm, ax in (('size', 0), ('history', 1), ('speed', 2)):
    for sgn, tag in ((1, '+'), (-1, '-')):
        end = O.copy(); end[ax] += sgn * 1.5 * L
        landed.append(dict(id='landed-%s-%s' % (nm, 'plus' if sgn > 0 else 'minus'),
                           start=R9(O), end=R9(end), dash_px=20.0, gap_px=16.0, phase_px=8.0, width_px=2.0,
                           material=MAT, color=R9([axis_col[nm][0], axis_col[nm][1], axis_col[nm][2], 1.0]),
                           alpha_keys=[[3219, 0.0015], [3280, round(float(axis_col[nm][3]), 6)], [3380, round(float(axis_col[nm][3]), 6)]],
                           drawn_runs=[[3219, 3380]]))
print('landed L', L, 'half-length', 1.5 * L, 'axis colours', {k: R9(v) for k, v in axis_col.items()})

# mean arrow
mshaft_scl = gen_scl('Mean • shaft'); mhead_scl = gen_scl('Mean • head')
shaft_d = 2 * float(np.max(mshaft_scl[:, 0])); head_base_d = 2 * float(np.max(mhead_scl[:, 0]))
head_len = float(np.max(mhead_scl[:, 2]))
tip_v7 = mw[:, kidx['Mean • head'], :3, 3] + mw[:, kidx['Mean • head'], :3, 2]
tip_gen = O + (tip_v7[GV] - O) @ RV.T
# before its entrance the tip sits at FAR (alpha 0 there; the rig must not sweep in from the v7 park point)
tip_gen[:2445] = FAR
tip_keys, werr = refit_xyz(list(range(1, G1 + 1)), tip_gen)
def mean_color(name, scl):
    arr = gen_col(name).copy()
    ratio = np.clip(scl[:, 0] / np.max(scl[:, 0]), 0, 1)
    arr[:, 3] = arr[:, 3] * ratio
    arr[:2445, 3] = 0.0
    return color_keys(arr, 2446, 3380)[0]
mean = dict(id='mean', shaft_d=round(shaft_d, 9), head_len=round(head_len, 9),
            head_base_d=round(head_base_d, 9), material=dict(shaft=MAT, head=MAT),
            hub_spans=[[1, 3380, 'Hub | distant']], tip_keys=tip_keys, drawn_runs=[[2446, 3380]],
            shaft_color_keys=mean_color('Mean • shaft', mshaft_scl),
            head_color_keys=mean_color('Mean • head', mhead_scl))
print('mean shaft_d', shaft_d, 'head_len', head_len, 'head_base_d', head_base_d, 'tip refit err', '%.2g' % werr)

arrows['arcs'] = dict(items=arc_items, common=common)
arrows['dashes'] = dict(items=dash_items)
arrows['glow_runs'] = dict(items=glow_items)
arrows['mean_arrow'] = mean
arrows['axis_dashes'] = dict(items=landed)
arrows['layer'] = 'arrows kit/arrow_layer.py tip_arrows (U5-ARROW-3D, tails U5-ARROW-3D-2); arcs/dashes/glow/mean/landed axes U5-ARCS-DASHES'
arrows['rules']['arc'] = ('one quadratic-Bezier GN curve per boat FAR->control->tip; control morphs FAR-tip '
                          'midpoint -> Hub|local over bend_keys (starts on "bend" GEN 1816, lands 1840, F10; '
                          'profile = v7 bend-front fraction resampled); drawn 1814-2155, the tip-shaft gap')
arrows['rules']['dash'] = ('straight FAR->tip GN screen-constant dashes 20/16 px phase 8 width 2 px, '
                           'GEN 1715-1942, alpha in/out as v7 (F6); landed axes O +/- 1.5L GEN 3219-3380')
arrows['rules']['glow_mean'] = ('glow runs re-keyed onto FAR->tip by measured fraction; mean arrow FAR->Mean '
                                'head tip, declared head dims measured, exit thinning carried as alpha')
assert json.dumps(arrows['tip_arrows'], sort_keys=True) == tip_before, 'tip_arrows changed'
with open('unit5-build/spec/arrows.json', 'w') as f:
    json.dump(arrows, f, indent=1, ensure_ascii=False)
    f.write('\n')
print('wrote spec/arrows.json arcs', len(arc_items), 'dashes', len(dash_items), 'glow', len(glow_items),
      'landed', len(landed), 'mean 1; tip_arrows unchanged')
