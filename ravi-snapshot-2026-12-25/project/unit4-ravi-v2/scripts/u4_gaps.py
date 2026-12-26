# Card/pill screen boxes and min gaps at frames; title-safe check. blender -b SCENE -P u4_gaps.py -- OUT.json f1 f2 ...
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
A = sys.argv[sys.argv.index('--') + 1:]; out = A[0]; frames = [int(x) for x in A[1:]]
sc = bpy.context.scene
def proj(p): v = w2c(sc, sc.camera, p); return Vector((v.x * 1280, (1 - v.y) * 720))
res = {}
for f in frames:
    sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bx = {}
    for o in sc.objects:
        if o.type == 'MESH' and (o.name.startswith('Rim |') or o.name.endswith('| enamel')) and not o.name.startswith('Clear plate'):
            oe = o.evaluated_get(dg)
            if oe.hide_render or oe.matrix_world.to_scale().length < 1e-3: continue
            pts = [proj(oe.matrix_world @ Vector(c)) for c in oe.bound_box]
            b4 = (min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))
            if b4[2] - b4[0] > 3: bx[o.name] = [round(v) for v in b4]
    ks = sorted(bx); tight = []
    for i, a in enumerate(ks):
        for c in ks[i + 1:]:
            P, Q = bx[a], bx[c]; g = max(Q[0] - P[2], P[0] - Q[2], Q[1] - P[3], P[1] - Q[3])
            if g < 6: tight.append((a, c, g))
    unsafe = [k for k, b in bx.items() if b[0] < 64 or b[2] > 1216 or b[1] < 36 or b[3] > 684]
    res[f] = dict(boxes=bx, tight=tight, unsafe=unsafe)
    print('F', f, 'n', len(bx), 'TIGHT', tight, 'UNSAFE', unsafe)
json.dump(res, open(out, 'w'), indent=1)
