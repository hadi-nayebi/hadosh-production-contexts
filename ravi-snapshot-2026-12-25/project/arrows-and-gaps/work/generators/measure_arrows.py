# blender -b <blend> -P measure_arrows.py -- <out.json> <frame> [<frame> ...]
# Read-only. Screen geometry (1280x720 px) of every Units 5/6 baked arrow part per frame.
import bpy, sys, json
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
out, frames = a[0], [int(x) for x in a[1:]]
sc = bpy.context.scene
def is_arrow(n):
    return (n.startswith('Head | ') or n.startswith('Shaft | ') or n.startswith('Arc | ')
            or n.endswith(' • head') or n.endswith(' • shaft') or n.startswith('Mean • '))
names = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and is_arrow(o.name))
res = {'blend': bpy.data.filepath, 'frame_end': sc.frame_end, 'frames': {}}
for f in frames:
    sc.frame_set(f)
    cm = sc.camera.matrix_world
    C = cm.translation; B = (cm.to_3x3() @ Vector((0, 0, 1))).normalized()
    X = cm.to_3x3() @ Vector((1, 0, 0)); Y = cm.to_3x3() @ Vector((0, 1, 0))
    Fp = 1280 * sc.camera.data.lens / sc.camera.data.sensor_width
    def proj(p):
        d = p - C; z = max(1e-12, -d.dot(B))
        return [640 + Fp * d.dot(X) / z, 360 - Fp * d.dot(Y) / z]
    def px(p, size):
        return size * Fp / max(1e-12, (C - p).dot(B))
    rows = {}
    for n in names:
        o = bpy.data.objects[n]
        loc = o.location.copy(); q = o.rotation_quaternion.normalized(); s = o.scale
        if s[2] < 1e-6 or s[0] < 1e-7:
            continue
        alpha = o.color[3]
        if alpha < 0.001:
            continue
        ray = q @ Vector((0, 0, 1))
        end = loc + ray * s[2]
        rows[n] = dict(start=proj(loc), end=proj(end), width_px=px(loc, 2 * s[0]),
                       width_end_px=px(end, 2 * s[0]), alpha=alpha, flat=bool(o.get('flat', False)))
    res['frames'][f] = dict(camera=list(C), objects=rows)
json.dump(res, open(out, 'w'), indent=0)
print('MEASURED', len(names), 'objects', frames)
