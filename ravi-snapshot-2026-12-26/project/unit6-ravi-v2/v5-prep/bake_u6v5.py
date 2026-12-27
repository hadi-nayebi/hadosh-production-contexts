"""J07/J57c Unit 6 v5 grid-grammar scene prep (GRAMMAR-PLAN beats #14-#17). NO render.

  blender -b Direction-06-Ravi-v4b.blend -P bake_u6v5.py -- OUT.blend PREPDIR

J57c (Hadi Dec 24 15:02/15:04, FIX-SPEC.md): every grid is a real 3D object at its
origin in world space, fixed axes, only the camera moves. Frames come from
u6_grid_frames.py; no screen-derived placement/size/brightness input remains.
#14 G-MAP: Unit 5's landed grid continued (origin O, axes g.AX, landed L, carried
    through the join map T; asserts origin diff <=1e-4, axes <=0.1 deg vs Unit 5).
    Already full at f1, pulse on "dimensions" (f555), exit f630-672 over "So let's
    choose a different three." The scene's dashed axes hold and leave WITH the grid
    (alpha keys after f560 rewritten: hold, then ease to 0 over f630-672).
#15/#16 no grid.
#17 G-LANDING: house local grid, world fit at the House mean point, L in world
    units (never shrunk for frame-edge clearance; that is a framing question),
    builds from f2220 ("direction"), holds past the final frame (= Unit 7 start),
    no pulse (Unit 7 pulses it on "local map again").
Brightness: one fixed world constant (u6_grid_frames.GRID_FLOOR) for both events,
cap='event' (steady contrast). Fast bake (J39) with progress.
Env: U5_END (3236), U5_LM_APPEAR (3075), PULSE14 (555), LEAVE14 (672),
     APPEAR17 (2220), PROBES (1,555,640,2290,2346)
Music: not touched here; the Unit 6 music in-point is music-inpoint.json.
"""
import sys, os, json, time
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/v5-prep')
import bpy
import numpy as np
from mathutils import Vector
import grid_prep as gp
import u6_grid_frames as gf
og = gp.og
t0 = time.time()
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); PREP = Path(argv[1]); PREP.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
E = lambda k, d: type(d)(os.environ.get(k, d))
U5_END, U5_LM_APPEAR = E('U5_END', 3236), E('U5_LM_APPEAR', 3075)
PULSE14, LEAVE14, APPEAR17 = E('PULSE14', 555), E('LEAVE14', 672), E('APPEAR17', 2220)
PROBES = [int(x) for x in os.environ.get('PROBES', '1,555,640,2290,2346').split(',')]
log = dict(input=bpy.data.filepath, frames=(sc.frame_start, sc.frame_end))
sig0 = gp.key_signature(); log['counts_before'] = gp.counts()

# ---- remove the v4b D2 grid (old event) -------------------------------------------------
old = [o for o in bpy.data.objects if o.name.startswith('Origin grid')]
log['removed_old_grid_objects'] = len(old)
for o in old: bpy.data.objects.remove(o, do_unlink=True)
c = bpy.data.collections.get('Origin grid')
if c: bpy.data.collections.remove(c)

def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
words = json.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/timing/words-u6.json'))
WORDS = [(w['f0'], w['f1']) for w in words]

# ---- world-fixed frames (u6_grid_frames; asserts inside) ---------------------------------
origin14, axes14, L14, log['frame14'] = gf.frame14()
origin17, axes17, L17, log['frame17'] = gf.frame17(sc, ctr)
print('FRAME14 origin', list(origin14), 'L', L14,
      'diff_vs_u5', log['frame14']['origin_diff_vs_u5'], flush=True)
print('FRAME17 origin', list(origin17), 'L', L17, 'floor', gf.GRID_FLOOR, flush=True)

# Phase: Unit 5's landed grid is U5_END-U5_LM_APPEAR frames old on its last frame; every
# kit state channel is at rest from appear+60, so appear=-60 gives the identical f1 state.
A14 = max(1 - (U5_END - U5_LM_APPEAR), -60)
print('PHASE A14', A14, flush=True)
log['cap'] = dict(floor=gf.GRID_FLOOR, rule='one fixed world constant, both events (J57c)')

# ---- specs (constant world frames; check_spec asserts no per-frame origin/axes) ----------
s14 = og.Spec(origin14, axes14, L14, appear=A14, pulse_word=PULSE14, leave=LEAVE14,
              z_axis=False, quiet=[(358, 428)], words=WORDS, name='U6 14 map',
              role='local', cap='event')
