"""J47 prep / J40 run, J57c world-fixed: re-bake Unit 6 #14 + #17 grids. NO render.

  python3 rebake_u6_17.py --estimate        # pure python: prints BAKE_TIMEOUT_S for the runner's `timeout`
  blender -b Direction-06-Ravi-v5.blend -t 2 -P rebake_u6_17.py -- OUT.blend PREPDIR

Runner (J40, render slot):
  cp Direction-06-Ravi-v5.blend Direction-06-Ravi-v5.pre-rebake17.blend   # backup, keep
  timeout $(python3 rebake_u6_17.py --estimate) blender -b Direction-06-Ravi-v5.blend -t 2 \
      -P rebake_u6_17.py -- Direction-06-Ravi-v5-rebake17.blend .
  Promote OUT over Direction-06-Ravi-v5.blend ONLY if the log says REBAKE17 PASS.

J57c (Hadi Dec 24 15:02/15:04, FIX-SPEC.md) supersedes the J47 screen-derived fix
(#17 ellipse-fit shrink + rendered-shaft brightness; #14 frozen from the old log).
Both specs now come from u6_grid_frames.py, world-fixed, no screen input:
  #14 = Unit 5's landed grid (origin O, axes g.AX, landed L) carried through the
        join map T; asserts origin diff <=1e-4 and axes <=0.1 deg vs Unit 5.
  #17 = house world fit (origin/axes kept, 90.00 deg), L in world units, never
        shrunk for frame-edge clearance (a framing question, reported not gated).
  Brightness = one fixed world constant (GRID_FLOOR 0.10796, both events; reason
        in u6_grid_frames.py), cap='event'. Timing unchanged (#14 appear -60,
        pulse 555, leave 672; #17 appear 2220, no pulse, leave frame_end+45).
Both specs are passed because the kit keys ONE shared object set and clears its
animation: baking either alone would wipe the other. The dashed-axis exit keys
are NOT touched again. Probes measure grid max/edge (measurement only); PASS
gates on the world-spec asserts, untouched non-grid curves, and grid presence.
Edge-band values are logged as a framing flag, never fixed by shrinking.

Fast bake (J39): fast=True, progress every 50 frames. Timeout from measured rate:
  frames_est = state_change_frames(#14)+state_change_frames(#17), x1.6 allowance for
  camera/label motion breaking holds, s/frame 2.11 measured (J42), bake_timeout x1.5.
Env: S_PER_FRAME (2.11), PROBES (1,555,640,2290,2346)
"""
import sys, os, json, math, time
from pathlib import Path

ROOT = Path('/home/hatch/workspace/projects/section-zero-blender')
PREP_DEFAULT = ROOT / 'unit6-ravi-v2' / 'v5-prep'
FRAME_END = 2346

def specs_for_estimate():
    sys.path.insert(0, str(ROOT / 'kit'))
    import origin_grid as og
    dummy_o, dummy_ax = (0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    s14 = og.Spec(dummy_o, dummy_ax, 1., appear=-60, pulse_word=555, leave=672, z_axis=False, name='U6 14 map')
    s17 = og.Spec(dummy_o, dummy_ax, 1., appear=2220, pulse_word=None, leave=FRAME_END + 45, z_axis=False, name='U6 17 house')
    return og, s14, s17

def estimate():
    og, s14, s17 = specs_for_estimate()
    sc14 = og.state_change_frames(s14, 1, FRAME_END)
    sc17 = og.state_change_frames(s17, 1, FRAME_END)
    frames_est = math.ceil((sc14 + sc17) * 1.6)          # camera/label motion breaks holds
    s_per = float(os.environ.get('S_PER_FRAME', 2.11))    # measured J42: 2.11 s/computed frame
    timeout = og.bake_timeout(frames_est, s_per, 1.5) + 180   # + save/probes
    print('state_change_frames #14=%d #17=%d frames_est=%d s_per_frame=%.2f' % (sc14, sc17, frames_est, s_per), file=sys.stderr)
    print(int(timeout))
    return timeout

if '--estimate' in sys.argv:
    estimate(); sys.exit(0)

# ---------------------------------------------------------------- Blender path (J40 only)
sys.path.insert(0, str(ROOT / 'origin-grid' / 'prep'))
sys.path.insert(0, str(PREP_DEFAULT))
import bpy
import numpy as np
from mathutils import Vector
import grid_prep as gp
import u6_grid_frames as gf
og = gp.og
t0 = time.time()
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); PREP = Path(argv[1]) if len(argv) > 1 else PREP_DEFAULT
PREP.mkdir(parents=True, exist_ok=True)
assert OUT.resolve() != Path(bpy.data.filepath).resolve(), 'OUT must differ from input; promote only on PASS'
sc = bpy.context.scene
assert (sc.frame_start, sc.frame_end) == (1, FRAME_END), (sc.frame_start, sc.frame_end)
PROBES = [int(x) for x in os.environ.get('PROBES', '1,555,640,2290,2346').split(',')]
log = dict(input=bpy.data.filepath, out=str(OUT), frames=(sc.frame_start, sc.frame_end),
           timeout_s=estimate())
words = json.load(open(ROOT / 'origin-grid' / 'timing' / 'words-u6.json'))
WORDS = [(w['f0'], w['f1']) for w in words]
def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8

