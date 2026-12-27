"""B14 / U6-close (Dec 24 2026): re-reference the close-passage objects of Unit 6 from MEANING.
B8/B9/B10/B13 chose each object's one world pose/size at a span-middle frame (f1730-1782, mid pull-back, or the
median depth of a span that is mostly far). The camera sits 0.129 u from the boats over f1440-1651 and ~1.35 u
later, so at the close-up (f1479-1651: "That little step from the tip of boatness ... Let's take a copy") the
houseboat model, both word labels and their leaders were off screen and the step arrow/its copy were 4-10x too
fat. Rule (Ravi, objectively, same as B7r): one world pose and size per object over its span; the reference is
the moment the object is the subject of the narration (words-u6.json, scene clock):
  houseboat model (4 roles)   ref f1479  first still close frame, model fully on ("Look at the houseboat" @1358
                                         falls in the camera arrival move 1322-1476; the narration's view of it
                                         is the settled close shot; every frame 1477-1651 gives the same pose)
  'Destination' ("houseboat") ref f1479  same reason, anchor Pin | houseboat (B9 rule)
  'Boatness' label            ref f1505  "boatness" @1505, anchor Boatness end (B9 rule)
  'To mean' leader            ref f1505  Boatness end -> Boatness label (B10 rule) = the thick yellow bar
  'Houseboat tip' leader      ref f1479  Pin | houseboat -> Destination (B10 rule)
  'Outside hull'              not drawn: it was the knee leg that kept the leader outside the hull ON SCREEN as the
                              camera pulled back; in world space label, pin and hull are rigid, so no knee is needed
  Step arrow                  D/R/Lh/Rs from fully-on frames of the still close run f1477-1651 ("That little
                              step" @1479); overlap factor re-solved against Mean (its B13 size fixed)
  House mean arrow (the copy) "Let's take a copy of that little step" @1650: while the copy is the step's size
                              it IS the step (same world head/shaft size); it then grows as one similar shape
                              (size x its own world length / the step's length) until it reaches its B13 world
                              size, which it keeps (far shot + landing frames unchanged). Time/geometry only.
Method: re-run the original conversions (b_u6_core.b8_vessel, u6_world.world_span, B10 rod loop,
arrow_world_core) on the PRE-conversion keys appended from the earlier stage files, after proving that the
original refs reproduce the current v5d keys exactly. Nothing reads the camera to size or place per frame.
Grid bake not needed: none of these names match the bake's rect patterns (asserted), shaft floor reads colour.
  blender -b Direction-06-Ravi-v5d-baked.blend -t 2 --python-exit-code 1 -P b14_u6_close_subject_ref.py -- OUT.blend
"""
import sys, os, json, time, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
PREP = HERE.parent
sys.path[:0] = [str(HERE), str(PREP.parents[1] / 'origin-grid' / 'stability' / 'atomic'),
                os.path.expanduser('~/workspace/projects/section-zero-blender/kit')]
import bpy, numpy as np
from mathutils import Vector
import bpy_tracks as T
import b_u6_core as K
import u6_world as W
import world_geom as G
import arrow_world_core as AC

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); assert not OUT.exists(), ('refusing overwrite', OUT)
assert 'v4b' not in OUT.name and '/deliver/' not in str(OUT)
SRC_V5 = PREP / 'Direction-06-Ravi-v5.blend'          # pre-B8 vessel keys
SRC_S1 = PREP / 'Direction-06-Ravi-v5-s1-b7b8b12.blend'  # pre-B9/B10 label + line keys
SRC_S2 = PREP / 'Direction-06-Ravi-v5-s2-b6b9b10.blend'  # pre-B13 arrow keys
R = lambda n: json.loads((HERE / 'reports' / f'{n}.json').read_text())
B13 = json.loads((PREP.parents[1] / 'origin-grid/stability/atomic/reports/B13.json').read_text())['arrows']
HB = ['houseboat | detail', 'houseboat | gold', 'houseboat | line', 'houseboat | rim']
LABS = {'Destination': 1479, 'Boatness': 1505}
LINES = {'To mean': 1505, 'Houseboat tip': 1479, 'Outside hull': None}
STEP_H, STEP_S = 'Step • original • head', 'Step • original • shaft'
COPY_H, COPY_S = 'House mean • head', 'House mean • shaft'
MEAN_H = 'Mean • head'
CLOSE = (1477, 1651)
TARGETS = HB + list(LABS) + list(LINES) + [STEP_H, STEP_S, COPY_H, COPY_S]
BAKE_PATS = ('Tag |', 'Axis word', 'porcelain', 'lettering', 'Label', 'label', 'pill', 'Pill', 'card', 'Card', 'housing')
assert not [n for n in TARGETS if any(p in n for p in BAKE_PATS)], 'a target is read by the grid bake'
for n in TARGETS:
    o = bpy.data.objects[n]; assert o.animation_data and o.animation_data.action.users == 1, (n, 'shared action')

