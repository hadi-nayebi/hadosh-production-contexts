# final checks on the arrows scene, then save compressed as Direction-06-Ravi-v2.blend (same content)
import bpy, sys, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
s = bpy.context.scene; cam = s.camera; W, H = s.render.resolution_x, s.render.resolution_y
ASC, CAP = 0.5332858562469482, 0.5119259357452393
def px(p):
    c = w2c(s, cam, p); return Vector((c.x * W, (1 - c.y) * H))
def bbox(o, f):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    me = ev.to_mesh(); pts = [px(ev.matrix_world @ v.co) for v in me.vertices]; ev.to_mesh_clear()
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; return [round(min(xs),1), round(min(ys),1), round(max(xs),1), round(max(ys),1)]
def asc_px(o, f):
    s.frame_set(f); m = o.matrix_world; up = m.to_3x3() @ Vector((0, 1, 0))
    return round((px(m.translation + up * 1e-3) - px(m.translation)).length / 1e-3 * o.data.size * ASC, 1)
out = dict(frame_start=s.frame_start, frame_end=s.frame_end, fps=s.render.fps, res=[W, H], objects=len(bpy.data.objects),
           camera=cam.name)
# boat turn not frozen across the pause hold
steps = []
prev = None
for f in range(355, 396):
    s.frame_set(f); q = bpy.data.objects['houseboat | line'].matrix_world.to_quaternion()
    if prev: steps.append(prev.rotation_difference(q).angle)
    prev = q
out['boat_turn_min_step_rad_356_395'] = min(steps)
# camera swing peak
peak = 0; prev = None
for f in range(1320, 1477):
    s.frame_set(f); q = cam.matrix_world.to_quaternion()
    if prev: peak = max(peak, prev.rotation_difference(q).angle * 57.29578)
    prev = q
out['cam_swing_peak_deg'] = round(peak, 3)
ax = bpy.data.objects['Axis 0 0']; fc = {(f.data_path, f.array_index): f for f in ax.animation_data.action.fcurves}
out['axis_alpha'] = {f: round(fc[('color', 3)].evaluate(f), 3) for f in (554, 560, 574, 578, 600, 627, 640)}
checks = {'ID houseboat': 300, 'ID cutter': 300, 'Follow houseboat': 1100, 'Follow cutter': 1100, 'Voyage': 1310,
          'Use 0': 1130, 'Use 1': 1200, 'Use 2': 1250, 'Use 3': 1330, 'Destination': 1500, 'Boatness': 1850,
          'Common origin': 1860, 'House': 2000, 'Drum 1 engraved 00 size': 300, 'Drum 2 engraved 10 capacity': 1100}
out['labels'] = {}
for n, f in checks.items():
    o = bpy.data.objects[n]; bb = bbox(o, f)
    out['labels'][n] = dict(frame=f, body=o.data.body, asc_px=asc_px(o, f), cap_px=round(asc_px(o, f) / ASC * CAP, 1),
                            bbox=bb, in_title_safe=bb[0] >= 64 and bb[1] >= 36 and bb[2] <= 1216 and bb[3] <= 684)
dst = os.path.join(os.path.dirname(bpy.data.filepath), 'Direction-06-Ravi-v2.blend')
bpy.ops.wm.save_as_mainfile(filepath=dst, copy=True, compress=True)
out['saved'] = dst; out['saved_bytes'] = os.path.getsize(dst)
json.dump(out, open(bpy.path.abspath('//../../../logs/verify_final.json'), 'w'), indent=1)
print('VERIFY', json.dumps(out))
