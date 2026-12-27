"""Grid timing proof (Hadi Dec 24 01:31): retime Unit 6 grid D2 on a COPY of the v4b scene.
  blender -b Direction-06-Ravi-v4b.blend -P retime_u6.py -- <out.blend> <log.json>
 * D2 new: appear 515, pulse word 555 ("dimensions" onset in the delivered voice; the bake used Cut 16's f543),
   leave 653 -> full from ~551, exit starts 611 (= "once." ends ~591 + 20 settle).
 * Grid rows captured from the kit's bake_objects (same masks/caps) and spliced into the existing grid fcurves
   between pins at LO/HI; outside the window every grid channel is checked unchanged.
 * The three scene axes (49 alpha curves) hold their full value until the grid exit starts (611) and fade with
   it to 0 at 653, using the ORIGINAL v3b fade shape (appended from v3b; never read from the curve being written).
"""
import sys, json, time, os
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy, numpy as np
from mathutils import Vector
import grid_prep as gp
og = gp.og
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); LOG = Path(argv[1])
sc = bpy.context.scene
A0, WORD, X0 = int(os.environ.get('A0', 515)), int(os.environ.get('WORD', 555)), int(os.environ.get('X0', 653))
OA0, OX0 = 505, 594
LO, HI = min(A0, OA0) - 2, max(X0, OX0) + 2
EXIT0 = X0 - (og.EXIT_THIN + og.EXIT_RETRACT)
V3B = '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v3b.blend'
log = dict(file=bpy.data.filepath, A0=A0, WORD=WORD, X0=X0, EXIT0=EXIT0, LO=LO, HI=HI); t0 = time.time()
sig0 = gp.key_signature()

# ---- origin exactly as bake_u6.py
def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
import statistics
sc.frame_set(547)
lines = []
for j in range(3):
    pts = [ctr(sc.objects['Axis %d %d' % (j, i)]) for i in range(-10, 10)]
    lines.append((pts[0], (pts[-1] - pts[0]).normalized()))
(p0, d0), (p1, d1) = lines[0], lines[1]
w = p0 - p1; b = d0.dot(d1); den = 1 - b * b
t0_ = (b * d1.dot(w) - d0.dot(w)) / den; t1_ = (d1.dot(w) - b * d0.dot(w)) / den
origin = ((p0 + d0 * t0_) + (p1 + d1 * t1_)) / 2
ax, ay = d0, d1; az = ax.cross(ay).normalized()
cf = og._cam_frame(sc.camera, sc); op = og._project(origin, cf)
pins = [o for o in sc.objects if o.name.startswith('Pin |') and o.color[3] > .05]
dists = []
for o in pins:
    p = og._project(ctr(o), cf)
    if p: dists.append(((p[0] - op[0]) ** 2 + (p[1] - op[1]) ** 2) ** .5)
med_px = statistics.median(dists); L = med_px * op[2] / cf[4]
cam = sc.camera.matrix_world.translation
origin = cam + (origin - cam) * 1.12; L *= 1.12
ref = json.load(open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4-bake-log.json'))['frame']
log['origin'] = [round(v, 4) for v in origin]; log['L'] = L; log['origin_matches_v4'] = (log['origin'] == ref['origin'] and abs(L - ref['L']) < 1e-9)
print('ORIGIN', log['origin'], 'L', L, 'matches v4 bake', log['origin_matches_v4'], flush=True)
spec = og.Spec(origin, (ax, ay, az), L, appear=A0, pulse_word=WORD, leave=X0, z_axis=False, quiet=[(358, 428)], name='U6 D2', allow_long=True)

# ---- capture rows
cap = []
real = og._bake_rows
og._bake_rows = lambda o, rows, end, props=('location', 'rotation_quaternion', 'scale', 'color'), tol=0.: cap.append((o, rows, props, tol))
LABELS = tuple(p for p in og.LABEL_PATTERNS if 'drum' not in p.lower()) + ('housing',)
rep = []
og.bake_objects(sc, [spec], rects=lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS), shaft_floor=lambda f: gp.onscreen_floor(sc), report=rep)
og._bake_rows = real
log['bake_report'] = rep; print('REPORT', rep, flush=True)

# ---- splice (same as build-final/v5b_fix.py, generalised window)
PROPS = {'location': (1, 3), 'rotation_quaternion': (4, 4), 'scale': (8, 3), 'color': (11, 4)}
def kit_arr(rows):
    arr = np.asarray(rows, dtype='f8'); arr = arr[np.argsort(arr[:, 0], kind='stable')]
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
check_frames = list(range(1, LO + 1, 3)) + [LO, HI] + list(range(HI, sc.frame_end + 1, 3))
def snapshot():
    s = {}
    for o in grid_objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in ad.action.fcurves: s[(o.name, fc.data_path, fc.array_index)] = np.array([fc.evaluate(f) for f in check_frames])
    return s