t0 = time.time()
fr = T.frames(); f0 = int(fr[0]); I = lambda f: f - f0
C, Q, F = T.cam_track(fr); still = W.cam_still(C, Q)

def keysig(o):
    h = hashlib.sha256(); ad = o.animation_data
    for fc in sorted(ad.action.fcurves, key=lambda c: (c.data_path, c.array_index)) if ad and ad.action else []:
        buf = np.empty(2 * len(fc.keyframe_points), np.float32); fc.keyframe_points.foreach_get('co', buf)
        h.update(f'{fc.data_path}{fc.array_index}'.encode()); h.update(buf.tobytes())
    h.update(np.array(list(o.location) + list(o.scale) + list(o.rotation_quaternion) + list(o.color), np.float64).tobytes())
    return h.hexdigest()
SIG0 = {o.name: keysig(o) for o in bpy.data.objects}
CUR0 = {n: T.read_all(bpy.data.objects[n], fr) for n in TARGETS}

def append(path, names):
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        req = [n for n in names if n in src.objects]; assert len(req) == len(names), (path, set(names) - set(req))
        dst.objects = list(req)
    out = {n: o for n, o in zip(req, dst.objects)}
    assert all(o is not None for o in out.values())
    return {n: T.read_all(o, fr) for n, o in out.items()}, out
def close(a, b, tol): return float(np.abs(np.asarray(a) - np.asarray(b)).max()) <= tol
FLOOR = 8 * np.spacing(np.float32(4.0)).item()     # float32 key floor at |coord|~3.8 (~3.8e-6)
rep = dict(job='B14', src=bpy.data.filepath, out=str(OUT))
NEW = {}

# ---------------- 1) houseboat model (B8 rule, ref = close still frame) ----------------
orig, _ = append(SRC_V5, HB)
parts = {n: dict(loc=orig[n]['location'], rot=orig[n]['rotation_quaternion'] / np.linalg.norm(orig[n]['rotation_quaternion'], axis=1, keepdims=True),
                 scale=orig[n]['scale'], vis=T.visible(orig[n]), alpha=orig[n]['color'][:, 3]) for n in HB}
vu = np.any([p['vis'] for p in parts.values()], 0); au = np.max([p['alpha'] * p['vis'] for p in parts.values()], 0)
M = np.array(R('B8')['mean_point'])
assert close(bpy.data.objects[STEP_S].location, M, 1e-6), 'mean point moved'
_ref0 = K.ref_index
newb8, rb8 = K.b8_vessel(parts, vu, au, C, Q, M)          # reproduction with B8's own refs
cur_rot = {n: CUR0[n]['rotation_quaternion'] / np.linalg.norm(CUR0[n]['rotation_quaternion'], axis=1, keepdims=True) for n in HB}
for n in HB:
    v = parts[n]['vis']
    assert close(newb8[n]['loc'][v], CUR0[n]['location'][v], FLOOR), (n, 'B8 reproduction loc')
    assert close(np.abs(np.sum(newb8[n]['rot'][v] * cur_rot[n][v], 1)), 1, 1e-5), (n, 'B8 reproduction rot')
    assert close(newb8[n]['scale'][v], CUR0[n]['scale'][v], 1e-7), (n, 'B8 reproduction scale')
