# Item 32: the camera swing to the houseboat (orig F1354-1474, peak 1.59 deg/frame) starts earlier at A and
# still ends at B=1474, so it is spread over (B-A) frames instead of 120. Linear time warp of the ease-in/out
# keeps zero speed at both ends. Every camera-tracked object (screen-facing heads/shafts, houseboat model,
# Destination label, houseboat tip, hearth) is warped with the camera so nothing detaches. Words untouched.
import bpy, sys, json, time
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/scripts'); import u6lib as L
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
A = int(a[0]) if a else 1322
S0, B = 1350, 1474
t0 = time.time()
TR = ('location', 'rotation_quaternion', 'scale')
SKIP_PREFIX = ('Boatness', 'To mean', 'Nucleus')
def fcs(o):
    ad = o.animation_data
    return [fc for fc in ad.action.fcurves if fc.data_path in TR] if ad and ad.action else []
def moves(fc, f0, f1, th=1e-5):
    v = [fc.evaluate(f) for f in range(f0, f1 + 1)]
    return sum(1 for i in range(len(v) - 1) if abs(v[i + 1] - v[i]) > th)
sel, bad = [], []
for o in bpy.data.objects:
    if o.name.startswith(SKIP_PREFIX): continue
    c = fcs(o)
    if not c or max(moves(fc, 1360, 1468) for fc in c) <= 20: continue
    pre = max(moves(fc, A, S0 - 1, 2e-5) for fc in c)
    (bad if pre else sel).append(o.name if not pre else [o.name, pre])
sig_before = L.all_curves_signature(skip=set(sel))
tau = lambda g: S0 + (g - A) * (B - S0) / (B - A)
for n in sel:
    for fc in fcs(bpy.data.objects[n]):
        vals = [fc.evaluate(tau(g)) for g in range(A, B + 1)]
        L.bake(fc, list(range(A, B + 1)), vals)
sig_after = L.all_curves_signature(skip=set(sel))
cam = bpy.context.scene.camera
s = bpy.context.scene; prev = None; peak = 0
for f in range(A - 2, B + 3):
    s.frame_set(f); q = cam.matrix_world.to_quaternion()
    if prev: peak = max(peak, prev.rotation_difference(q).angle * 57.29578)
    prev = q
log = {'A': A, 'S0': S0, 'B': B, 'warped': sel, 'excluded_pre_motion': bad, 'peak_deg_per_frame': round(peak, 4),
       'others_unchanged': sig_before == sig_after, 'edit_s': round(time.time() - t0, 2)}
json.dump(log, open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/flicker/replay/c32.json', 'w'), indent=1)
if '--nosave' not in a and not bad: pass
print('C32', 'OK' if not bad else 'BAD', len(sel), bad, log['peak_deg_per_frame'], log['others_unchanged'])