snap0 = snapshot(); n_w = n_c = n_x = 0
for o, rows, props, tol in cap:
    ad = o.animation_data_create(); act = ad.action
    if act is None: act = bpy.data.actions.new(o.name); ad.action = act
    arr = kit_arr(rows) if rows else None
    for prop in props:
        j, count = PROPS[prop]
        for i in range(count):
            fc = act.fcurves.find(prop, index=i)
            if fc is None:
                col = None if arr is None else arr[:, j + i]
                if col is None or np.ptp(np.r_[col, getattr(o, prop)[i]]) < 1e-12: continue
                const = float(getattr(o, prop)[i]); fc = act.fcurves.new(prop, index=i, action_group=prop); n_c += 1
                fc.keyframe_points.add(1); fc.keyframe_points[0].co = (1, const); fc.keyframe_points[0].interpolation = 'LINEAR'
            pinv = [(LO, fc.evaluate(LO)), (HI, fc.evaluate(HI))]
            kp = fc.keyframe_points; co = np.empty(len(kp) * 2, 'f4'); kp.foreach_get('co', co); co = co.reshape(-1, 2)
            keep = co[(co[:, 0] < LO) | (co[:, 0] > HI)]
            if arr is not None:
                col = arr[:, j + i]; m = np.ones(len(col), bool)
                if len(col) > 2:
                    same = np.abs(np.diff(col)) < 1e-12; m[1:-1] = ~(same[1:] & same[:-1])
                    if tol > 0: m = og._simplify(arr[:, 0], col, tol)
                new = np.column_stack([arr[m, 0], col[m]]); n_w += 1
            else:
                new = np.zeros((0, 2)); n_x += 1
            allk = np.vstack([keep, np.array(pinv, 'f8'), new]).astype('f4'); allk = allk[np.argsort(allk[:, 0], kind='stable')]
            act.fcurves.remove(fc); fc = act.fcurves.new(prop, index=i, action_group=prop)
            fc.keyframe_points.add(len(allk)); fc.keyframe_points.foreach_set('co', allk.ravel())
            fc.keyframe_points.foreach_set('interpolation', np.ones(len(allk), dtype=np.int32)); fc.update()
log['splice'] = dict(objects=len(cap), written=n_w, created=n_c, cleared=n_x); print('SPLICE', log['splice'], flush=True)
snap1 = snapshot(); maxd = 0.
for k, v in snap0.items():
    if k in snap1: maxd = max(maxd, float(np.abs(snap1[k] - v).max()))
newch = [k for k in snap1 if k not in snap0]; newdev = max([float(np.ptp(snap1[k])) for k in newch] or [0.])
log['outside_window'] = dict(max_abs_diff=maxd, missing=len([k for k in snap0 if k not in snap1]), new_channels=len(newch), new_ptp=newdev)
print('OUTSIDE WINDOW', log['outside_window'], flush=True)

# ---- axes: hold full until EXIT0, then the ORIGINAL v3b fade shape compressed/stretched into EXIT0..X0
names = ['Axis %d %d' % (j, i) for j in range(3) for i in range(-10, 10)]
names = [n for n in names if sc.objects[n].animation_data and sc.objects[n].animation_data.action]
cur = {n: sc.objects[n].animation_data.action for n in names}
want = sorted({a.name for a in cur.values()})
with bpy.data.libraries.load(V3B, link=False) as (src, dst):
    req = [x for x in src.actions if x in want]; dst.actions = list(req)
orig = dict(zip(req, dst.actions))
ax_log = []
for n in names:
    act = cur[n]; oa = orig.get(act.name)
    if oa is None: continue
    fc = next((c for c in act.fcurves if c.data_path == 'color' and c.array_index == 3), None)
    oc = next((c for c in oa.fcurves if c.data_path == 'color' and c.array_index == 3), None)
    if fc is None or oc is None: continue
    end = next((p.co[0] for p in oc.keyframe_points if p.co[0] > 540 and p.co[1] <= .001), None)
    if end is None: continue
    peak = max(oc.evaluate(f) for f in range(480, int(end)))
    s0 = max(f for f in range(480, int(end)) if oc.evaluate(f) >= .98 * peak)
    def newv(x):
        if x <= s0: return oc.evaluate(x)
        if x <= EXIT0: return oc.evaluate(s0)
        if x <= X0: return oc.evaluate(s0 + (x - EXIT0) * (end - s0) / (X0 - EXIT0))
        return oc.evaluate(end)
    kp = fc.keyframe_points; co = np.empty(len(kp) * 2, 'f4'); kp.foreach_get('co', co); co = co.reshape(-1, 2)
    keep = co[(co[:, 0] < s0) | (co[:, 0] > X0 + 3)]
    new = np.array([(x, newv(x)) for x in range(int(s0), X0 + 4)], 'f4')
    allk = np.vstack([keep, new]); allk = allk[np.argsort(allk[:, 0], kind='stable')]
    fc.keyframe_points.clear(); fc.keyframe_points.add(len(allk)); fc.keyframe_points.foreach_set('co', allk.ravel())
    fc.keyframe_points.foreach_set('interpolation', np.ones(len(allk), dtype=np.int32)); fc.update()
    ax_log.append((n, int(s0), int(end), [round(fc.evaluate(f), 3) for f in (560, 600, 611, 630, 653, 671)]))
for a in dst.actions: bpy.data.actions.remove(a)
log['axes'] = ax_log
bad = [r for r in ax_log if r[3][4] > .001 or r[3][5] > .001]
print('AXES', len(ax_log), 'sample', ax_log[:2], 'bad', len(bad), flush=True)
sig1 = gp.key_signature()
chg = [list(k) for k in sig0 if sig1.get(k) != sig0[k] and not str(k[0]).startswith('Axis ')]
log['non_axis_key_time_changes'] = chg
ok = maxd < 1e-5 and newdev == 0 and not bad and not chg and len(ax_log) > 0
log['ok'] = ok
if ok:
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, copy=False); log['saved'] = str(OUT)
log['seconds'] = round(time.time() - t0, 1)
LOG.write_text(json.dumps(log, indent=1, default=str))
print('RETIME U6', 'OK' if ok else 'FAIL', log['seconds'], 's', 'non-axis key changes', len(chg))
sys.exit(0 if ok else 3)