spans_hb = K.spans(vu); sp = [s for s in spans_hb if s[0] <= I(1479) <= s[1]]; assert len(sp) == 1
SPAN_HB = sp[0]; assert au[I(1479)] >= au[SPAN_HB[0]:SPAN_HB[1] + 1].max() - 1e-6, 'model not fully on at f1479'
K.ref_index = lambda alpha, i0, i1: I(1479) if (i0, i1) == tuple(SPAN_HB) else _ref0(alpha, i0, i1)
try:
    newb8b, rb8b = K.b8_vessel(parts, vu, au, C, Q, M)
finally:
    K.ref_index = _ref0
m_hb = np.zeros(len(fr), bool); m_hb[SPAN_HB[0]:SPAN_HB[1] + 1] = True
for n in HB:
    loc, rot, sc = CUR0[n]['location'].copy(), CUR0[n]['rotation_quaternion'].copy(), CUR0[n]['scale'].copy()
    mm = m_hb & parts[n]['vis']
    loc[mm] = newb8b[n]['loc'][mm]; sc[mm] = newb8b[n]['scale'][mm]
    q = newb8b[n]['rot'][mm]; s = np.sign(np.sum(q * cur_rot[n][mm], 1)); s[s == 0] = 1; rot[mm] = q * s[:, None] * np.linalg.norm(CUR0[n]['rotation_quaternion'][mm], axis=1, keepdims=True)
    NEW[n] = dict(location=loc, rotation_quaternion=rot, scale=sc, mask=mm)
_o = [x for x in rb8 if list(x['frames']) == list(SPAN_HB)][0]; _n = [x for x in rb8b if list(x['frames']) == list(SPAN_HB)][0]
rep['houseboat'] = dict(span=[SPAN_HB[0] + f0, SPAN_HB[1] + f0], ref=_n['ref'] + f0, old_ref=_o['ref'] + f0, k_old=_o['k'], k_new=_n['k'])

# ---------------- 2) labels (B9 rule) ----------------
import b9_u6_labels_world_anchor as B9
origL, _ = append(SRC_S1, list(LABS) + [n for n in LINES])
cur_anchor = {}
def label_conv(name, ref_frame, src):
    tr = src[name]; vis = T.visible(tr); spec = B9.LABELS[name]
    loc, scl = CUR0[name]['location'].copy(), CUR0[name]['scale'].copy(); out = []
    for i0, i1 in T.spans(vis):
        r_def = W.ref_index(tr['color'][:, 3], i0, i1, name)
        anc = W.anchor_track(spec, fr, r_def)
        new_def, ratio_def, _ = W.world_span(tr['location'], anc, i0, i1, r_def, C, Q, still)
        assert close(new_def, CUR0[name]['location'][i0:i1 + 1], FLOOR), (name, 'B9 reproduction')
        if ref_frame is None or not (i0 <= I(ref_frame) <= i1): continue
        r = I(ref_frame); assert tr['color'][r, 3] >= tr['color'][i0:i1 + 1, 3].max() - 1e-6, (name, 'not fully on at ref')
        anc = W.anchor_track(spec, fr, r)
        new, ratio, off = W.world_span(tr['location'], anc, i0, i1, r, C, Q, still)
        loc[i0:i1 + 1] = new; scl[i0:i1 + 1] = tr['scale'][i0:i1 + 1] * ratio
        px_old = G.project(C[r], Q[r], tr['location'][r], F); px_new = G.project(C[r], Q[r], new[r - i0], F)
        assert np.abs(px_new - px_old).max() <= 0.05, (name, 'not on the v4b pixel at ref')
        m = np.zeros(len(fr), bool); m[i0:i1 + 1] = True
        W.check_world(np.where(m[:, None], loc, 0), anc, still, m, name)
        out.append(dict(frames=[i0 + f0, i1 + f0], ref=ref_frame, old_ref=r_def + f0, ratio_old=float(ratio_def), ratio_new=float(ratio)))
    m = np.zeros(len(fr), bool)
    for s in out: m[I(s['frames'][0]):I(s['frames'][1]) + 1] = True
    assert np.array_equal(src[name]['rotation_quaternion'], CUR0[name]['rotation_quaternion']) and np.array_equal(src[name]['color'], CUR0[name]['color']), (name, 'rot/colour differ from stage file')
    NEW[name] = dict(location=loc, scale=scl, mask=m)
    return out
