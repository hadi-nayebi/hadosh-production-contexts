# Label size correction 2: sizes set from MEASURED glyph heights (measure_labels tall_px = bbox height scaled by
# font asc/cap fraction), not finite-difference projection (float32 w2c made that ±20 % wrong).
# Targets (parent order 16:55): boat/group lowercase ascender 20 px; axis CAPS cap 16 px (front drum word SIZE);
# common origin = boatness measured height. Measured values from logs/labels_now.json.
import bpy, sys, json, time
from mathutils import Vector, Quaternion
sys.path.insert(0, bpy.path.abspath('//../../../scripts')); import u6lib as L
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04'); import label_grow as LG
t0 = time.time()
MEAS = {  # name: (measured tall px, target px)
 'ID houseboat': (20.8, 20.0), 'ID cutter': (19.8, 20.0), 'Follow houseboat': (23.3, 20.0),
 'Follow cutter': (20.5, 20.0), 'Voyage': (23.5, 20.0), 'Destination': (20.8, 20.0),
 'Use 0': (20.8, 20.0), 'Use 1': (18.7, 20.0), 'Use 2': (21.2, 20.0), 'Use 3': (18.5, 20.0),
 'Common origin': (34.7, 33.4)}
LEADERS = {'ID houseboat': 'ID houseboat • leader', 'ID cutter': 'ID cutter • leader', 'Destination': 'Houseboat tip'}
DRUM_K = 16.0 / 16.3
ob = bpy.data.objects
for n in MEAS:
    if ob[n].get('labels_fix2'): raise SystemExit('labels fix2 already applied')
def fcs(o, path):
    return {fc.array_index: fc for fc in o.animation_data.action.fcurves if fc.data_path == path}
def life(o):
    ks = [k.co[0] for fc in o.animation_data.action.fcurves for k in fc.keyframe_points]
    return int(min(ks)), int(max(ks))
drum = [o for o in ob if o.name.startswith('Drum ') and ' engraved ' in o.name]
skip = set(MEAS) | set(LEADERS.values()) | {o.name for o in drum}
sig0 = L.all_curves_signature(skip=skip)
log = {}
for n, (meas, tgt) in MEAS.items():
    o = ob[n]; k = tgt / meas; tips = {}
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
    o['labels_fix2'] = 1
    log[n] = dict(measured=meas, target=tgt, k=round(k, 4))
for o in drum: o.data.size *= DRUM_K
log['drum_k'] = round(DRUM_K, 4)
log['others_unchanged'] = sig0 == L.all_curves_signature(skip=skip)
log['edit_s'] = round(time.time() - t0, 1)
json.dump(log, open(bpy.path.abspath('//../../../logs/c_labels_fix2.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
print('LABELS_FIX2', json.dumps(log))
