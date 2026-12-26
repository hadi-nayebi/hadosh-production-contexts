"""Objective scene QA for v5: on-screen strings, label screen boxes at rest, flight clipping (BVH overlap), safe areas."""
import bpy, json, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; cam = sc.camera; W, H = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()
res = {'texts': {}, 'labels': {}, 'clips': {}}
for o in sc.objects:
    if o.type == 'FONT': res['texts'][o.name] = o.data.body
def screen_box(o, f):
    sc.frame_set(f); dg.update()
    pts = []
    for ch in [o] + list(o.children_recursive):
        if ch.type not in ('MESH', 'FONT', 'CURVE'): continue
        for c in ch.bound_box:
            v = world_to_camera_view(sc, cam, ch.matrix_world @ Vector(c)); pts.append((v.x * W, (1 - v.y) * H))
    if not pts: return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))]
def bvh(o):
    oe = o.evaluated_get(dg)
    try: me = oe.to_mesh()
    except Exception: return None
    if me is None or not len(me.polygons): oe.to_mesh_clear(); return None
    me.transform(o.matrix_world)
    t = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [p.vertices[:] for p in me.polygons]); oe.to_mesh_clear(); return t
LAB = ['B001 | Words', 'B001 | Numbers', 'B002 | English', 'B003 | First numbers', 'B007 | On the back bench']
for n in LAB:
    o = bpy.data.objects[n]; L, cf = int(o['launch_frame']), list(o['contact_frames'])
    res['labels'][n] = dict(launch=L, contacts=cf, rest_box=screen_box(o, cf[-1] + 2),
                            flight_boxes={f: screen_box(o, f) for f in range(L, cf[0] + 1)})
    hits = {}
    parts = [o] + [c for c in o.children_recursive if c.type in ('MESH', 'FONT', 'CURVE')]
    for f in range(L + 2, cf[-1] + 1):   # skip first 2 frames (born inside the source on purpose)
        sc.frame_set(f); dg.update()
        mine = [t for t in (bvh(p) for p in parts) if t]
        if not mine: continue
        for other in sc.objects:
            if other in parts or other.type not in ('MESH',) or other.hide_render: continue
            if other.evaluated_get(dg).matrix_world.to_scale().length < 1e-3: continue
            # cheap bbox reject
            ob_box = [other.matrix_world @ Vector(c) for c in other.bound_box]
            sbox = [p.matrix_world @ Vector(c) for p in parts for c in p.bound_box]
            if any(max(v[i] for v in sbox) < min(v[i] for v in ob_box) or min(v[i] for v in sbox) > max(v[i] for v in ob_box) for i in range(3)): continue
            t2 = bvh(other)
            if t2 and any(m.overlap(t2) for m in mine): hits.setdefault(other.name, []).append(f)
    res['clips'][n] = hits
json.dump(res, open(OUT, 'w'), indent=1); print('QA OK')