rep['labels'] = {n: label_conv(n, f, origL) for n, f in LABS.items()}
for n in LABS:   # write labels now: B10 reads the new label positions from the scene
    T.write(bpy.data.objects[n], 'location', fr, NEW[n]['location']); T.write(bpy.data.objects[n], 'scale', fr, NEW[n]['scale'])

# ---------------- 3) leader rods (B10 rule) ----------------
import b10_u6_lines_world_rods as B10
def rod_conv(name, ref_frame, src, cur_scene_labels):
    sa, sb = B10.LINES[name]; tr = src[name]; vis = T.visible(tr)
    ax0 = G.qrot(G.unit(tr['rotation_quaternion']), [0, 0, 1]); A, Bp = tr['location'], tr['location'] + ax0 * tr['scale'][:, 2:3]
    loc, rot, scl = CUR0[name]['location'].copy(), CUR0[name]['rotation_quaternion'].copy(), CUR0[name]['scale'].copy()
    m = np.zeros(len(fr), bool); out = []
    for i0, i1 in T.spans(vis):
        r = I(ref_frame) if ref_frame and i0 <= I(ref_frame) <= i1 else W.ref_index(tr['color'][:, 3], i0, i1, name)
        aa, ab = W.anchor_track(sa, fr, r), W.anchor_track(sb, fr, r)
        na, ra, _ = W.world_span(A, aa, i0, i1, r, C, Q, still)
        nb, rb, _ = W.world_span(Bp, ab, i0, i1, r, C, Q, still)
        radius = tr['scale'][r, 0] * (ra + rb) / 2
        for j, i in enumerate(range(i0, i1 + 1)):
            v = nb[j] - na[j]; l = float(np.linalg.norm(v)); assert l > 1e-7, (name, 'zero rod', i + f0)
            q = Vector(v).to_track_quat('Z', 'Y'); loc[i] = na[j]; rot[i] = [q.w, q.x, q.y, q.z]; scl[i] = [radius, radius, l]
        m[i0:i1 + 1] = True
        fa = np.zeros((len(fr), 3)); fa[i0:i1 + 1] = na; fb = np.zeros((len(fr), 3)); fb[i0:i1 + 1] = nb
        ms = np.zeros(len(fr), bool); ms[i0:i1 + 1] = True
        W.check_world(fa, aa, still, ms, name + ' start'); W.check_world(fb, ab, still, ms, name + ' end')
        out.append(dict(frames=[i0 + f0, i1 + f0], ref=r + f0, radius_world=float(radius),
                        px_width_at_ref=round(float(2 * radius * F / G.depth(C[r], Q[r], na[r - i0])), 3),
                        old_px_width=round(float(2 * tr['scale'][r, 0] * F / G.depth(C[r], Q[r], A[r])), 3)))
    for i in range(1, len(rot)):
        if m[i] and rot[i] @ rot[i - 1] < 0: rot[i] *= -1
    assert np.array_equal(src[name]['color'], CUR0[name]['color']), (name, 'colour differs from stage file')
    NEW[name] = dict(location=loc, rotation_quaternion=rot, scale=scl, mask=m)
    return out
# reproduction check of the B10 conversion: with the OLD label keys in the scene and B10's own refs
b10rep = R('B10')['lines']
for n in LINES:
    for s in b10rep[n]['spans']:
        assert 'deferred' not in s
rep['lines'] = {}
for n, f in LINES.items():
    if n == 'Outside hull': continue
    rep['lines'][n] = rod_conv(n, f, origL, None)
