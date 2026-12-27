"""Unit 5 v5 -> v5b: (1) shrink grid event B so it dissolves inside the frame, (2) lower the five
photo-02 underlines 4 px (restore ~4 px gap under the new B040 cards). Review: unit5-ravi-v2/review-v5/REVIEW.md.

  blender -b Direction-05-Ravi-v5.blend -P v5b_fix.py -- <out.blend> <log.json> [--dry]

Method for B (equivalent to a full rebake of B at the new scale, without re-baking A1/A2/C):
  * scale k chosen by computing B's on-screen extent at every frame f1648-1726 (pure projection math).
  * kit bake_objects runs for spec B alone with _bake_rows captured (same code path, masks, caps).
  * every grid fcurve: pin its exact value at f1646 and f1728, delete keys strictly inside, write the
    captured B rows (with the kit's zero rows at f1647/f1727 and the kit's simplification) inside.
    Frames <=1646 and >=1728 therefore render exactly as v5 (checked by evaluation below).
"""
import sys, json, math, time
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
import numpy as np
from mathutils import Vector
import grid_prep as gp
import u5geom as g
og = gp.og

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); LOG = Path(argv[1]); DRY = '--dry' in argv
sc = bpy.context.scene
W, H = 1280, 720
A0, X0 = 1648, 1726
LO, HI = A0 - 2, X0 + 2            # pins (1646, 1728); window strictly inside
log = dict(file=bpy.data.filepath, t0=time.strftime('%H:%M:%S'))
t_start = time.time()

hearth = sc.objects['Distant | hearth']
def ctr(o):
    return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
def fork(f):
    p, d = g.fork_from_hearth(sc.camera.matrix_world.translation, ctr(hearth)); return p
L = g.median_len(g.O)
mk = lambda k: og.Spec(fork, g.AX, L * k, appear=A0, pulse_word=1676, leave=X0, name='U5 B')

sig0 = gp.key_signature()

# ------------------------------------------------------------------ 1. B extent search
frames = []
for f in range(A0, X0 + 1):
    sc.frame_set(f)
    cf = og._cam_frame(sc.camera, sc)
    sp = mk(1.)
    origin, (ax, ay, az) = sp.at(f)
    origin = Vector(origin); ax, ay, az = (Vector(v).normalized() for v in (ax, ay, az))
    frames.append((f, cf, origin, ax, ay, az, gp.onscreen_floor(sc)))

def outside(p, m):
    return p is None or p[0] < m or p[0] > W - m or p[1] < m or p[1] > H - m

def extent_report(k):
    sp = mk(k); Lk = L * k
    worst_line = 0.; worst_ring = 0.; ring_out = 0; minmarg = 1e9
    for f, cf, origin, ax, ay, az, floor in frames:
        st = og.state(f, sp)
        for lid, along, off, kk, n, principal in og.LINES:
            ln = st['lines'][lid]
            d, side = (ax, ay) if along == 'x' else (ay, ax)
            base = origin + side * (off * Lk)
            a = og.capped(ln['rgb'], ln['alpha'], og.CAP_PRINCIPAL if principal else og.CAP_LINE, floor)
            lum = og.lum(ln['rgb'])
            for i, (lo, hi) in enumerate(og.segment_bounds(along, off)):
                v = a * og.seg_fade(along, off, i) * lum * 255
                if v <= 0: continue
                pa = og._project(base + d * (lo * Lk * ln['grow']), cf); pb = og._project(base + d * (hi * Lk * ln['grow']), cf)
                for p in (pa, pb):
                    if p: minmarg = min(minmarg, p[0], W - p[0], p[1], H - p[1]) if v > 1 else minmarg
                if outside(pa, 4) or outside(pb, 4): worst_line = max(worst_line, v)
        rg = st['ring']
        if rg and rg['radius'] > 0 and rg['alpha'] > 0:
            R = rg['radius'] * Lk
            for i in range(og.RING_PIECES):
                t = 2 * math.pi * i / og.RING_PIECES
                p = og._project(origin + (ax * math.cos(t) + ay * math.sin(t)) * R, cf)
                v = og.capped(rg['rgb'], rg['alpha'], og.CAP_RING, floor) * og.lum(rg['rgb']) * 255
                if outside(p, 8): ring_out += 1; worst_ring = max(worst_ring, v)
        zz = st['z']
        if zz is not None:
            for sign, j, lo, hi, w in og.z_dashes(zz['grow']):
                if hi <= lo: continue
                v = og.capped(zz['rgb'], zz['alpha'] * w, og.CAP_Z, floor) * og.lum(zz['rgb']) * 255
                if v <= 0: continue
                for s in (lo, hi):
                    if outside(og._project(origin + az * (sign * s * Lk), cf), 4): worst_line = max(worst_line, v)
    return dict(k=k, worst_line_outside=round(worst_line, 3), ring_pieces_outside=ring_out,
                worst_ring_outside=round(worst_ring, 3), min_margin_bright_px=round(minmarg, 1))

