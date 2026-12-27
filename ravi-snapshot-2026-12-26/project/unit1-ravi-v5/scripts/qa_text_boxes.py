import bpy, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene; cam = sc.camera
OUT = sys.argv[sys.argv.index('--') + 1]
T = {'B001 | Words | enamel': 140, 'B001 | Numbers | enamel': 140, 'B002 | English | enamel': 300, 'B003 | First numbers | enamel': 420,
     'B007 | LANGUAGE MODELS': None, 'B007 | Google': None, 'B001 | LLM': 140}
res = {}
for n, f in T.items():
    o = bpy.data.objects[n]
    if f is None:
        # find a frame where it is fully visible: max world scale
        best = None
        for g in range(1, sc.frame_end + 1, 3):
            sc.frame_set(g); s = o.matrix_world.to_scale().length
            if best is None or s > best[0] + 1e-6: best = (s, g)
        f = best[1] + 15
    sc.frame_set(f)
    pts = [world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
    xs = [p.x * 1280 for p in pts]; ys = [(1 - p.y) * 720 for p in pts]
    # glyph height: text in local x/y plane; measure projected height of local Y extent at the box centre
    bb = [Vector(c) for c in o.bound_box]; mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))); mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    c = (mn + mx) / 2
    a = world_to_camera_view(sc, cam, o.matrix_world @ Vector((c.x, mn.y, c.z))); b = world_to_camera_view(sc, cam, o.matrix_world @ Vector((c.x, mx.y, c.z)))
    res[n] = dict(frame=f, box=[round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))], glyph_px=round(abs(a.y - b.y) * 720, 1), body=o.data.body)
json.dump(res, open(OUT, 'w'), indent=1); print('TB OK')
