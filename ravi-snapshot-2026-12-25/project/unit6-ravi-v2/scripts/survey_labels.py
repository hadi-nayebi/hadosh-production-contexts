# survey: per FONT object median tall px, visible frame range, worst title-safe overflow; and line objects whose
# far end (origin + rot @ (0,0,scale.z)) lies within 30 px of the label bbox (leaders), sampled every STEP frames.
import bpy, sys, json, statistics
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
a = sys.argv[sys.argv.index('--') + 1:]
out, STEP = a[0], int(a[1])
s = bpy.context.scene; cam = s.camera; W, H = s.render.resolution_x, s.render.resolution_y
SX0, SY0, SX1, SY1 = 64, 36, 1216, 684
def px(p):
    c = w2c(s, cam, p); return Vector((c.x * W, (1 - c.y) * H))
lines = [o for o in s.objects if o.type == 'MESH' and ('leader' in o.name.lower() or o.name in ('To mean', 'Source', 'Houseboat tip', 'Voyage pointer', 'Home tie 0'))]
info = {}
for f in range(1, s.frame_end + 1, STEP):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for o in s.objects:
        if o.type != 'FONT': continue
        ev = o.evaluated_get(dg)
        if ev.color[3] < 0.5 or ev.matrix_world.to_scale().length < 1e-4 * 1.7: continue
        me = ev.to_mesh(); pts = [px(ev.matrix_world @ v.co) for v in me.vertices]; ev.to_mesh_clear()
        if not pts: continue
        xs = [p.x for p in pts]; ys = [p.y for p in pts]
        d = info.setdefault(o.name, dict(body=o.data.body, frames=[], h=[], over=[0, 0, 0, 0], leaders={}, users=o.data.users))
        d['frames'].append(f); d['h'].append(max(ys) - min(ys))
        ov = [SX0 - min(xs), SY0 - min(ys), max(xs) - SX1, max(ys) - SY1]
        d['over'] = [max(x, y) for x, y in zip(d['over'], ov)]
        for l in lines:
            el = l.evaluated_get(dg)
            if el.color[3] < 0.3: continue
            m = el.matrix_world; end = px(m @ Vector((0, 0, 1))); org = px(m.translation)
            for nm, e in (('end', end), ('org', org)):
                dx = max(min(xs) - e.x, 0, e.x - max(xs)); dy = max(min(ys) - e.y, 0, e.y - max(ys))
                if (dx * dx + dy * dy) ** .5 < 30: d['leaders'][l.name + ':' + nm] = d['leaders'].get(l.name + ':' + nm, 0) + 1
for n, d in info.items():
    d['f0'], d['f1'] = min(d['frames']), max(d['frames']); d['h_med'] = round(statistics.median(d['h']), 1)
    d['over'] = [round(x, 1) for x in d['over']]; del d['frames'], d['h']
json.dump(info, open(out, 'w'), indent=1)
print('SURVEY', len(info))