import os
search = []
KS = [float(os.environ['V5B_K'])] if os.environ.get('V5B_K') else [1.0] + [round(1 - .025 * i, 3) for i in range(1, 25)]
for k in KS:
    r = extent_report(k); search.append(r); print('EXTENT', json.dumps(r), flush=True)
# pass: no line piece brighter than 1/255 within 4 px of the frame edge; ring fully >= 8 px inside
ok = [r for r in search if r['worst_line_outside'] < 1.0 and r['ring_pieces_outside'] == 0]
if not ok: raise SystemExit('NO SCALE PASSES')
K = max(r['k'] for r in ok)
if os.environ.get('V5B_K'): log['search_note'] = 'k from first run search (v5b-fix-search1.log): 0.45 -> 1.16/255 at edge FAIL, 0.425 PASS'
log['search'] = search; log['k'] = K
print('CHOSEN k', K, 'B L', L * K, '(v5 L', L, ')')

# ------------------------------------------------------------------ 2. capture B rows at k
cap = []
real_bake_rows = og._bake_rows
og._bake_rows = lambda o, rows, end, props=('location', 'rotation_quaternion', 'scale', 'color'), tol=0.: cap.append((o, rows, props, tol))
LABELS = og.LABEL_PATTERNS + ('Name •',)
rep = []
og.bake_objects(sc, [mk(K)], rects=lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS),
                shaft_floor=lambda f: gp.onscreen_floor(sc), report=rep)
og._bake_rows = real_bake_rows
log['bake_report'] = rep; print('REPORT', rep)

# ------------------------------------------------------------------ 3. splice into existing fcurves
PROPS = {'location': (1, 3), 'rotation_quaternion': (4, 4), 'scale': (8, 3), 'color': (11, 4)}
def kit_arr(rows):
    """Exactly _bake_rows' row handling (zero rows before/after each run of frames), restricted to B."""
    arr = np.asarray(rows, dtype='f8'); arr = arr[np.argsort(arr[:, 0], kind='stable')]
    assert arr[0, 0] >= A0 and arr[-1, 0] <= X0
    extra = []
    def zero(row, fr):
        x = row.copy(); x[0] = fr; x[8:11] = 1e-9; x[14] = 0; extra.append(x)
    zero(arr[0], arr[0, 0] - 1)
    for i in np.where(np.diff(arr[:, 0]) > 1)[0]:
        zero(arr[i], arr[i, 0] + 1)
        if arr[i + 1, 0] > arr[i, 0] + 2: zero(arr[i + 1], arr[i + 1, 0] - 1)
    zero(arr[-1], arr[-1, 0] + 1)
    arr = np.vstack([arr, extra]); arr = arr[np.argsort(arr[:, 0], kind='stable')]
    for i in range(1, len(arr)):
        if np.dot(arr[i, 4:8], arr[i - 1, 4:8]) < 0: arr[i, 4:8] *= -1
    return arr