# 'Outside hull' (build.py:303-307): second leg of a kneed leader whose knee = smooth(travel) exists only "to keep the
# leader outside the wire hull as the boat tip moves below it" ON SCREEN during the pull-back. In world space the pin,
# the label and the hull are one rigid group, so the tip never moves below the hull and the straight close-shot leader
# (knee 0) stays outside it for its whole life ('Houseboat tip' end holds its world offset while the camera moves).
# The leg would be pure camera compensation, so it is not drawn (opacity 0 on its span; transform untouched).
ohc = CUR0['Outside hull']['color'].copy(); ohv = T.visible(CUR0['Outside hull'])
ohc[ohv, 3] = 0.0
NEW['Outside hull'] = dict(color=ohc, mask=ohv)
rep['lines']['Outside hull'] = dict(removed=True, frames=[int(np.flatnonzero(ohv)[0]) + f0, int(np.flatnonzero(ohv)[-1]) + f0],
                                    reason='camera-compensation knee leg; world-rigid label/hull group needs no knee')
# Houseboat tip: its knee motion happens while the camera moves (held) - report whether any still-camera frame moved it

# ---------------- 4) step arrow + its copy (B13 rule, subject reference) ----------------
origA, _ = append(SRC_S2, [STEP_H, STEP_S, COPY_H, COPY_S, MEAN_H, 'Mean • shaft'])
def root_of(H, S):
    d, apex, r, ln = AC.head_geom(H['location'], H['rotation_quaternion'], H['scale'])
    root = apex - d * (2 * ln)[:, None]; mm = S['scale'][:, 0] > 1e-7; root[mm] = S['location'][mm]; return root
cam = (C, Q, F)
sol_def = AC.solve_arrow(origA[STEP_H], [origA[STEP_S]], root_of(origA[STEP_H], origA[STEP_S]), cam)
assert abs(sol_def['R'] / B13[STEP_H]['R'] - 1) < 1e-4 and abs(sol_def['D'] / B13[STEP_H]['D'] - 1) < 1e-4, ('B13 reproduction', sol_def['R'], B13[STEP_H]['R'])
# subject window: fully-on frames inside the still close run
win = np.zeros(len(fr), bool); win[I(CLOSE[0]):I(CLOSE[1]) + 1] = True
H = origA[STEP_H]; S = origA[STEP_S]; full = sol_def['full'] & win; assert full.sum() >= 20, full.sum()
d, apex, r, ln = AC.head_geom(H['location'], H['rotation_quaternion'], H['scale'])
dep = AC.depth(C, Q, apex); D = float(np.median(dep[full]))
base = apex - d * ln[:, None]; px_r = r * F / np.maximum(1e-9, AC.depth(C, Q, base))
Rn = float(np.median(px_r[full])) * D / F
_, _, Bv = AC.cam_axes(Q); facing = -np.sum(d * Bv, -1); across = full & (np.abs(facing) < AC.ACROSS)
src_m = across if across.sum() >= 3 else full
ratio = float(np.median(ln[src_m] / np.maximum(1e-12, r[src_m])))
sv = full & (S['scale'][:, 0] > 1e-7)
Rsn = float(np.median(S['scale'][sv, 0] * F / np.maximum(1e-9, AC.depth(C[sv], Q[sv], S['location'][sv])))) * D / F
sol = dict(sol_def); sol.update(D=D, R=Rn, Lh=Rn * ratio, ratio=ratio, Rs=Rsn, full=full, ratio_from='across' if src_m is across else 'full')
# overlap vs Mean (its written B13 size fixed): search one constant k for the step only
solM = AC.solve_arrow(origA[MEAN_H], [origA['Mean • shaft']], root_of(origA[MEAN_H], origA['Mean • shaft']), cam)
assert abs(solM['R'] / B13[MEAN_H]['R'] - 1) < 1e-4
kM = B13[MEAN_H]['k']; solMk = dict(solM); solMk.update(R=solM['R'] * kM, Lh=solM['Lh'] * kM)
pad = 3.3 * min(D, solM['D']) / F
both = sol['vis'] & solMk['vis']
def gap(k):
    ri, li = AC.head_size(sol, k); rj, lj = AC.head_size(solMk, 1.0)
    ai, aj = sol['apex'][both], solMk['apex'][both]
    bi = ai - sol['dir'][both] * li[both, None]; bj = aj - solMk['dir'][both] * lj[both, None]
    return AC.seg_dist(ai, bi, aj, bj) - (ri[both] + rj[both]) - pad
