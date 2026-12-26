"""Item 33 (Unit 6 v2): the slow boat turn froze for 17 frames (F366-382) where the 1.6 s question pause
after "axes?" was made by holding the picture. Re-sample ONLY the turning boat models' rotation in a window
A..B around the hold so the turn keeps moving (slightly slower) instead of stopping. Values at A and B are
unchanged; nothing outside A..B and no other channel/object is touched. Words don't move."""
import bpy, sys, json, time
t0 = time.time()
HOLD0, HOLD1, N = 366, 382, 17          # retimed frames that repeat F365
A, B = 325, 422
NAMES = [f'{b} | {p}' for b in ('cutter', 'houseboat') for p in ('detail', 'gold', 'line', 'rim')]
def r_of_tau(tau):                       # orig (unheld) time -> retimed scene frame
    return tau if tau <= 365 else tau + N
info = []
for n in NAMES:
    o = bpy.data.objects[n]
    fcs = [fc for fc in o.animation_data.action.fcurves if fc.data_path == 'rotation_quaternion']
    # sanity: moving on both sides, held inside
    for fc in fcs:
        old = {f: fc.evaluate(f) for f in range(A - 1, B + 2)}
        new = {}
        for g in range(A, B + 1):
            tau = A + (g - A) * (B - N - A) / (B - A)
            r = r_of_tau(tau)
            lo = int(r); fr = r - lo
            v0 = old[lo] if lo in old else fc.evaluate(lo); v1 = old.get(lo + 1, fc.evaluate(lo + 1))
            new[g] = v0 + (v1 - v0) * fr
        for g, v in new.items():
            k = fc.keyframe_points.insert(g, v, options={'REPLACE', 'FAST'}); k.interpolation = 'LINEAR'
        fc.update()
        info.append([n, fc.array_index, round(max(abs(new[g] - old[g]) for g in new), 6)])
# check: no frozen frames left in A..B on the first object
fc = [fc for fc in bpy.data.objects[NAMES[0]].animation_data.action.fcurves if fc.data_path == 'rotation_quaternion'][1]
d = [abs(fc.evaluate(f + 1) - fc.evaluate(f)) for f in range(A, B)]
res = dict(objects=NAMES, window=[A, B], max_change=info, min_step=min(d), max_step=max(d),
           frozen_frames=sum(1 for x in d if x < 1e-9), edit_s=round(time.time() - t0, 2))
if '--nosave' not in sys.argv: bpy.ops.wm.save_mainfile()
json.dump(res, open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/logs/c33_boat_turn.json', 'w'), indent=1)
print('C33 OK', res['frozen_frames'], res['min_step'], res['max_step'])
