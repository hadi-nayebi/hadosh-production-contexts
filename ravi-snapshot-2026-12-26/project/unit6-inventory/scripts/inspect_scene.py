"""Inspect Unit 2 scene: actor groups, hierarchy, text bodies, screen positions, per-group animated intervals.
blender -b Picture-02.blend -P inspect_scene.py -- OUT.json"""
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
out = sys.argv[sys.argv.index('--')+1]
s = bpy.context.scene
F0, F1 = 1, s.frame_end
def root(o):
    # nearest ancestor (or self) whose name starts with 'B0' ; else top ancestor
    c = o; best = None
    while c:
        if c.name.startswith('B0') or c.name.startswith('B1') or c.name.startswith('B2'): best = c
        c = c.parent
    if best: return best.name
    c = o
    while c.parent: c = c.parent
    return c.name
objs = {}
for o in s.objects:
    objs[o.name] = dict(type=o.type, parent=o.parent.name if o.parent else None, root=root(o),
        lesson=o.get('lesson'), background=bool(o.get('background')),
        body=(o.data.body if o.type == 'FONT' else None),
        hide_render=o.hide_render)
# animated intervals per object
anim = {}
for o in s.objects:
    ad = o.animation_data
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        vals = [fc.evaluate(f) for f in range(F0, F1+1)]
        ch = [F0+i for i in range(1, len(vals)) if abs(vals[i]-vals[i-1]) > 1e-6]
        if not ch: continue
        iv = []
        for f in ch:
            if iv and f - iv[-1][1] <= 1: iv[-1][1] = f
            else: iv.append([f-1, f])
        anim.setdefault(o.name, []).append(dict(path=fc.data_path, index=fc.array_index, iv=iv,
            v=[round(vals[a-1], 4) for a, b in iv] + [round(vals[iv[-1][1]-1], 4)]))
# screen positions of roots at sample frames
cam = s.camera
pos = {}
roots = sorted({v['root'] for v in objs.values()})
samples = list(range(1, F1+1, 10))
for f in samples:
    s.frame_set(f)
    for r in roots:
        o = s.objects.get(r)
        if not o: continue
        co = world_to_camera_view(s, cam, o.matrix_world.translation)
        sc = o.matrix_world.to_scale()
        pos.setdefault(r, []).append([f, round(co.x, 3), round(1-co.y, 3), round(max(sc), 3), bool(o.visible_get())])
json.dump(dict(objects=objs, anim=anim, pos=pos), open(out, 'w'), indent=0)
print('OBJ', len(objs), 'ANIM', len(anim), 'ROOTS', len(roots))