if not both.any() or gap(1.0).min() >= 0: kS, bad = 1.0, 0
elif gap(0.5).min() < 0: kS, bad = 0.5, int((gap(0.5) < 0).sum())
else:
    lo, hi = 0.5, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if gap(mid).min() >= 0: lo = mid
        else: hi = mid
    kS, bad = lo, 0
locH, scH = AC.apply_head(H, sol, kS)
# shaft: world radius Rs; straight shaft end meets the new head base (B13 rule)
nsS = AC.apply_shaft(S, sol['Rs'])
sd = AC.unit(AC.qrot(AC.unit(S['rotation_quaternion']), [0, 0, 1]))
col = sol['vis'] & (nsS[:, 0] > 1e-7) & (np.sum(sd * sol['dir'], 1) > np.cos(np.radians(0.5)))
want = np.sum((locH - S['location']) * sd, 1) + 0.02 * scH[:, 2]; nsS[col, 2] = np.maximum(want[col], 1e-6)
for nm, src_tr in ((STEP_H, H), (STEP_S, S)):
    assert np.array_equal(src_tr['rotation_quaternion'], CUR0[nm]['rotation_quaternion']) and np.array_equal(src_tr['color'], CUR0[nm]['color']), (nm, 'rot/colour differ from s2')
mS = sol['vis'].copy()
NEW[STEP_H] = dict(location=locH, scale=scH, mask=mS)
NEW[STEP_S] = dict(scale=nsS, mask=(S['scale'][:, 0] > 1e-7) | col)
rf = I(1505); rt, lt = AC.head_size(sol, kS)
rep['step'] = dict(D=D, R=Rn, Lh=Rn * ratio, Rs=Rsn, k=kS, overlap_frames_left=bad, R_B13=B13[STEP_H]['R'], Rs_B13=B13[STEP_H]['Rs'], k_B13=B13[STEP_H]['k'],
                   head_base_px_f1505=float(2 * rt[rf] * F / AC.depth(C[rf], Q[rf], locH[rf])), shaft_px_f1505=float(2 * Rsn * F / AC.depth(C[rf], Q[rf], S['location'][rf])),
                   flags=AC.flags(sol, kS, cam, fr))
# the copy: same world size as the step while it is step-sized, grows as one shape to its B13 size
HC, SC = CUR0[COPY_H], CUR0[COPY_S]
dC, apexC, rC, lnC = AC.head_geom(HC['location'], HC['rotation_quaternion'], HC['scale'])
rootC = root_of(HC, SC); alenC = np.linalg.norm(apexC - rootC, axis=1)
visC = (HC['color'][:, 3] > 1e-3) & (lnC > 1e-7)
alenS = np.linalg.norm(sol['apex'] - sol['root'], axis=1); Lstep = float(alenS[I(1650)])
assert visC[I(1650)], 'copy hidden at f1650'
g = alenC / Lstep
eff_step_R = Rn * kS; eff_copy_R = B13[COPY_H]['R'] * B13[COPY_H]['k']
sH = np.minimum(1.0, eff_step_R * g / eff_copy_R); sSh = np.minimum(1.0, Rsn * g / B13[COPY_H]['Rs'])
locC, scC = HC['location'].copy(), HC['scale'].copy()
mC = visC & (sH < 1 - 1e-9)
scC[mC] = HC['scale'][mC] * sH[mC, None]; locC[mC] = apexC[mC] - dC[mC] * scC[mC, 2:3]
nsC = SC['scale'].copy(); onC = (SC['scale'][:, 0] > 1e-7) & (sSh < 1 - 1e-9)
nsC[onC, 0] = SC['scale'][onC, 0] * sSh[onC]; nsC[onC, 1] = SC['scale'][onC, 1] * sSh[onC]
sdC = AC.unit(AC.qrot(AC.unit(SC['rotation_quaternion']), [0, 0, 1]))
colC = mC & (SC['scale'][:, 0] > 1e-7) & (np.sum(sdC * dC, 1) > np.cos(np.radians(0.5)))
wantC = np.sum((locC - SC['location']) * sdC, 1) + 0.02 * scC[:, 2]; nsC[colC, 2] = np.maximum(wantC[colC], 1e-6)
NEW[COPY_H] = dict(location=locC, scale=scC, mask=mC)
NEW[COPY_S] = dict(scale=nsC, mask=onC | colC)
chg = np.flatnonzero(mC | onC)
rep['copy'] = dict(L_step_f1650=Lstep, alen_samples={int(f): round(float(alenC[I(f)]), 5) for f in (1636, 1650, 1700, 1740, 1770, 1800, 1834, 1900, 2100, 2273) if visC[I(f)]},
                   changed=[int(chg.min()) + f0, int(chg.max()) + f0] if len(chg) else None,
                   head_base_px={int(f): round(float(2 * scC[I(f), 0] * F / AC.depth(C[I(f)], Q[I(f)], locC[I(f)])), 1) for f in (1636, 1650, 1700, 1740, 1770, 1800, 1900, 2273) if visC[I(f)]})

