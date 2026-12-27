"""U5-land (Dec 24 2026): two fixes, one render window each.
1. Mean arrow landing (REV5 FAIL): head base exactly 30.0 px f2404-2972 (subject period,
   world size kept), then camera slide/landing grows it to 202 px at f3075 and a 146 px
   disc at f3236 covering the grid hub, vanishing at the 5->6 join.
   Ravi decision (Unit 6 option B): shrink head+shaft into the tip from f2972, head never
   over 30 px base, fully gone by f3236. Envelope E = min(smoothstep exit 2972->3236 to
   0.002, 30/head_base_px) so the arrow keeps its subject-period screen size while its
   world size collapses into the tip, then exits. Tip fixed, head shrinks backwards,
   shaft radius shares E, shaft end re-meets head base. Tip/shaft edges share E.
2. Blank orange cards f409-538: A06 moved Tag lettering+porcelain to the world anchor
   (depth 0.224) but left the rim lens-pinned (depth 0.0286, in front), so the filled
   rim covers porcelain+text. Fix: rim takes porcelain loc/scale (v6 ratio 1:1, rim dims
   slightly larger = border), offset eps behind porcelain; lettering eps in front.
  blender -b Direction-05-Ravi-v7-w1.blend -t 2 --python-exit-code 1 -P u5_land_fix.py -- OUT.blend [--dry]
"""
import sys, json, time, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic']
import bpy, numpy as np
import bpy_tracks as T, arrow_world_core as AC

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); DRY = '--dry' in argv
assert DRY or not OUT.exists(), ('refusing overwrite', OUT)
t0 = time.time(); fr = T.frames(); f0 = int(fr[0]); I = lambda f: f - f0
C, Q, F = T.cam_track(fr)
EXIT = (2972, 3236); EXIT_END = 0.002; CEIL = AC.MAX_HEAD_BASE_PX

def keysig(o):
    h = hashlib.sha256(); ad = o.animation_data
    for fc in sorted(ad.action.fcurves, key=lambda c: (c.data_path, c.array_index)) if ad and ad.action else []:
        buf = np.empty(2 * len(fc.keyframe_points), np.float32); fc.keyframe_points.foreach_get('co', buf)
        h.update(f'{fc.data_path}{fc.array_index}'.encode()); h.update(buf.tobytes())
    h.update(np.array(list(o.location) + list(o.scale) + list(o.rotation_quaternion) + list(o.color), np.float64).tobytes())
    return h.hexdigest()
SIG0 = {o.name: keysig(o) for o in bpy.data.objects}

# ---------- 1. Mean arrow ----------
HEAD, TIP, SHAFT, SEDGE = 'Mean • head', 'Mean • tip edge', 'Mean • shaft', 'Mean • shaft edge'
objs = {n: T.ob(n) for n in (HEAD, TIP, SHAFT, SEDGE)}
tr = {n: T.read_all(o, fr) for n, o in objs.items()}
H = tr[HEAD]
d, apex, r, ln = AC.head_geom(H['location'], H['rotation_quaternion'], H['scale'])
vis = (H['color'][:, 3] > 1e-3) & (ln > 1e-7)
bpx = 2 * H['scale'][:, 0] * F / np.maximum(1e-9, AC.depth(C, Q, H['location']))
assert abs(bpx[I(2600)] - 30.0) < 0.05 and bpx[I(3075)] > 190, (bpx[I(2600)], bpx[I(3075)])
x = np.clip((fr - EXIT[0]) / (EXIT[1] - EXIT[0]), 0, 1); s = x * x * (3 - 2 * x)
Eexit = 1 - s * (1 - EXIT_END)
E = np.where(fr <= EXIT[0], 1.0, np.minimum(Eexit, 29.99 / np.maximum(bpx, 1e-9)))
E = np.minimum.accumulate(np.minimum(E, 1.0))  # never grow back as camera recedes
assert np.all(np.diff(E[I(EXIT[0]):]) <= 1e-12), 'envelope not monotone'
new_bpx = bpx * E
assert new_bpx[vis].max() <= CEIL + 1e-4, new_bpx[vis].max()
assert new_bpx[I(3236)] < 0.5, new_bpx[I(3236)]
mE = vis & (np.abs(E - 1) > 1e-12)
changed_mean = [int(fr[mE].min()), int(fr[mE].max())] if mE.any() else None

def shrink_cone(name):
    t = tr[name]; dd, ap, rr, ll = AC.head_geom(t['location'], t['rotation_quaternion'], t['scale'])
    sc = t['scale'].copy(); sc[mE] *= E[mE, None]
    loc = t['location'].copy(); loc[mE] = ap[mE] - dd[mE] * sc[mE, 2:3]
    return loc, sc, ap
locH, scH, apexH = shrink_cone(HEAD)
locT, scT, apexT = shrink_cone(TIP)

def shrink_shaft(name, base_loc, base_sc_z):
    t = tr[name]; sc = t['scale'].copy()
    shon = t['scale'][:, 0] > 1e-7
    m = mE & shon
    sc[m, 0] *= E[m]; sc[m, 1] *= E[m]
    sd = AC.unit(AC.qrot(AC.unit(t['rotation_quaternion']), [0, 0, 1]))
    want = np.sum((base_loc - t['location']) * sd, 1) + 0.02 * base_sc_z
    sc[m, 2] = np.maximum(want[m], 1e-6)
    return sc, m
