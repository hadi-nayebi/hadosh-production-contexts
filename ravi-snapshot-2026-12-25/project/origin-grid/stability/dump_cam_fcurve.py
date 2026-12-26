"""Dump the scene camera matrix_world for every frame from its fcurves (no frame_set). Same format as
u5-camera-v7fixed.json. Refuses cameras with parents/constraints/drivers (fcurve eval would be wrong).
blender -b SCENE -P dump_cam_fcurve.py -- OUT.json"""
import bpy, json, os, sys
from mathutils import Vector, Quaternion, Matrix
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; cam = sc.camera; cd = cam.data
assert cam.parent is None and not cam.constraints and not cam.animation_data.drivers and cam.rotation_mode == 'QUATERNION'
act = cam.animation_data.action
def ev(path, n, f, dflt):
    v = []
    for i in range(n):
        fc = act.fcurves.find(path, index=i)
        v.append(fc.evaluate(f) if fc else dflt[i])
    return v
fr = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    loc = Vector(ev('location', 3, f, cam.location)); q = Quaternion(ev('rotation_quaternion', 4, f, cam.rotation_quaternion)).normalized()
    sca = ev('scale', 3, f, cam.scale)
    M = Matrix.LocRotScale(loc, q, Vector(sca))
    fr[str(f)] = [[round(v, 6) for v in row] for row in M]
# cross-check 5 frames against frame_set
for f in (1, 1600, 2972, 3100, sc.frame_end):
    sc.frame_set(f); m = cam.matrix_world
    d = max(abs(m[i][j] - fr[str(f)][i][j]) for i in range(4) for j in range(4))
    assert d < 2e-6, ('fcurve eval != frame_set', f, d)
rs = sc.render
json.dump({'frame_end': sc.frame_end, 'res': [rs.resolution_x, rs.resolution_y, rs.resolution_percentage],
           'lens': cd.lens, 'sensor': [cd.sensor_width, cd.sensor_height, cd.sensor_fit],
           'shift': [cd.shift_x, cd.shift_y], 'cam_name': cam.name, 'frames': fr,
           'source': os.path.basename(bpy.data.filepath), 'note': 'U5-grid final camera (fcurve eval, frame_set cross-checked)'},
          open(out, 'w'))
print('CAMDUMP OK', out, len(fr))