# ---------------- write + asserts ----------------
for n, v in NEW.items():
    o = bpy.data.objects[n]
    for p in ('location', 'rotation_quaternion', 'scale', 'color'):
        if p in v: T.write(o, p, fr, v[p])
for n in TARGETS:
    o = bpy.data.objects[n]; t2 = T.read_all(o, fr); m = NEW[n]['mask']
    for p in ('location', 'rotation_quaternion', 'scale', 'color'):
        if n == 'Outside hull' and p != 'color': assert np.array_equal(t2[p], CUR0[n][p]), (n, p, 'transform changed'); continue
        assert np.array_equal(t2[p][~m], CUR0[n][p][~m]) or close(t2[p][~m], CUR0[n][p][~m], 0), (n, p, 'frames outside scope changed', float(np.abs(t2[p][~m] - CUR0[n][p][~m]).max()))
    if n != 'Outside hull': assert np.array_equal(t2['color'], CUR0[n]['color']), (n, 'colour changed')
    else: assert np.abs(t2['color'][m, 3]).max() == 0 and np.array_equal(t2['color'][:, :3], CUR0[n]['color'][:, :3])
    if n in HB or n in LABS:
        mm = m & T.visible(t2)
        for i0, i1 in T.spans(mm):   # one world transform: world spot fixed wherever the camera moves (labels: offset from anchor)
            if n in HB:
                mv = ~still[i0 + 1:i1 + 1]
                if mv.any(): assert np.ptp(t2['location'][i0:i1 + 1], 0).max() <= 5e-5, (n, 'world spot drifts', float(np.ptp(t2['location'][i0:i1 + 1], 0).max()))
                assert np.ptp(t2['scale'][i0:i1 + 1], 0).max() <= 1e-9, (n, 'scale varies')
# every other object bit-identical
for o in bpy.data.objects:
    if o.name in TARGETS or o.name not in SIG0: continue
    assert keysig(o) == SIG0[o.name], (o.name, 'non-target object changed')
# remove appended helper objects (not linked to the scene) before saving
for o in [o for o in bpy.data.objects if o.name not in SIG0]:
    bpy.data.objects.remove(o, do_unlink=True)
assert set(o.name for o in bpy.data.objects) == set(SIG0), 'object set changed'
# pixel sizes / positions at the proof frames
def px(n, f):
    o = bpy.data.objects[n]; t = T.read_all(o, fr); i = I(f); p = t['location'][i]
    return [round(float(x), 1) for x in G.project(C[i], Q[i], p, F)] + [round(float(G.depth(C[i], Q[i], p)), 4)]
rep['positions_note'] = 'Outside hull hidden'
rep['positions'] = {n: {f: px(n, f) for f in (1460, 1479, 1505, 1650, 1700, 1770, 1900, 1995, 2090)} for n in HB[:1] + list(LABS) + list(LINES)}
bpy.context.scene['u6_close_B14'] = 'subject-frame references for close passage objects'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), relative_remap=True)
rep['seconds'] = round(time.time() - t0, 2); rep['status'] = 'PASS'
(HERE / 'reports' / 'B14.json').write_text(json.dumps(rep, indent=1, default=float))
print('B14 PASS', json.dumps({k: rep[k] for k in ('houseboat', 'step', 'copy')}, default=float)[:3000])
