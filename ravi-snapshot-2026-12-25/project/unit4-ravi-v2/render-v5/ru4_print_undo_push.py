"""Undo C4P push on U4 B040 print: back to authored depth 4.00 (Ravi decision Dec 24).
Scale root about f749 eye by 4/depth, divide scale keys by same factor.
Assert projected rim pixels at f707/749/792 move <=0.1 px, depth 4.00, centre ~(-1.443,-2.713,2.515).
Save Picture-04-Ravi-v5-final.blend only if asserts pass."""
import bpy, os, sys, json, hashlib
import numpy as np
from mathutils import Matrix, Vector
from pathlib import Path
R = Path('/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0, str(R / 'origin-grid/stability/atomic'))
import print_world_core as pw
sc = bpy.context.scene
assert int(sc.get('unit', 0)) == 4
out = str(R / 'unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-final.blend')
assert not os.path.exists(out), out
cam = sc.camera
root = bpy.data.objects['B040 | Photograph']
assert root.parent is None, root.parent
parts = [root] + list(root.children_recursive)
rim = next(p for p in parts if p.name.startswith('Photo | rim'))
mat = bpy.data.materials['B040 | Photograph']
def img_sha():
    im = mat.node_tree.nodes['Exposure'].image
    return hashlib.sha256(im.packed_file.data).hexdigest()
sha0 = img_sha()
F = sc.render.resolution_x * cam.data.lens / cam.data.sensor_width
def rim_px(f):
    sc.frame_set(f)
    C = np.array(cam.matrix_world)
    return np.array([pw.project(C, np.array(rim.matrix_world @ v.co), F)[0]
                     for v in rim.data.vertices]), C
before = {f: rim_px(f)[0] for f in (707, 749, 792)}
sc.frame_set(749)
C = np.array(cam.matrix_world); eye = C[:3, 3]; fwd = -C[:3, 2]
M = np.array(root.matrix_world)
depth0 = float((M[:3, 3] - eye) @ fwd)
centre0 = M[:3, 3].tolist()
scale_key_max0 = None
act = root.animation_data.action
for fc in act.fcurves:
    if fc.data_path == 'scale':
        m = max(kp.co[1] for kp in fc.keyframe_points)
        scale_key_max0 = m if scale_key_max0 is None else max(scale_key_max0, m)
print('BEFORE depth', depth0, 'centre', centre0, 'scale_key_max', scale_key_max0,
      'root_scale_f749', list(root.scale))
s = 4.00 / depth0
Mnew = pw.scale_about(M, eye, s)
loc, Rot, scl = pw.decompose(Mnew)
root.location = Vector(loc)
root.rotation_mode = 'QUATERNION'
root.rotation_quaternion = Matrix([list(r) for r in Rot]).to_quaternion()
root.scale = Vector(tuple(v * s for v in root.scale))
for fc in act.fcurves:
    if fc.data_path == 'scale':
        for kp in fc.keyframe_points:
            kp.co[1] *= s; kp.handle_left[1] *= s; kp.handle_right[1] *= s
        fc.update()
bpy.context.view_layer.update()
after = {f: rim_px(f)[0] for f in (707, 749, 792)}
errs = {f: float(np.abs(after[f] - before[f]).max()) for f in before}
sc.frame_set(749); bpy.context.view_layer.update()
M2 = np.array(root.matrix_world)
depth1 = float((M2[:3, 3] - eye) @ fwd); centre1 = M2[:3, 3]
scale_key_max1 = max(kp.co[1] for fc in act.fcurves if fc.data_path == 'scale'
                     for kp in fc.keyframe_points)
print('AFTER depth', depth1, 'centre', centre1.tolist(), 'scale_key_max', scale_key_max1,
      'root_scale_f749', list(root.scale), 'px_errs', errs)
assert max(errs.values()) <= 0.1, errs
assert abs(depth1 - 4.00) <= 0.01, depth1
assert np.linalg.norm(centre1 - np.array([-1.443, -2.713, 2.515])) <= 0.05, centre1
assert abs(scale_key_max1 - 1.0) <= 0.01, scale_key_max1
assert img_sha() == sha0
bpy.ops.wm.save_as_mainfile(filepath=out)
print('PRINT_UNDO PASS', json.dumps(dict(depth_before=depth0, depth_after=depth1,
      centre_after=centre1.tolist(), scale_key_max=scale_key_max1, px_errs=errs, out=out)))
