"""B15 / U6-land (Dec 24 2026): the House mean arrow ("the copy") at the landing.
Flaw (U6-close proof): the copy's one world size came from the far shot (B13: D 1.167, eff head radius 0.00703,
shaft 0.00277). The camera dives to its tip for "The direction we followed was its average" and the head grows
to 108 px base by f2273 (a gold ball on a ~40 px shaft), then pops off at f2274.
Measured (probe_u6land): head visible to f2273, hidden (alpha 0) f2274+; v4b head 28-30 px base to f2244, then
shrinks to 6.6 px at f2273 (a shrink exit), hidden from f2274.
Decision (Ravi's rule: one world size per object, reference = the moment it is the subject):
  * subject at the landing = "The direction we followed" (direction @2220 .. followed @2270); f2346 cannot be the
    reference because the head is hidden from f2274 (the point is the subject at "average" @2290).
  * world size: v4b's look at f2220 (28.5 px) would break the arrow standard's 30 px base ceiling by f2244 as
    the camera keeps closing, so the size is the largest one world size whose head base never exceeds 30 px on any
    visible frame. Shaft keeps B13's head/shaft proportion. Head and shaft share one factor.
  * exit: the copy shrinks into its own tip (the house mean point = "its average") over f2244-2273, the same
    frames v4b's head shrank, smoothstep 1 -> 0.03 (mirror of grow-from-dot), then the existing hide at f2274.
    Reason: it delivered its meaning; it collapses into the point it pointed at; no pop of a large disc.
  * the grow from the step's size (B14, f1636+) is kept: same formula, capped at the new world size instead.
  * consequence, honest: in the far shot (f1795-2140) the head is ~4 px base (was ~13). Flagged, not faked.
Tip fixed, head grows backwards, straight shaft end re-meets the head base. Colour/rotation untouched.
  blender -b Direction-06-Ravi-v5e-baked.blend -t 2 --python-exit-code 1 -P b15_u6_copy_landing.py -- OUT.blend
"""
import sys, os, json, time, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
PREP = HERE.parent
sys.path[:0] = [str(HERE), str(PREP.parents[1] / 'origin-grid' / 'stability' / 'atomic')]
import bpy, numpy as np
import bpy_tracks as T
import arrow_world_core as AC

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); assert not OUT.exists(), ('refusing overwrite', OUT)
assert '/deliver/' not in str(OUT) and 'v5e' not in OUT.name
DRY = '--dry' in argv
B13 = json.loads((PREP.parents[1] / 'origin-grid/stability/atomic/reports/B13.json').read_text())['arrows']
B14 = json.loads((HERE / 'reports' / 'B14.json').read_text())
COPY_H, COPY_S = 'House mean • head', 'House mean • shaft'
EXIT = (2244, 2273); EXIT_END = 0.03; REF = 2220; CEIL = AC.MAX_HEAD_BASE_PX
t0 = time.time()
fr = T.frames(); f0 = int(fr[0]); I = lambda f: f - f0
C, Q, F = T.cam_track(fr)

def keysig(o):
    h = hashlib.sha256(); ad = o.animation_data
    for fc in sorted(ad.action.fcurves, key=lambda c: (c.data_path, c.array_index)) if ad and ad.action else []:
        buf = np.empty(2 * len(fc.keyframe_points), np.float32); fc.keyframe_points.foreach_get('co', buf)
        h.update(f'{fc.data_path}{fc.array_index}'.encode()); h.update(buf.tobytes())
    h.update(np.array(list(o.location) + list(o.scale) + list(o.rotation_quaternion) + list(o.color), np.float64).tobytes())
    return h.hexdigest()
SIG0 = {o.name: keysig(o) for o in bpy.data.objects}
oH, oS = T.ob(COPY_H), T.ob(COPY_S)
H, S = T.read_all(oH, fr), T.read_all(oS, fr)