grid_objs = [o for o in bpy.data.objects if o.name.startswith('Origin grid')]
# evaluation snapshot of every grid channel outside the window (for proof), frames sampled densely
check_frames = list(range(1, LO + 1, 3)) + [LO - 1, LO, HI, HI + 1] + list(range(HI, sc.frame_end + 1, 3))
def snapshot():
    snap = {}
    for o in grid_objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in ad.action.fcurves:
            snap[(o.name, fc.data_path, fc.array_index)] = np.array([fc.evaluate(f) for f in check_frames])
    return snap
snap0 = snapshot()
n_written = 0; n_created = 0; n_cleared = 0
for o, rows, props, tol in cap:
    ad = o.animation_data_create()
    act = ad.action
    if act is None:
        act = bpy.data.actions.new(o.name); ad.action = act
    arr = kit_arr(rows) if rows else None
    for prop in props:
        j, count = PROPS[prop]
        for i in range(count):
            fc = act.fcurves.find(prop, index=i)
            if fc is None:
                newcol = None if arr is None else arr[:, j + i]
                if newcol is None or np.ptp(np.r_[newcol, getattr(o, prop)[i]]) < 1e-12: continue
                const = float(getattr(o, prop)[i])
                fc = act.fcurves.new(prop, index=i, action_group=prop); n_created += 1
                fc.keyframe_points.add(1); fc.keyframe_points[0].co = (1, const); fc.keyframe_points[0].interpolation = 'LINEAR'
            pins = [(LO, fc.evaluate(LO)), (HI, fc.evaluate(HI))]
            kp = fc.keyframe_points
            co = np.empty(len(kp) * 2, 'f4'); kp.foreach_get('co', co); co = co.reshape(-1, 2)
            keep = co[(co[:, 0] < LO) | (co[:, 0] > HI)]
            if arr is not None:
                col = arr[:, j + i]
                m = np.ones(len(col), bool)
                if len(col) > 2:
                    same = np.abs(np.diff(col)) < 1e-12; m[1:-1] = ~(same[1:] & same[:-1])
                    if tol > 0: m = og._simplify(arr[:, 0], col, tol)
                new = np.column_stack([arr[m, 0], col[m]])
                n_written += 1
            else:
                new = np.zeros((0, 2)); n_cleared += 1
            allk = np.vstack([keep, np.array(pins, 'f8'), new]).astype('f4')
            allk = allk[np.argsort(allk[:, 0], kind='stable')]
            act.fcurves.remove(fc)
            fc = act.fcurves.new(prop, index=i, action_group=prop)
            fc.keyframe_points.add(len(allk)); fc.keyframe_points.foreach_set('co', allk.ravel())
            fc.keyframe_points.foreach_set('interpolation', np.ones(len(allk), dtype=np.int32))
            fc.update()
log['splice'] = dict(objects=len(cap), channels_written=n_written, channels_created=n_created, channels_cleared=n_cleared)
print('SPLICE', log['splice'])

# ------------------------------------------------------------------ 4. proofs
snap1 = snapshot()
maxd = 0.; missing = [k for k in snap0 if k not in snap1]
for k_, v in snap0.items():
    if k_ in snap1: maxd = max(maxd, float(np.abs(snap1[k_] - v).max()))
newch = [k_ for k_ in snap1 if k_ not in snap0]
newch_dev = 0.
for k_ in newch:   # channel was constant in v5: compare to that constant outside window
    o = bpy.data.objects[k_[0]]
    # the constant was written as the key at f1 / pins; all outside-window evaluations must be equal
    newch_dev = max(newch_dev, float(np.ptp(snap1[k_])))
