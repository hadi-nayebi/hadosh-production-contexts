"""J42: real-Blender equivalence check of kit fast bake (og.bake_objects fast=True).

Opens a COPY of Unit 6 v5 (old-code bake of specs s14+s17), snapshots every grid object's
evaluated location/quaternion/scale/color at sampled frames, removes the grid, re-bakes the
identical specs with fast=True, snapshots again, compares. Never saves the scene.

  blender -b j42-u6v5-copy.blend -t 2 -P j42_check.py
"""
import sys, json, time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path('/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0, str(ROOT / 'kit'))
import origin_grid as og

t0 = time.time()
sc = bpy.context.scene
log = json.load(open(ROOT / 'unit6-ravi-v2/v5-prep/bake-u6v5-log.json'))
f14, f17 = log['frame14'], log['frame17']
words = json.load(open(ROOT / 'origin-grid/timing/words-u6.json'))
WORDS = [(w['f0'], w['f1']) for w in words]

FRAMES = sorted(set([1, 2, 100, 358, 428, 500, 530, 545, 673, 700, 1500, 2219, 2220, 2230, 2256, 2290, 2345, 2346]
                    + list(range(540, 676, 3))))

def grid_objs():
    return sorted([o for o in bpy.data.objects if o.name.startswith('Origin grid')], key=lambda o: o.name)

def snapshot(objs):
    """{frame: float32 array (n,14) loc3 quat4 scale3 color4} evaluated."""
    out = {}
    for f in FRAMES:
        sc.frame_set(f)
        arr = np.empty((len(objs), 14), dtype='f8')
        for i, o in enumerate(objs):
            arr[i, 0:3] = o.location
            arr[i, 3:7] = o.rotation_quaternion
            arr[i, 7:10] = o.scale
            arr[i, 10:14] = o.color
        out[f] = arr
    return out

objs = grid_objs()
names = [o.name for o in objs]
print('J42 grid objects', len(objs), 'frames', len(FRAMES), flush=True)
old = snapshot(objs)
print('J42 old snapshot done %.0fs' % (time.time() - t0), flush=True)

# remove grid, rebuild identical specs (copied from bake_u6v5.py)
for o in objs:
    bpy.data.objects.remove(o, do_unlink=True)
c = bpy.data.collections.get('Origin grid')
if c:
    bpy.data.collections.remove(c)

def ctr(o):
    return sum((o.matrix_world @ Vector(cc) for cc in o.bound_box), Vector()) / 8

def house_floor():
    cf = og._cam_frame(sc.camera, sc); vals = []
    for o in sc.objects:
        if not (o.name.startswith('House ') and o.name.endswith('• shaft')) or o.type != 'MESH':
            continue
        if o.hide_render or o.color[3] < .05 or o.matrix_world.to_scale().length < 1e-9:
            continue
        p = og._project(ctr(o), cf)
        if p and 0 <= p[0] <= 1280 and 0 <= p[1] <= 720:
            vals.append(og.lum(o.color[:3]) * o.color[3])
    return min(vals) if vals else .25

F14 = log['cap14']['used']
def floor_fn(f):
    return F14 if f < 1500 else house_floor()

s14 = og.Spec(Vector(f14['origin']), tuple(Vector(v) for v in (f14['ax'], f14['ay'], f14['az'])), f14['L'],
              appear=-60, pulse_word=555, leave=672, z_axis=False,
              quiet=[(358, 428)], words=WORDS, name='U6 14 map', role='local', cap='frame')
s17 = og.Spec(Vector(f17['origin']), tuple(Vector(v) for v in (f17['ax'], f17['ay'], f17['az'])), f17['L'],
              appear=2220, pulse_word=None, leave=sc.frame_end + 45, z_axis=False,
              words=WORDS, name='U6 17 house', role='local', cap='event')

LABELS = tuple(p for p in og.LABEL_PATTERNS if 'drum' not in p.lower()) + ('housing',)
rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)
rep = []
tb = time.time()
og.bake_objects(sc, [s14, s17], rects=rects, shaft_floor=floor_fn, report=rep, fast=True)
bake_s = time.time() - tb
print('J42 fast bake %.0fs' % bake_s, json.dumps(rep, default=str), flush=True)

objs2 = grid_objs()
names2 = [o.name for o in objs2]
assert names2 == names, ('object set differs', len(names), len(names2),
                          [n for n in names if n not in set(names2)][:5],
                          [n for n in names2 if n not in set(names)][:5])
new = snapshot(objs2)
print('J42 new snapshot done %.0fs' % (time.time() - t0), flush=True)

# compare. Visible = alpha > 0.001 in either bake and scale not collapsed (either).
# Line segs: local scale is (1,1,1); parent carries scale. Seg visibility = its color alpha.
res = dict(objects=len(names), frames=FRAMES, bake_s=round(bake_s, 1), report=rep)
worst = []
maxdiff = np.zeros(14); maxdiff_vis = np.zeros(14)
n_vis_cells = 0; n_over = dict(color=0, transform=0)
for f in FRAMES:
    a, b = old[f], new[f]
    # quaternion sign: align b to a
    dot = np.sum(a[:, 3:7] * b[:, 3:7], axis=1)
    b = b.copy(); b[dot < 0, 3:7] *= -1
    d = np.abs(a - b)
    vis = ((a[:, 13] > 0.001) | (b[:, 13] > 0.001)) & ((np.abs(a[:, 7]) > 1e-6) | (np.abs(b[:, 7]) > 1e-6))
    # lineparents have alpha 1 constant; their visibility follows scale only (already in vis via alpha=1)
    n_vis_cells += int(vis.sum())
    maxdiff = np.maximum(maxdiff, d.max(axis=0))
    if vis.any():
        maxdiff_vis = np.maximum(maxdiff_vis, d[vis].max(axis=0))
        n_over['color'] += int((d[vis][:, 10:14] > 0.25 / 255).sum())
        n_over['transform'] += int((d[vis][:, 0:10] > 1e-4).sum())
        # worst visible color diffs
        cd = d[:, 10:14].max(axis=1); cd[~vis] = 0
        i = int(np.argmax(cd))
        worst.append((float(cd[i]), f, names[i], a[i, 10:14].tolist(), b[i, 10:14].tolist()))
worst.sort(reverse=True)
res['maxdiff_all'] = maxdiff.tolist()
res['maxdiff_visible'] = maxdiff_vis.tolist()
res['visible_object_frames'] = n_vis_cells
res['cells_over_tol_visible'] = n_over
res['worst_color'] = worst[:5]
res['total_s'] = round(time.time() - t0, 1)
Path(__file__).with_name('j42-result.json').write_text(json.dumps(res, indent=1, default=str))
print('J42 RESULT', json.dumps(res, default=str)[:3000], flush=True)
