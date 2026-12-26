"""B15b / U6-land2 (Dec 24 2026): Ravi option B for the House mean arrow ("the copy") landing.
B15 (v5f) used one small world size everywhere: landing fixed, but far-shot head ~4 px while the narration
makes it the subject ("it still points the same way", "That step points toward the idea of a house").
Decision (Ravi): keep the old far-shot world size (B13, head ~13-14 px) while the arrow is the subject, then
shrink head+shaft into its own tip starting at "As we draw closer" (~f2140) -- the shrink is the arrow's exit,
like v4b's head shrink f2244-2273, only earlier and longer. Head never over 30 px base on any visible frame;
gone with the existing hide at f2274. Envelope E(f)=exp(-K*u^1.5), u=(f-2140)/133, K=-ln(0.06): E=1 to f2140,
0.06 at f2273 (head ~6.5 px, v4b 6.6). Tip fixed, head grows backwards, shaft shares the factor and its
straight end re-meets the head base. Input is v5f: desired size is expressed relative to B13 and divided by
B15's applied factor, restoring the far size exactly (float32 rounding only).
  blender -b Direction-06-Ravi-v5f-baked.blend -t 2 --python-exit-code 1 -P b15b_u6_copy_landing_b.py -- OUT.blend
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
assert '/deliver/' not in str(OUT) and 'v5f' not in OUT.name and 'v5e' not in OUT.name
DRY = '--dry' in argv
B13 = json.loads((PREP.parents[1] / 'origin-grid/stability/atomic/reports/B13.json').read_text())['arrows']
B14 = json.loads((HERE / 'reports' / 'B14.json').read_text())
COPY_H, COPY_S = 'House mean • head', 'House mean • shaft'
EXIT = (2140, 2273); EXIT_END = 0.06; REF = 2220; CEIL = AC.MAX_HEAD_BASE_PX
B15 = json.loads((HERE / 'reports' / 'B15.json').read_text())
eff_cur = B15['eff_head_R_new']; Rs_cur = B15['Rs_new']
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
assert far.sum() > 100 and abs(np.median(r[far]) / eff_cur - 1) < 1e-3, ('current far head radius is not B15 size', float(np.median(r[far])), eff_cur)

def env_b(f):  # option B exit shrink, relative to the old far-shot size
    u = np.clip((f - EXIT[0]) / (EXIT[1] - EXIT[0]), 0, 1)
    return np.exp(np.log(EXIT_END) * u ** 1.5)
def env_b15(f):  # B15's applied exit, relative to its small size
    x = np.clip((f - 2244) / (2273 - 2244), 0, 1); s = x * x * (3 - 2 * x)
    return 1 - s * (1 - 0.03)
E = env_b(fr.astype(float)); E15 = env_b15(fr.astype(float))
sH_old = np.minimum(1.0, eff_step * g / effB); sS_old = np.minimum(1.0, Rsn * g / RsB)
sH_cur = np.minimum(1.0, eff_step * g / eff_cur) * (eff_cur / effB) * E15
sS_cur = np.minimum(1.0, Rsn * g / Rs_cur) * (Rs_cur / RsB) * E15

def build(eff_new):
    Rs_new = eff_new * RsB / effB
    sH_new = sH_old * E
    sS_new = sS_old * E
    kH = np.where(visH, sH_new / np.maximum(sH_cur, 1e-12), 1.0)
    kS = np.where(shon, sS_new / np.maximum(sS_cur, 1e-12), 1.0)
    sc = H['scale'] * kH[:, None]; loc = apex - d * sc[:, 2:3]
    base = loc
    bpx = 2 * sc[:, 0] * F / np.maximum(1e-9, AC.depth(C, Q, base))
    return dict(eff=eff_new, Rs=Rs_new, kH=kH, kS=kS, sc=sc, loc=loc, bpx=bpx)

N = build(effB)  # desired size = old far-shot size; envelope E carries the exit
assert N['bpx'][visH].max() <= CEIL + 1e-6
locH, scH, kH, kS = N['loc'], N['sc'], N['kH'], N['kS']
mH = visH & (np.abs(kH - 1) > 1e-9)
assert np.all(np.abs(kH[visH & (fr <= 1730)] - 1) < 1e-6), 'grow phase changed'
assert abs(N['bpx'][I(1900)] - 12.9) < 0.3 and abs(N['bpx'][I(2100)] - 14.0) < 0.3, 'far size not restored'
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
    bpy.context.scene['u6_land_B15b'] = 'House mean arrow: far size while subject, shrink-into-tip exit f2140-2273 (option B)'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), relative_remap=True)

ch = np.flatnonzero(mH | mS2)
samp = (1650, 1700, 1740, 1770, 1795, 1834, 1900, 2100, 2162, 2200, 2220, 2238, 2244, 2250, 2256, 2262, 2268, 2273)
shaft_end_px = 2 * nsS[:, 0] * F / np.maximum(1e-9, AC.depth(C, Q, locH))
under14 = visH & (N['bpx'] < AC.MIN_HEAD_LEN_PX) & (np.arange(len(fr)) < I(EXIT[0]))
rep = dict(job='B15b', src=bpy.data.filepath, out=str(OUT), dry=DRY, ref_frame=REF, exit=list(EXIT), exit_end=EXIT_END,
           eff_head_R_old=eff_cur, eff_head_R_new=N['eff'], Rs_old=Rs_cur, Rs_new=N['Rs'], factor=N['eff'] / eff_cur, envelope='exp(ln(0.06)*u^1.5), u=(f-2140)/133',
           changed=[int(ch.min()) + f0, int(ch.max()) + f0], max_head_base_px=float(N['bpx'][visH].max()),
           max_frame=int(np.flatnonzero(visH)[np.argmax(N['bpx'][visH])]) + f0,
           head_base_px={f: [round(float(2 * H['scale'][I(f), 0] * F / AC.depth(C[I(f)], Q[I(f)], H['location'][I(f)])), 1), round(float(N['bpx'][I(f)]), 1)] for f in samp},
           shaft_px_at_head={f: round(float(shaft_end_px[I(f)]), 1) for f in samp},
           under_14px_before_exit=AC.spans(under14, fr), overlap_touch_frames_old_new=ov, seconds=round(time.time() - t0, 2), status='PASS')
(HERE / 'reports' / ('B15b-dry.json' if DRY else 'B15b.json')).write_text(json.dumps(rep, indent=1, default=float))
print('B15b PASS', json.dumps(rep, default=float)[:2500])