# ---- constants from the reports (B13 far size, B14 step size) ----
effB = B13[COPY_H]['R'] * B13[COPY_H]['k']; RsB = B13[COPY_H]['Rs']
eff_step = B14['step']['R'] * B14['step']['k']; Rsn = B14['step']['Rs']; Lstep = B14['copy']['L_step_f1650']

d, apex, r, ln = AC.head_geom(H['location'], H['rotation_quaternion'], H['scale'])
visH = (H['color'][:, 3] > 1e-3) & (ln > 1e-7)
shon = S['scale'][:, 0] > 1e-7
root = apex - d * (2 * ln)[:, None]; root[shon] = S['location'][shon]
alen = np.linalg.norm(apex - root, axis=1); g = alen / Lstep
assert visH[I(2273)] and not visH[I(2274)], 'expected head visible to f2273, hidden from f2274'
far = visH & (g > effB / eff_step * 1.01)
assert far.sum() > 100 and abs(np.median(r[far]) / effB - 1) < 1e-3, ('current far head radius is not B13 size', float(np.median(r[far])), effB)

def env(f):
    x = np.clip((f - EXIT[0]) / (EXIT[1] - EXIT[0]), 0, 1); s = x * x * (3 - 2 * x)
    return 1 - s * (1 - EXIT_END)
E = env(fr.astype(float))
sH_old = np.minimum(1.0, eff_step * g / effB); sS_old = np.minimum(1.0, Rsn * g / RsB)

def build(eff_new):
    Rs_new = eff_new * RsB / effB
    sH_new = np.minimum(1.0, eff_step * g / eff_new) * (eff_new / effB) * E
    sS_new = np.minimum(1.0, Rsn * g / Rs_new) * (Rs_new / RsB) * E
    kH = np.where(visH, sH_new / np.maximum(sH_old, 1e-12), 1.0)
    kS = np.where(shon, sS_new / np.maximum(sS_old, 1e-12), 1.0)
    sc = H['scale'] * kH[:, None]; loc = apex - d * sc[:, 2:3]
    base = loc
    bpx = 2 * sc[:, 0] * F / np.maximum(1e-9, AC.depth(C, Q, base))
    return dict(eff=eff_new, Rs=Rs_new, kH=kH, kS=kS, sc=sc, loc=loc, bpx=bpx)

lo, hi = eff_step, effB
for _ in range(50):
    mid = 0.5 * (lo + hi)
    if build(mid)['bpx'][visH].max() <= CEIL: lo = mid
    else: hi = mid
N = build(lo)
assert N['bpx'][visH].max() <= CEIL + 1e-6
locH, scH, kH, kS = N['loc'], N['sc'], N['kH'], N['kS']
mH = visH & (np.abs(kH - 1) > 1e-9)
assert np.all(kH[visH] <= 1 + 1e-9), 'head grew somewhere'
# shaft radius; straight shaft end meets the new head base (B13/B14 rule) on collinear frames
nsS = S['scale'].copy(); mS = shon & (np.abs(kS - 1) > 1e-9)
nsS[mS, 0] *= kS[mS]; nsS[mS, 1] *= kS[mS]
sd = AC.unit(AC.qrot(AC.unit(S['rotation_quaternion']), [0, 0, 1]))
col = (mH | mS) & shon & visH & (np.sum(sd * d, 1) > np.cos(np.radians(0.5)))
want = np.sum((locH - S['location']) * sd, 1) + 0.02 * scH[:, 2]; nsS[col, 2] = np.maximum(want[col], 1e-6)
mS2 = mS | col

# ---- overlap check vs every other world head: never worse than v5e ----
def cone(tr):
    dd, ap, rr, ll = AC.head_geom(tr['location'], tr['rotation_quaternion'], tr['scale'])
    return ap, ap - dd * ll[:, None], rr, (tr['color'][:, 3] > 1e-3) & (ll > 1e-7)