s17 = og.Spec(origin17, axes17, L17, appear=APPEAR17, pulse_word=None,
              leave=sc.frame_end + 45, z_axis=False,   # holds through the last frame
              words=WORDS, name='U6 17 house', role='local', cap='event')
gf.check_spec(s14, origin14, axes14, L14); gf.check_spec(s17, origin17, axes17, L17)
log['specs'] = [dict(name=s.name, appear=s.appear, full_at=s.full_at, exit0=s.exit0, leave=s.leave,
                     pulses=[dict(word=p['word'], peak=p['peak'], ring=(p['ring0'], p['ring1'])) for p in s.pulses],
                     L=s.L, notes=s.notes) for s in (s14, s17)]

# ---- axes leave with the #14 grid (alpha values/keys after f560 only) ---------------------
ax_changed = []
for j in range(3):
    for i in range(-10, 10):
        o = sc.objects['Axis %d %d' % (j, i)]
        act = o.animation_data.action if o.animation_data else None
        if not act: continue
        for fc in act.fcurves:
            if fc.data_path != 'color' or fc.array_index != 3: continue
            v560 = fc.evaluate(560)
            for k in [k for k in fc.keyframe_points if k.co[0] > 560][::-1]: fc.keyframe_points.remove(k)
            for f, v in ((s14.exit0, v560), (LEAVE14, 0.)):
                k = fc.keyframe_points.insert(f, v); k.interpolation = 'BEZIER'
            for k in fc.keyframe_points:
                if k.co[0] >= 560: k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update(); ax_changed.append((o.name, round(v560, 3)))
log['axes_rekeyed'] = len(ax_changed); log['axes_v560_range'] = (min(v for _, v in ax_changed), max(v for _, v in ax_changed)) if ax_changed else None

# ---- bake (fast, progress; label rects are masking/rendering only, never placement) -------
LABELS = tuple(p for p in og.LABEL_PATTERNS if 'drum' not in p.lower()) + ('housing',)
rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)
rep = []
print('BAKE START', time.time()-t0, flush=True)
og.bake_objects(sc, [s14, s17], rects=rects, shaft_floor=gf.floor_fn, report=rep,
                fast=True, progress_every=50)
log['bake_report'] = rep
sig1 = gp.key_signature()
log['existing_curves_key_times_changed'] = len([k for k in sig0 if sig1.get(k) != sig0[k]])
log['counts_after'] = gp.counts(); log['frames_after'] = (sc.frame_start, sc.frame_end)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, copy=False)
log['saved'] = str(OUT); log['size_bytes'] = OUT.stat().st_size
print('SAVED', OUT, log['size_bytes'], time.time()-t0, flush=True)

# ---- probes: grid-only measurements on single frames (measurement, never an input) --------
shots = gp.Shots(sc); G = gp.grid_objs(); probes = {}
for f in PROBES:
    gp.set_hidden(G, True); base = gp.lum(shots.img(f))
    gp.set_hidden(G, False); img = shots.img(f, PREP / ('probe-f%04d.png' % f)); full = gp.lum(img)
    d = np.clip(full - base, 0, None) * 255. if full.max() <= 1.01 else np.clip(full - base, 0, None)
    band = np.concatenate([d[:3].ravel(), d[-3:].ravel(), d[:, :3].ravel(), d[:, -3:].ravel()])
    probes[f] = dict(grid_max=float(d.max()), grid_p99=float(np.percentile(d[d > 1], 99)) if (d > 1).any() else 0.,
                     lit_px_over2=int((d > 2).sum()), edge_band_max=float(band.max()))
    print('PROBE', f, probes[f])
shots.close()
log['probes'] = probes; log['secs'] = round(time.time() - t0, 1)
log['edge_flag'] = ('edge_band_max is reported, never fixed by shrinking a grid; '
                    'clearance failure is a framing decision (FIX-SPEC 5)')
(PREP / 'bake-u6v5-log.json').write_text(json.dumps(log, indent=1, default=str))
print('BAKE U6V5 DONE', json.dumps(dict(cap=log['cap'], frame14=log['frame14'],
      frame17=log['frame17'], specs=log['specs'],
      key_changes=log['existing_curves_key_times_changed'], axes=log['axes_rekeyed'],
      secs=log['secs']), default=str)[:3000])
