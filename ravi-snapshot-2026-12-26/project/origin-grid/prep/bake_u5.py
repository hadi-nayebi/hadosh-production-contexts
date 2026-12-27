"""Bake the Unit 5 local-origin grid events (A1, A2, B, C) into the OPEN scene.

  blender -b <in.blend> -P bake_u5.py -- <out.blend> <proofdir|-> [--real]

Prep run: in = origin-grid/prep/u5/u5-grid-scratch.blend, proofs written.
Real run (after Hadi's yes): in = unit5-ravi-v2/project/Direction-05-Ravi-v4.blend,
out = Direction-05-Ravi-v5.blend, proofdir '-' (no proofs), --real (purge + compressed save).
"""
import sys, json
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
import grid_prep as gp
import u5geom as g
og = gp.og

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); PROOF = None if argv[1] == '-' else Path(argv[1]); REAL = '--real' in argv
sc = bpy.context.scene
log = dict(file=bpy.data.filepath)
sig0 = gp.key_signature(); c0 = gp.counts(); log['counts_before'] = c0

hearth = sc.objects['Distant | hearth']
def ctr(o):
    from mathutils import Vector
    return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
def fork(f):        # frame already set by the bake loop
    p, d = g.fork_from_hearth(sc.camera.matrix_world.translation, ctr(hearth)); return p

L = g.median_len(g.O)
O = g.W(g.O)
SPECS = [
    og.Spec(O, g.AX, L, appear=303, pulse_word=482, leave=537, z_axis=False, allow_long=True, name='U5 A1'),
    og.Spec(O, g.AX, L, appear=694, pulse_word=713, leave=880, z_axis=False, allow_long=True, quiet=[(772, 833)], name='U5 A2'),
    og.Spec(fork, g.AX, L, appear=1648, pulse_word=1676, leave=1726, name='U5 B'),
    # C: arrows point at the camera, so median on-screen arrow length foreshortens the grid to a
    # ~110x76 px box (67 changed px at 400 px). Scale from the fan instead: L x4.5 -> oval ~500 px wide.
    og.Spec(fork, g.AX, L * 4.5 * .85, appear=2895, pulse_word=2923, leave=2990, name='U5 C'),
]
log['specs'] = [dict(name=s.name, appear=s.appear, word=s.pulse_word, peak=s.peak, ring=(s.ring0, s.ring1), exit0=s.exit0, leave=s.leave, L=s.L) for s in SPECS]
DATUM = [o for o in sc.objects if o.name.startswith('Datum ')]
log['datum_objects'] = len(DATUM)
log['datum_hide_render_animated'] = [o.name for o in DATUM if o.animation_data and o.animation_data.action and any(fc.data_path == 'hide_render' for fc in o.animation_data.action.fcurves)]
LABELS = og.LABEL_PATTERNS + ('Name •',)
rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)

shots = gp.Shots(sc) if PROOF else None
if PROOF:
    PROOF.mkdir(parents=True, exist_ok=True)
    for s in SPECS:      # BEFORE: the scene exactly as it is (old datum grid included)
        shots.img(s.peak, PROOF / ('u5-%s-before-f%04d.png' % (s.name.split()[-1], s.peak)))
    shots.close()

# replace (not stack): the old hard-edged datum grille is switched off for render
for o in DATUM: o.hide_render = True
rep = []
og.bake_objects(sc, SPECS, rects=rects, shaft_floor=lambda f: gp.onscreen_floor(sc), report=rep)
log['bake_report'] = rep

sig1 = gp.key_signature()
changed = [k for k in sig0 if sig1.get(k) != sig0[k]]
log['existing_curves'] = len(sig0); log['existing_curves_key_times_changed'] = [list(k) for k in changed]
c1 = gp.counts(); log['counts_after'] = c1

if PROOF:
    shots = gp.Shots(sc)
    log['events'] = {}
    for s in SPECS:
        tag = s.name.split()[-1]
        shots.img(s.peak, PROOF / ('u5-%s-after-f%04d.png' % (tag, s.peak)))
        sc.frame_set(s.peak); cf = og._cam_frame(sc.camera, sc)
        hl = gp.heads_and_labels(shots, s.peak, rects(s.peak, cf))
        fade = gp.measure_fade(shots, s, s.peak, ('Px', 'Py', 'x-1', 'x+1', 'y-1', 'y+1', 'x-3', 'x+3', 'y-5', 'y+5'))
        bd = gp.boundary_check(shots, s, s.peak)
        log['events'][s.name] = dict(heads_labels=hl, fade=fade, boundary=bd, crop_centre=gp.line_end_point(sc, s, s.peak))
        print('EVENT', s.name, 'peak', s.peak, 'fade worst step', fade['worst_step'], 'worst end', fade['worst_end'], 'pass', fade['pass_'],
              'heads changed px', hl['head_px_changed'], 'label max diff', hl['label_max_diff'], 'peak contrast', fade['peak_contrast'], 'boundary max', bd['max'], 'frac>3', bd['frac_over_3'])
    # Unit 5 end hold must stay pixel-unchanged
    import numpy as np
    G = gp.grid_objs()
    hold = {}
    for f in (2995, 3045, 3095):
        gp.set_hidden(G, False); a = shots.img(f); gp.set_hidden(G, True); b = shots.img(f); gp.set_hidden(G, False)
        hold[f] = float(np.abs(a - b).max())
    log['end_hold_max_diff'] = hold
    shots.close()

if REAL:
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    log['counts_after_purge'] = gp.counts()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, copy=False)
log['saved'] = str(OUT); log['size_bytes'] = OUT.stat().st_size
(OUT.parent / (OUT.stem + '-bake-log.json')).write_text(json.dumps(log, indent=1, default=str))
print('BAKE U5 DONE', json.dumps({k: log[k] for k in ('counts_before', 'counts_after', 'size_bytes')}), 'key-time changes', len(changed))
for r in rep: print('REPORT', r)