others = [o for o in bpy.data.objects if o.name.endswith('• head') and o.name != COPY_H and o.parent is None and o.animation_data]
oldc = (apex, H['location'], H['scale'][:, 0], visH)
newc = (apex, locH, scH[:, 0], visH)
ov = {}
for o in others:
    a2, b2, r2, v2 = cone(T.read_all(o, fr)); both = visH & v2
    if not both.any(): continue
    def touch(c):
        return int(((AC.seg_dist(c[0][both], c[1][both], a2[both], b2[both]) - (c[2][both] + r2[both])) < 0).sum())
    to, tn = touch(oldc), touch(newc)
    if to or tn: ov[o.name] = [to, tn]
    assert tn <= to, (o.name, 'overlap got worse', to, tn)

# ---- write + asserts ----
if not DRY:
    T.write(oH, 'location', fr, locH); T.write(oH, 'scale', fr, scH); T.write(oS, 'scale', fr, nsS)
    H2, S2 = T.read_all(oH, fr), T.read_all(oS, fr)
    for p in ('location', 'scale'):
        assert np.array_equal(H2[p][~mH], H[p][~mH]), (COPY_H, p, 'frames outside scope changed')
    assert np.array_equal(S2['scale'][~mS2], S['scale'][~mS2]), (COPY_S, 'frames outside scope changed')
    for p in ('rotation_quaternion', 'color'):
        assert np.array_equal(H2[p], H[p]) and np.array_equal(S2[p], S[p]), (p, 'changed')
    assert np.array_equal(S2['location'], S['location'])
    d2, ap2, _, _ = AC.head_geom(H2['location'], H2['rotation_quaternion'], H2['scale'])
    assert np.abs(ap2[visH] - apex[visH]).max() <= 8 * np.spacing(np.float32(4.0)).item(), 'tip moved'
    for o in bpy.data.objects:
        if o.name in (COPY_H, COPY_S): continue
        assert keysig(o) == SIG0[o.name], (o.name, 'non-target object changed')
    bpy.context.scene['u6_land_B15'] = 'House mean arrow: landing subject size + shrink-into-tip exit f2244-2273'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), relative_remap=True)

ch = np.flatnonzero(mH | mS2)
samp = (1650, 1700, 1740, 1770, 1795, 1834, 1900, 2100, 2162, 2200, 2220, 2238, 2244, 2250, 2256, 2262, 2268, 2273)
shaft_end_px = 2 * nsS[:, 0] * F / np.maximum(1e-9, AC.depth(C, Q, locH))
under14 = visH & (N['bpx'] < AC.MIN_HEAD_LEN_PX) & (np.arange(len(fr)) < I(EXIT[0]))
rep = dict(job='B15', src=bpy.data.filepath, out=str(OUT), dry=DRY, ref_frame=REF, exit=list(EXIT), exit_end=EXIT_END,
           eff_head_R_old=effB, eff_head_R_new=N['eff'], Rs_old=RsB, Rs_new=N['Rs'], factor=N['eff'] / effB,
           changed=[int(ch.min()) + f0, int(ch.max()) + f0], max_head_base_px=float(N['bpx'][visH].max()),
           max_frame=int(np.flatnonzero(visH)[np.argmax(N['bpx'][visH])]) + f0,
           head_base_px={f: [round(float(2 * H['scale'][I(f), 0] * F / AC.depth(C[I(f)], Q[I(f)], H['location'][I(f)])), 1), round(float(N['bpx'][I(f)]), 1)] for f in samp},
           shaft_px_at_head={f: round(float(shaft_end_px[I(f)]), 1) for f in samp},
           under_14px_before_exit=AC.spans(under14, fr), overlap_touch_frames_old_new=ov, seconds=round(time.time() - t0, 2), status='PASS')
(HERE / 'reports' / ('B15-dry.json' if DRY else 'B15.json')).write_text(json.dumps(rep, indent=1, default=float))
print('B15 PASS', json.dumps(rep, default=float)[:2500])
