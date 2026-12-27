"""Unit 2 v1 label QA, scene side: every lesson text object that is ever visible on screen.
For each: text body, frames visible (new numbering), the frame where it is largest/settled, screen box, glyph height px
(projected height of the text's local Y extent at the box centre, same method as Unit 1 qa_text_boxes.py).
blender -b Picture-02-Ravi-v1.blend -P qa_labels_scene.py -- out.json"""
import bpy, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera
OUT = sys.argv[sys.argv.index('--') + 1]
def visible(o):
    x = o
    while x:
        if x.hide_render: return False
        x = x.parent
    return o.matrix_world.to_scale().x > .5
fonts = [o for o in bpy.data.objects if o.type == 'FONT' and not o.get('background') and o.name in sc.objects]
res = {}
for f in range(1, sc.frame_end + 1, 2):
    sc.frame_set(f)
    for o in fonts:
        if not visible(o): continue
        bb = [Vector(c) for c in o.bound_box]
        pts = [w2c(sc, cam, o.matrix_world @ v) for v in bb]
        if any(p.z <= 0 for p in pts): continue
        xs = [p.x * 1280 for p in pts]; ys = [(1 - p.y) * 720 for p in pts]
        if max(xs) < 0 or min(xs) > 1280 or max(ys) < 0 or min(ys) > 720: continue
        # alpha of its material (dissolves) - skip fully transparent
        mn = Vector([min(v[i] for v in bb) for i in range(3)]); mx = Vector([max(v[i] for v in bb) for i in range(3)]); c = (mn + mx) / 2
        a = w2c(sc, cam, o.matrix_world @ Vector((c.x, mn.y, c.z))); b = w2c(sc, cam, o.matrix_world @ Vector((c.x, mx.y, c.z)))
        gp = abs(a.y - b.y) * 720
        r = res.setdefault(o.name, dict(body=o.data.body, frames=[], best=None))
        r['frames'].append(f)
        box = [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))]
        if r['best'] is None or gp > r['best']['glyph_px'] + .05:
            r['best'] = dict(frame=f, box=box, glyph_px=round(gp, 1))
        r['min_glyph_px_settled'] = None
for n, r in res.items():
    fr = r['frames']; r['first'] = fr[0]; r['last'] = fr[-1]; r['n_frames'] = len(fr) * 2; del r['frames']
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False); print('LABELS', len(res))