scS, mS = shrink_shaft(SHAFT, locH, scH[:, 2])
scSE, mSE = shrink_shaft(SEDGE, locT, scT[:, 2])
# Light on mean: glow along shaft; scale with E where visible in changed span
lights = [o for o in bpy.data.objects if o.name.startswith('Light on mean')]
light_new = {}
for o in lights:
    t = T.read_all(o, fr); sc = t['scale'].copy()
    m = mE & (t['scale'][:, 0] > 1e-7) & (t['color'][:, 3] > 1e-3)
    if m.any(): sc[m] *= E[m, None]; light_new[o.name] = (o, t, sc, m)

# ---------- 2. Tag rims ----------
EPS = 2e-4
tag_new = {}; changed_tag = []
for boat in ('speedboat', 'houseboat'):
    rim = T.ob(f'Tag | {boat} • rim'); por = T.ob(f'Tag | {boat} • porcelain'); let = T.ob(f'Tag | {boat} • lettering')
    rp, pp, lp = T.read_all(rim, fr), T.read_all(por, fr), T.read_all(let, fr)
    visp = (pp['color'][:, 3] > 0.01) & (pp['scale'][:, 0] > 1e-7)
    nrm = AC.unit(AC.qrot(AC.unit(pp['rotation_quaternion']), [0, 0, 1]))
    toward = np.sign(np.sum(nrm * (C - pp['location']), 1)); toward[toward == 0] = 1
    nrm = nrm * toward[:, None]
    rloc, rsc = rp['location'].copy(), rp['scale'].copy()
    lloc = lp['location'].copy()
    rloc[visp] = pp['location'][visp] - nrm[visp] * EPS
    rsc[visp] = pp['scale'][visp]
    lloc[visp] = pp['location'][visp] + nrm[visp] * EPS
    # depth order assert on visible frames
    dr = AC.depth(C, Q, rloc); dp = AC.depth(C, Q, pp['location']); dl = AC.depth(C, Q, lloc)
    assert np.all(dr[visp] > dp[visp]) and np.all(dp[visp] > dl[visp]), boat
    tag_new[boat] = (rim, rp, rloc, rsc, let, lp, lloc, visp)
    if visp.any(): changed_tag.append([int(fr[visp].min()), int(fr[visp].max())])

targets = {HEAD, TIP, SHAFT, SEDGE} | set(light_new) | {f'Tag | {b} • {p}' for b in ('speedboat', 'houseboat') for p in ('rim', 'lettering')}
if not DRY:
    T.write(objs[HEAD], 'location', fr, locH); T.write(objs[HEAD], 'scale', fr, scH)
    T.write(objs[TIP], 'location', fr, locT); T.write(objs[TIP], 'scale', fr, scT)
    T.write(objs[SHAFT], 'scale', fr, scS); T.write(objs[SEDGE], 'scale', fr, scSE)
    for o, t, sc, m in light_new.values(): T.write(o, 'scale', fr, sc)
    for rim, rp, rloc, rsc, let, lp, lloc, visp in tag_new.values():
        T.write(rim, 'location', fr, rloc); T.write(rim, 'scale', fr, rsc); T.write(let, 'location', fr, lloc)
    # asserts: outside scope bit-identical, tip fixed, others untouched (incl. grid curves)
    H2 = T.read_all(objs[HEAD], fr)
    assert np.array_equal(H2['location'][~mE], H['location'][~mE]) and np.array_equal(H2['scale'][~mE], H['scale'][~mE])
    for p in ('rotation_quaternion', 'color'): assert np.array_equal(H2[p], H[p]), p
    d2, ap2, _, _ = AC.head_geom(H2['location'], H2['rotation_quaternion'], H2['scale'])
    assert np.abs(ap2[vis] - apex[vis]).max() <= 8 * np.spacing(np.float32(4.0)).item(), 'tip moved'
    for boat, (rim, rp, rloc, rsc, let, lp, lloc, visp) in tag_new.items():
        r2, l2 = T.read_all(rim, fr), T.read_all(let, fr)
        assert np.array_equal(r2['location'][~visp], rp['location'][~visp]) and np.array_equal(r2['scale'][~visp], rp['scale'][~visp]), boat
        assert np.array_equal(l2['location'][~visp], lp['location'][~visp]), boat
    for o in bpy.data.objects:
        if o.name in targets: continue
        assert keysig(o) == SIG0[o.name], (o.name, 'non-target object changed')
    bpy.context.scene['u5_land'] = 'Mean arrow shrink-into-tip exit f2972-3236 (<=30px); Tag rims behind porcelain'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), relative_remap=True)

samp = (2375, 2404, 2600, 2850, 2972, 3000, 3050, 3075, 3100, 3150, 3200, 3236)
rep = dict(job='U5-land', src=bpy.data.filepath, out=str(OUT), dry=DRY, exit=list(EXIT), exit_end=EXIT_END,
           changed_mean=changed_mean, changed_tag=changed_tag, lights_changed=sorted(light_new),
           max_head_base_px_old=float(bpx[vis].max()), max_head_base_px_new=float(new_bpx[vis].max()),
           head_base_px={f: [round(float(bpx[I(f)]), 1), round(float(new_bpx[I(f)]), 1), round(float(E[I(f)]), 4)] for f in samp},
           seconds=round(time.time() - t0, 2), status='PASS')
(HERE / ('report-dry.json' if DRY else 'report.json')).write_text(json.dumps(rep, indent=1, default=float))
print('U5-LAND PASS', json.dumps(rep, default=float)[:2000])