# ---- world-fixed specs (u6_grid_frames; origin/axes/L asserts inside) ----------------------
# ---- J65 edit 1: home pins at fixed world size (before frame17 reads them) ------------------
log['home_pins'] = gf.fix_home_pins(sc, ctr)
print('HOME PINS', json.dumps({k: v for k, v in log['home_pins'].items() if k != 'per_pin'}), flush=True)
origin14, axes14, L14, log['frame14'] = gf.frame14()
origin17, axes17, L17, log['frame17'] = gf.frame17(sc, ctr)
print('FRAME14 origin', list(origin14), 'L', L14,
      'diff_vs_u5', log['frame14']['origin_diff_vs_u5'],
      'axis_deg_vs_u5', log['frame14']['axis_deg_vs_u5'], flush=True)
print('FRAME17 origin', list(origin17), 'L', L17, 'floor', gf.GRID_FLOOR, flush=True)
# ---- J65 edit 2: dashed scene axes re-laid as world rods through #14's O along its axes ------
# (the build.py screen strokes in front of the lens are gone). Asserts inside relay_axes.
log['axes_world'] = gf.relay_axes(sc, origin14, axes14, L14)
print('AXES WORLD', json.dumps(log['axes_world']), flush=True)
# Signature AFTER the axis relay: the gate below proves the grid bake touches nothing else.
sig0 = gp.key_signature(); log['counts_before'] = gp.counts()
s14 = og.Spec(origin14, axes14, L14, appear=-60, pulse_word=555, leave=672, z_axis=False,
              quiet=[(358, 428)], words=WORDS, name='U6 14 map', role='local', cap='event')
s17 = og.Spec(origin17, axes17, L17, appear=2220, pulse_word=None,
              leave=sc.frame_end + 45, z_axis=False, words=WORDS,
              name='U6 17 house', role='local', cap='event')
gf.check_spec(s14, origin14, axes14, L14); gf.check_spec(s17, origin17, axes17, L17)
log['cap'] = dict(floor=gf.GRID_FLOOR, rule='one fixed world constant, both events (J57c)')
log['specs'] = [dict(name=s.name, appear=s.appear, full_at=s.full_at, exit0=s.exit0,
                     leave=s.leave, L=s.L) for s in (s14, s17)]

# ---- bake (fast; progress lines are the rate evidence) -------------------------------------
LABELS = tuple(p for p in og.LABEL_PATTERNS if 'drum' not in p.lower()) + ('housing',)
rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)
rep = []
print('BAKE START', round(time.time() - t0, 1), 'timeout_s', log['timeout_s'], flush=True)
og.bake_objects(sc, [s14, s17], rects=rects, shaft_floor=gf.floor_fn, report=rep,
                fast=True, progress_every=50, rect_cache=True)  # K1p PASS 16:02: 3.23x, diff 0.0
log['bake_report'] = rep
sig1 = gp.key_signature()
log['existing_curves_key_times_changed'] = len([k for k in sig0 if sig1.get(k) != sig0[k]])
log['counts_after'] = gp.counts()
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, copy=False)
log['saved'] = str(OUT); log['size_bytes'] = OUT.stat().st_size
print('SAVED', OUT, log['size_bytes'], round(time.time() - t0, 1), flush=True)

# ---- probes: measurement only (edge = framing flag, never a shrink) ------------------------
shots = gp.Shots(sc); G = gp.grid_objs(); probes = {}
for f in PROBES:
    gp.set_hidden(G, True); base = gp.lum(shots.img(f))
    gp.set_hidden(G, False); img = shots.img(f, PREP / ('probe17-f%04d.png' % f)); full = gp.lum(img)
    d = np.clip(full - base, 0, None) * 255. if full.max() <= 1.01 else np.clip(full - base, 0, None)
    band = np.concatenate([d[:3].ravel(), d[-3:].ravel(), d[:, :3].ravel(), d[:, -3:].ravel()])
    probes[f] = dict(grid_max=float(d.max()),
                     grid_p99=float(np.percentile(d[d > 1], 99)) if (d > 1).any() else 0.,
                     lit_px_over2=int((d > 2).sum()), edge_band_max=float(band.max()))
    print('PROBE', f, probes[f], flush=True)
shots.close()
log['probes'] = probes; log['secs'] = round(time.time() - t0, 1)
log['edge_flag'] = {str(f): probes[f]['edge_band_max'] for f in probes}
log['edge_note'] = ('edge_band_max > 3 is a framing decision for Hadi/Ravi, '
                    'never fixed by shrinking a grid (FIX-SPEC 5)')
checks = {
    'frame14_vs_u5': (log['frame14']['origin_diff_vs_u5'] <= 1e-4
                      and max(log['frame14']['axis_deg_vs_u5']) <= 0.1),
    'axes_90_pm_0.1': all(abs(a - 90.) <= 0.1
                          for a in log['frame14']['pairwise_deg'] + log['frame17']['pairwise_deg']),
    'existing_curves_untouched': log['existing_curves_key_times_changed'] == 0,
    'axes_world_rods': log['axes_world']['rods'] == 60 and log['axes_world']['worst_centre_err'] <= 1e-6,
    'grid_present': all(probes[f]['lit_px_over2'] > 0 and probes[f]['grid_max'] > 0
                        for f in (1, 555, 2290, 2346) if f in probes),
}
log['checks'] = checks; log['pass'] = all(checks.values())
log['verdict'] = 'REBAKE17 PASS' if log['pass'] else 'REBAKE17 FAIL'
(PREP / 'rebake17-log.json').write_text(json.dumps(log, indent=1, default=str))
print(log['verdict'], json.dumps(checks), 'probes', json.dumps(probes),
      'edge_flag', json.dumps(log['edge_flag']), 'secs', log['secs'], flush=True)
if not log['pass']:
    print('Do NOT promote OUT. Fix the failed check above; never shrink a grid for edge clearance.', flush=True)
    sys.exit(1)
