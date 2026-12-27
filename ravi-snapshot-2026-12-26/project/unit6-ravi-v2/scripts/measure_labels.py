# blender -b <blend> -P measure_labels.py -- out.json f1 f2 ...
# For every visible FONT object at each frame: tall-letter px (ascender/cap height), x-height px,
# screen bbox (px), alpha, and whether it is inside title-safe (kit style.TITLE_SAFE).
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import style
a = sys.argv[sys.argv.index('--') + 1:]
out, frames = a[0], [int(x) for x in a[1:]]
s = bpy.context.scene; cam = s.camera; W, H = s.render.resolution_x, s.render.resolution_y
# per-font metrics from temporary text (not saved)
metrics = {}
def font_metrics(font):
    if font.name in metrics: return metrics[font.name]
    res = {}
    for key, word in (('asc', 'hbd'), ('cap', 'HBE'), ('x', 'xou'), ('desc', 'xpg')):
        cu = bpy.data.curves.new('_m', 'FONT'); cu.body = word; cu.font = font; cu.size = 1.0
        cu.align_y = 'TOP_BASELINE'
        ob = bpy.data.objects.new('_m', cu); s.collection.objects.link(ob)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
        ys = [v.co.y for v in me.vertices]
        res[key] = (max(ys), min(ys))
        ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    m = dict(asc=res['asc'][0], cap=res['cap'][0], x=res['x'][0], desc=-res['desc'][1])
    metrics[font.name] = m; return m
fonts = {o.name: o.data.font for o in s.objects if o.type == 'FONT'}
for n, f in fonts.items(): font_metrics(f)
def px(p):
    c = w2c(s, cam, p); return Vector((c.x * W, (1 - c.y) * H)), c.z
sx0, sy0, sx1, sy1 = style.safe_box('title') if hasattr(style, 'safe_box') else (0, 0, W, H)
res = {'safe_title': [sx0, sy0, sx1, sy1], 'fonts': metrics, 'frames': {}}
for f in frames:
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    camup = (cam.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    rows = []
    for o in s.objects:
        if o.type != 'FONT': continue
        ev = o.evaluated_get(dg)
        al = ev.color[3]; sc = ev.matrix_world.to_scale().length / 3 ** .5
        if al < 0.03 or sc < 1e-4 or ev.hide_render: continue
        me = ev.to_mesh(); pts = [px(ev.matrix_world @ v.co) for v in me.vertices]
        ly = [v.co.y for v in me.vertices]; lh = (max(ly) - min(ly)) if ly else 0; ev.to_mesh_clear()
        if not pts: continue
        xs = [p[0].x for p in pts]; ys = [p[0].y for p in pts]
        # px per world unit along the text's own local up axis at its origin
        org = ev.matrix_world.translation; up = (ev.matrix_world.to_3x3() @ Vector((0, 1, 0)))
        p0, _ = px(org); p1, _ = px(org + up * 1e-3)
        ppl = (p1 - p0).length / 1e-3          # px per LOCAL unit (includes object scale)
        m = metrics[o.data.font.name]; size = o.data.size
        tl = size * (m['cap'] if any(c.isupper() for c in o.data.body) else m['asc'])
        tall = (max(ys) - min(ys)) * tl / lh if lh else 0   # ascender/cap-height equivalent, from the on-screen box
        bb = [min(xs), min(ys), max(xs), max(ys)]
        rows.append(dict(name=o.name, body=o.data.body, font=o.data.font.name, alpha=round(al, 3), scale=round(sc, 5),
                         tall_px=round(tall, 1), x_px=round(ppl * size * m['x'], 1), bbox=[round(v, 1) for v in bb],
                         in_title_safe=bb[0] >= sx0 and bb[1] >= sy0 and bb[2] <= sx1 and bb[3] <= sy1))
    res['frames'][f] = rows
json.dump(res, open(out, 'w'), indent=1)
print('MEASURED', len(frames))
