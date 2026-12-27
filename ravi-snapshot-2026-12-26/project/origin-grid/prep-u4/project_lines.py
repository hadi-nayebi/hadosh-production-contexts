"""Dump each grid line's screen-space centre polyline (pixel coords) for the frames in FRAMES -> OUT json.
blender -b scene.blend -t 1 --python-exit-code 1 -P project_lines.py   (env FRAMES, OUT)"""
import bpy, os, json
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene; cam = sc.camera
W = sc.render.resolution_x * sc.render.resolution_percentage // 100
H = sc.render.resolution_y * sc.render.resolution_percentage // 100
res = {"W": W, "H": H, "frames": {}}
names = sorted(o.name for o in bpy.data.objects if o.name.startswith('B037 | Parallel to ')) + ['Principal measure', 'Principal measure.001']
for f in [int(x) for x in os.environ['FRAMES'].split(',')]:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); fr = {}
    for n in names:
        o = bpy.data.objects[n].evaluated_get(dg); me = o.data; M = o.matrix_world
        hist = 'history' in n
        if n.startswith('Principal'): key = lambda v: round(v.co.z, 5)
        else: key = (lambda v: round(v.co.y, 5)) if hist else (lambda v: round(v.co.x, 5))
        fa = me.attributes.get('fade')
        groups = {}
        for i, v in enumerate(me.vertices):
            g = groups.setdefault(key(v), [0., 0., 0., 0, 0.])
            w = M @ v.co; g[0] += w.x; g[1] += w.y; g[2] += w.z; g[3] += 1
            g[4] = max(g[4], fa.data[i].value if fa else 1.)
        pts = []
        for k in sorted(groups):
            g = groups[k]; from mathutils import Vector
            p = world_to_camera_view(sc, cam, Vector((g[0]/g[3], g[1]/g[3], g[2]/g[3])))
            pts.append([p.x * W, (1 - p.y) * H, p.z, g[4]])
        fr[n] = {"pts": pts, "scale": list(o.matrix_world.to_scale())}
    res["frames"][f] = fr
json.dump(res, open(os.environ['OUT'], 'w'))
print("PROJ OK", len(names))
