"""Is the LANGUAGE MODELS sign inside the Unit 3 camera view at any frame? (bbox projection; occlusion not modelled)
blender -b Picture-03.blend -t 1 -P sign_visibility.py -- OUT.json"""
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out = sys.argv[sys.argv.index('--') + 1]
s = bpy.context.scene
txt = [o for o in s.objects if o.type == 'FONT' and 'LANGUAGE' in o.data.body]
def top(o):
    while o.parent and 'sign' in (o.parent.name.lower()): o = o.parent
    return o
objs = set()
for t in txt:
    objs.add(t)
    p = t.parent
    while p: objs.add(p); p = p.parent
res = dict(text_objects=[t.name for t in txt], hide_render=[t.hide_render for t in txt], frames_in_view=[], samples=[])
mesh_like = [o for o in objs if o.type in ('FONT', 'MESH')]
for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    inside = False; best = None
    for o in mesh_like:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            p = world_to_camera_view(s, s.camera, w)
            if p.z > 0 and -0.0 <= p.x <= 1.0 and 0.0 <= p.y <= 1.0 and o.visible_get(): inside = True
            if best is None or p.y < best: best = p.y
    if inside: res['frames_in_view'].append(f)
    if f % 100 == 1: res['samples'].append([f, round(best, 3) if best is not None else None])
json.dump(res, open(out, 'w'), indent=1)
print('SIGN', res['text_objects'], 'IN VIEW', len(res['frames_in_view']))
