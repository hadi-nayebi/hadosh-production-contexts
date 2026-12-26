"""K1: real-Blender equivalence + speed check of og.bake_objects(fast=True, rect_cache=True).

Opens a COPY of Unit 6 v5 (pre-rebake17 state), limits the scene to a 64-frame window where the
U6 #14 grid changes every frame (pulse ring f551-605), bakes the same J42 specs twice in one session
(rect_cache off, then on), snapshots every grid object's location/quaternion/scale/color on all 64
frames after each bake, and compares. Never saves the scene. Writes k1-result.json.

  cp <v5-prep>/Direction-06-Ravi-v5.pre-rebake17.blend /tmp/k1-u6v5-copy.blend
  blender -b /tmp/k1-u6v5-copy.blend -t 2 -P k1_check.py
PASS = transforms identical (max diff 0) and colour max diff 0 on every visible object-frame.
"""
import sys, json, time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path('/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0, str(ROOT / 'kit'))
import origin_grid as og

F0, F1 = 540, 603                     # 64 frames, U6 #14 pulse: computed every frame
t0 = time.time()
sc = bpy.context.scene
sc.frame_start, sc.frame_end = F0, F1
log = json.load(open(ROOT / 'unit6-ravi-v2/v5-prep/bake-u6v5-log.json'))
f14, f17 = log['frame14'], log['frame17']
words = json.load(open(ROOT / 'origin-grid/timing/words-u6.json'))
WORDS = [(w['f0'], w['f1']) for w in words]
FRAMES = list(range(F0, F1 + 1))

def grid_objs():
    return sorted([o for o in bpy.data.objects if o.name.startswith('Origin grid')], key=lambda o: o.name)

def remove_grid():
    for o in grid_objs():
        bpy.data.objects.remove(o, do_unlink=True)
    c = bpy.data.collections.get('Origin grid')
    if c: bpy.data.collections.remove(c)

def snapshot(objs):
    out = {}
    for f in FRAMES:
        sc.frame_set(f)
        arr = np.empty((len(objs), 14), dtype='f8')
        for i, o in enumerate(objs):
            arr[i, 0:3] = o.location; arr[i, 3:7] = o.rotation_quaternion
            arr[i, 7:10] = o.scale; arr[i, 10:14] = o.color
        out[f] = arr
    return out

def ctr(o):
    return sum((o.matrix_world @ Vector(cc) for cc in o.bound_box), Vector()) / 8

def house_floor():
    cf = og._cam_frame(sc.camera, sc); vals = []
    for o in sc.objects:
        if not (o.name.startswith('House ') and o.name.endswith('• shaft')) or o.type != 'MESH': continue
        if o.hide_render or o.color[3] < .05 or o.matrix_world.to_scale().length < 1e-9: continue
        p = og._project(ctr(o), cf)
        if p and 0 <= p[0] <= 1280 and 0 <= p[1] <= 720:
            vals.append(og.lum(o.color[:3]) * o.color[3])
    return min(vals) if vals else .25

F14 = log['cap14']['used']
def floor_fn(f):
    return F14 if f < 1500 else house_floor()

def specs():
    s14 = og.Spec(Vector(f14['origin']), tuple(Vector(v) for v in (f14['ax'], f14['ay'], f14['az'])), f14['L'],
                  appear=-60, pulse_word=555, leave=672, z_axis=False,
                  quiet=[(358, 428)], words=WORDS, name='U6 14 map', role='local', cap='frame')
    s17 = og.Spec(Vector(f17['origin']), tuple(Vector(v) for v in (f17['ax'], f17['ay'], f17['az'])), f17['L'],
                  appear=2220, pulse_word=None, leave=2346 + 45, z_axis=False,
                  words=WORDS, name='U6 17 house', role='local', cap='event')
    return [s14, s17]

LABELS = tuple(p for p in og.LABEL_PATTERNS if 'drum' not in p.lower()) + ('housing',)

def bake(cache):
    remove_grid()
    if cache:     # same custom label patterns, now through the once-built index (+ per-frame memo inside)
        rects, _, _ = og.indexed_rect_fns(sc, label_patterns=LABELS)
    else:
        rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)
    rep = []; tb = time.time()
    og.bake_objects(sc, specs(), rects=rects, shaft_floor=floor_fn, report=rep, fast=True, progress_every=16, rect_cache=cache)
    s = time.time() - tb
    objs = grid_objs()
    print('K1 bake cache=%s %.1fs objects %d' % (cache, s, len(objs)), flush=True)
    return s, [o.name for o in objs], snapshot(objs), rep

remove_grid()
s_off, n_off, a_off, rep_off = bake(False)
s_on, n_on, a_on, rep_on = bake(True)
assert n_off == n_on, 'object sets differ'
maxd = np.zeros(14); vis_cells = 0
for f in FRAMES:
    a, b = a_off[f], a_on[f].copy()
    dot = np.sum(a[:, 3:7] * b[:, 3:7], axis=1); b[dot < 0, 3:7] *= -1
    vis = (a[:, 13] > 0.001) | (b[:, 13] > 0.001)
    vis_cells += int(vis.sum())
    maxd = np.maximum(maxd, np.abs(a - b).max(axis=0))
res = dict(frames=[F0, F1], objects=len(n_off), bake_s_cache_off=round(s_off, 1), bake_s_cache_on=round(s_on, 1),
           speedup=round(s_off / max(s_on, 1e-6), 3), maxdiff_all=maxd.tolist(), visible_object_frames=vis_cells,
           rect_timing_off=rep_off[-1].get('rect_timing'), rect_timing_on=rep_on[-1].get('rect_timing'),
           computed_off=[(r['name'], r['frames_computed'], r['frames_held']) for r in rep_off],
           computed_on=[(r['name'], r['frames_computed'], r['frames_held']) for r in rep_on],
           total_s=round(time.time() - t0, 1))
res['pass'] = bool(maxd.max() == 0.0)
Path(__file__).with_name('k1-result.json').write_text(json.dumps(res, indent=1, default=str))
print('K1 RESULT', 'PASS' if res['pass'] else 'FAIL', json.dumps(res, default=str)[:2500], flush=True)
