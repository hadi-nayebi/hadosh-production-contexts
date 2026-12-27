"""Bake the Unit 6 local-origin grid event D2 into the OPEN scene.

  blender -b <in.blend> -P bake_u6.py -- <out.blend> <proofdir|-> [--real]

Prep: in = origin-grid/prep/u6/u6-grid-scratch.blend. Real (after Hadi's yes):
in = unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v3b.blend, out = Direction-06-Ravi-v4.blend.
Unit 6 stays 2,346 frames, audio untouched. The three scene axes' fade-out is stretched (alpha values
only, key times unchanged) so no axis vanishes before the grid has left.
"""
import sys, json, statistics
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector
import grid_prep as gp
og = gp.og

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); PROOF = None if argv[1] == '-' else Path(argv[1]); REAL = '--real' in argv
sc = bpy.context.scene
APPEAR, WORD, LEAVE = 505, 543, 594     # word "dimensions" f543 (v2 mix); ring 539-593, so leave 594
log = dict(file=bpy.data.filepath, frames=(sc.frame_start, sc.frame_end),
           markers=[(m.name, m.frame) for m in sc.timeline_markers])
def audio():
    se = sc.sequence_editor
    return sorted((s.name, s.frame_start, s.frame_final_duration) for s in se.sequences) if se else []
log['audio_before'] = audio()
sig0 = gp.key_signature(); log['counts_before'] = gp.counts()

def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
sc.frame_set(547)
lines = []
for j in range(3):
    pts = [ctr(sc.objects['Axis %d %d' % (j, i)]) for i in range(-10, 10)]
    lines.append((pts[0], (pts[-1] - pts[0]).normalized()))
# origin = closest point between axis 0 and axis 1 lines
(p0, d0), (p1, d1) = lines[0], lines[1]
w = p0 - p1; b = d0.dot(d1); den = 1 - b * b
t0 = (b * d1.dot(w) - d0.dot(w)) / den; t1 = (d1.dot(w) - b * d0.dot(w)) / den
origin = ((p0 + d0 * t0) + (p1 + d1 * t1)) / 2
ax, ay = d0, d1
az = ax.cross(ay).normalized()
cf = og._cam_frame(sc.camera, sc)
op = og._project(origin, cf)
pins = [o for o in sc.objects if o.name.startswith('Pin |') and o.color[3] > .05]
dists = []
for o in pins:
    p = og._project(ctr(o), cf)
    if p: dists.append(((p[0] - op[0]) ** 2 + (p[1] - op[1]) ** 2) ** .5)
med_px = statistics.median(dists)
depth = op[2]; L = med_px * depth / cf[4]
# sit behind the star: move along the camera ray (screen position/size unchanged, L scaled with depth)
cam = sc.camera.matrix_world.translation
origin = cam + (origin - cam) * 1.12; L *= 1.12
log['frame'] = dict(origin=[round(v, 4) for v in origin], ax=[round(v, 3) for v in ax], ay=[round(v, 3) for v in ay],
                    median_pin_px=round(med_px, 1), L=L, origin_screen=[round(op[0], 1), round(op[1], 1)])
spec = og.Spec(origin, (ax, ay, az), L, appear=APPEAR, pulse_word=WORD, leave=LEAVE,
               z_axis=False, quiet=[(358, 428)], name='U6 D2')
log['spec'] = dict(appear=APPEAR, word=WORD, peak=spec.peak, ring=(spec.ring0, spec.ring1), exit0=spec.exit0, leave=LEAVE)

shots = gp.Shots(sc) if PROOF else None
if PROOF:
    PROOF.mkdir(parents=True, exist_ok=True)
    shots.img(spec.peak, PROOF / ('u6-D2-before-f%04d.png' % spec.peak)); shots.close()

# stretch axis fade-outs that end before the grid leaves (values only; key times untouched)
changed = []
for j in range(3):
    for i in range(-10, 10):
        o = sc.objects['Axis %d %d' % (j, i)]
        act = o.animation_data.action if o.animation_data else None
        if not act: continue
        for fc in act.fcurves:
            if fc.data_path != 'color' or fc.array_index != 3: continue
            end = next((p.co[0] for p in fc.keyframe_points if p.co[0] > 565 and p.co[1] <= .001), None)
            if end is None or end >= LEAVE: continue
            for p in fc.keyframe_points:
                if p.co[0] > 565:
                    src = 565 + (p.co[0] - 565) * (end - 565) / (LEAVE - 565)
                    p.co[1] = fc.evaluate(src)
            fc.update(); changed.append((o.name, round(end)))
log['axis_fades_stretched'] = changed

LABELS = tuple(p for p in og.LABEL_PATTERNS if 'drum' not in p.lower()) + ('housing',)
rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)
rep = []
og.bake_objects(sc, [spec], rects=rects, shaft_floor=lambda f: gp.onscreen_floor(sc), report=rep)
log['bake_report'] = rep
sig1 = gp.key_signature()
log['existing_curves'] = len(sig0)
log['existing_curves_key_times_changed'] = [list(k) for k in sig0 if sig1.get(k) != sig0[k]]
log['counts_after'] = gp.counts(); log['audio_after'] = audio()
log['frames_after'] = (sc.frame_start, sc.frame_end)

if PROOF:
    shots = gp.Shots(sc)
    shots.img(spec.peak, PROOF / ('u6-D2-after-f%04d.png' % spec.peak))
    sc.frame_set(spec.peak); cf = og._cam_frame(sc.camera, sc)
    hl = gp.heads_and_labels(shots, spec.peak, rects(spec.peak, cf))
    fade = gp.measure_fade(shots, spec, spec.peak, ('Px', 'Py', 'x-1', 'x+1', 'y-1', 'y+1', 'x-3', 'x+3', 'y-5', 'y+5'))
    bd = gp.boundary_check(shots, spec, spec.peak)
    log['event'] = dict(heads_labels=hl, fade=fade, boundary=bd, crop_centre=gp.line_end_point(sc, spec, spec.peak))
    print('EVENT U6 D2 peak', spec.peak, 'fade worst step', fade['worst_step'], 'worst end', fade['worst_end'], 'pass', fade['pass_'],
          'heads changed px', hl['head_px_changed'], 'label max diff', hl['label_max_diff'],
          'peak contrast', fade['peak_contrast'], 'boundary max', bd['max'], 'frac>3', bd['frac_over_3'])
    shots.close()

if REAL:
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    log['counts_after_purge'] = gp.counts()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, copy=False)
log['saved'] = str(OUT); log['size_bytes'] = OUT.stat().st_size
(OUT.parent / (OUT.stem + '-bake-log.json')).write_text(json.dumps(log, indent=1, default=str))
print('BAKE U6 DONE', json.dumps({k: log[k] for k in ('counts_before', 'counts_after', 'size_bytes', 'frames_after')}),
      'key-time changes', len(log['existing_curves_key_times_changed']), 'axis fades stretched', len(changed))
for r in rep: print('REPORT', r)