log['outside_window'] = dict(channels=len(snap0), max_abs_diff=maxd, missing=len(missing), new_channels=len(newch), new_channel_ptp=newch_dev, frames_checked=len(check_frames))
print('OUTSIDE WINDOW', log['outside_window'])
# inside window: evaluated values equal captured rows (to the kit's colour simplification tolerance)
ins = 0.
for o, rows, props, tol in cap:
    if not rows: continue
    arr = kit_arr(rows)
    for prop in props:
        j, count = PROPS[prop]
        for i in range(count):
            fc = o.animation_data.action.fcurves.find(prop, index=i)
            vals = np.array([fc.evaluate(f) for f in arr[:, 0]]) if fc else np.full(len(arr), getattr(o, prop)[i])
            ins = max(ins, float(np.abs(vals - arr[:, j + i]).max()))
log['inside_window_max_abs_diff'] = ins; print('INSIDE WINDOW max diff', ins)
sig1 = gp.key_signature()
changed = [list(k_) for k_ in sig0 if sig1.get(k_) != sig0[k_]]

# ------------------------------------------------------------------ 5. underlines down 4 px
from bpy_extras.object_utils import world_to_camera_view as w2c
def bbox(o, f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); eo = o.evaluated_get(dg)
    pts = [w2c(sc, sc.camera, eo.matrix_world @ Vector(c)) for c in eo.bound_box]
    xs = [p.x * W for p in pts]; ys = [(1 - p.y) * H for p in pts]; return min(xs), min(ys), max(xs), max(ys)
ul = {}
for b in ('runabout', 'yacht', 'galleon', 'cutter', 'speedboat'):
    o = bpy.data.objects['Print example ' + b]
    fcs = {fc.array_index: fc for fc in o.animation_data.action.fcurves if fc.data_path == 'scale'}
    pk = int(round(max(fcs[0].keyframe_points, key=lambda kp: kp.co.y).co.x))
    loc_anim = [fc for fc in o.animation_data.action.fcurves if fc.data_path == 'location']
    assert not loc_anim, 'underline %s has animated location' % b
    b0 = bbox(o, pk)
    cam = sc.camera; down = cam.matrix_world.to_quaternion() @ Vector((0, -1, 0))
    p0 = w2c(sc, cam, o.matrix_world.translation); p1 = w2c(sc, cam, o.matrix_world.translation + down * 0.001)
    ppu = (p0.y - p1.y) * H / 0.001          # screen px (downwards) per world unit along camera-down
    dv = down * (4.0 / ppu)
    if o.parent is None: o.location += dv
    else: o.location += o.parent.matrix_world.inverted().to_3x3() @ dv
    b1 = bbox(o, pk)
    ul[b] = dict(peak=pk, before=[round(v, 2) for v in b0], after=[round(v, 2) for v in b1], dy=round(b1[1] - b0[1], 2), dx=round(b1[0] - b0[0], 2))
log['underlines'] = ul; print('UNDERLINES', json.dumps(ul))
sig2 = gp.key_signature()
log['existing_curves'] = len(sig0); log['existing_curves_key_times_changed'] = changed + [list(k_) for k_ in sig0 if sig2.get(k_) != sig1.get(k_)]
print('KEY TIMES CHANGED (non-grid curves)', len(log['existing_curves_key_times_changed']))
log['counts'] = gp.counts()
sc.frame_set(1)
ok_all = (maxd < 1e-5 and not missing and newch_dev == 0 and ins < .25 / 255 + 1e-6 and not log['existing_curves_key_times_changed']
          and all(abs(u['dy'] - 4) < .3 and abs(u['dx']) < .3 for u in ul.values()))
log['ok'] = ok_all
if ok_all and not DRY:
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, copy=False)
    log['saved'] = str(OUT); log['size_bytes'] = OUT.stat().st_size
log['seconds'] = round(time.time() - t_start, 1)
LOG.write_text(json.dumps(log, indent=1, default=str))
print('V5B', 'OK' if ok_all else 'FAIL', 'saved' if log.get('saved') else 'not saved', log['seconds'], 's')
if not ok_all: sys.exit(3)
