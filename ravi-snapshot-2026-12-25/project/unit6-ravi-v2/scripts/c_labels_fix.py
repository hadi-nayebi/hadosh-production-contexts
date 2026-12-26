# Label size correction: size boat/group labels to 20 px cap (20.8 asc) at the frame where they are read together,
# not at their life median (apparent size drifts with the camera, so the four group labels did not match).
import bpy, sys, json, time
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, bpy.path.abspath('//../../../scripts')); import u6lib as L
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04'); import label_grow as LG
t0 = time.time()
s = bpy.context.scene; cam = s.camera; W, H = 1280, 720
ASC, CAP = 0.5332858562469482, 0.5119259357452393
TGT = 20.0 * ASC / CAP
HERO = {'ID houseboat': 300, 'ID cutter': 300, 'Follow houseboat': 1100, 'Follow cutter': 1100, 'Voyage': 1310,
        'Use 0': 1310, 'Use 1': 1310, 'Use 2': 1310, 'Use 3': 1310}
LEADERS = {'ID houseboat': 'ID houseboat • leader', 'ID cutter': 'ID cutter • leader'}
ob = bpy.data.objects
for n in HERO:
    if ob[n].get('labels_fix'): raise SystemExit('labels fix already applied')
def px(p):
    c = w2c(s, cam, p); return Vector((c.x * W, (1 - c.y) * H))
def asc(o, f):
    s.frame_set(f); m = o.matrix_world; up = m.to_3x3() @ Vector((0, 1, 0))
    return (px(m.translation + up * 1e-3) - px(m.translation)).length / 1e-3 * o.data.size * ASC
def fcs(o, path):
    return {fc.array_index: fc for fc in o.animation_data.action.fcurves if fc.data_path == path}
def life(o):
    ks = [k.co[0] for fc in o.animation_data.action.fcurves for k in fc.keyframe_points]
    return int(min(ks)), int(max(ks))
skip = set(HERO) | set(LEADERS.values())
sig0 = L.all_curves_signature(skip=skip)
log = {}
for n, hf in HERO.items():
    o = ob[n]; cur = asc(o, hf); k = TGT / cur
    tips = {}
    if n in LEADERS:
        ld = ob[LEADERS[n]]; a, b = life(o)
        for f in range(a, b + 1):
            loc = Vector([fcs(ld, 'location')[i].evaluate(f) for i in range(3)])
            q = Quaternion([fcs(ld, 'rotation_quaternion')[i].evaluate(f) for i in range(4)]).normalized()
            sc = [fcs(ld, 'scale')[i].evaluate(f) for i in range(3)]
            C = Vector([fcs(o, 'location')[i].evaluate(f) for i in range(3)])
            tips[f] = (loc, q, sc, C + (loc + q @ Vector((0, 0, sc[2])) - C) * k)
    for fc in fcs(o, 'scale').values():
        for kp in fc.keyframe_points:
            kp.co[1] *= k; kp.handle_left[1] *= k; kp.handle_right[1] *= k
        fc.update()
    if n in LEADERS:
        ld = ob[LEADERS[n]]
        for f, (loc, q, sc, tip) in tips.items():
            d = tip - loc
            if d.length < 1e-9 or sc[2] < 1e-7: continue
            q2 = (q @ Vector((0, 0, 1))).rotation_difference(d.normalized()) @ q
            if q2.dot(q) < 0: q2.negate()
            LG._key(ld, 'rotation_quaternion', f, list(q2), (f, f))
            LG._key(ld, 'scale', f, [sc[0], sc[1], d.length], (f, f))
    o['labels_fix'] = 1
    log[n] = dict(hero=hf, asc_before=round(cur, 1), k=round(k, 4), asc_after=round(asc(o, hf), 1))
log['others_unchanged'] = sig0 == L.all_curves_signature(skip=skip)
log['edit_s'] = round(time.time() - t0, 1)
json.dump(log, open(bpy.path.abspath('//../../../logs/c_labels_fix.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
print('LABELS_FIX', json.dumps(log))
