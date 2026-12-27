# Swap Unit 5's B040 print (photo 02) for the re-exposure from the faded Unit 4 v4. Does not save;
# run before bake_u5.py in the same Blender session (-P swap_b040.py -P bake_u5.py).
import bpy, os, hashlib
png = os.environ['B040_PNG']
old = bpy.data.images['B040-exposure.png']
new = bpy.data.images.load(png, check_existing=False); new.pack()
old.user_remap(new); name = old.name; bpy.data.images.remove(old); new.name = name
assert new.packed_file.data == open(png, 'rb').read()
print('B040 SWAPPED', name, hashlib.sha256(new.packed_file.data).hexdigest()[:16], list(new.size))

# Refit the five photo-02 example underlines to the new print's cards (same method as
# unit5-ravi-v2/photo02fix/fix.py step 4). New cards measured in B040-exposure-v3.png and mapped to
# Unit 5 screen px through each card's old png->screen span (see build-final/NOTES.md).
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
import json
sc = bpy.context.scene
cards = {'runabout': (282.2, 417.3), 'yacht': (900.7, 999.3), 'galleon': (868.1, 983.1), 'cutter': (732.5, 838.1), 'speedboat': (699.5, 843.2)}
def bbox(o, f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); eo = o.evaluated_get(dg)
    pts = [w2c(sc, sc.camera, eo.matrix_world @ Vector(c)) for c in eo.bound_box]
    xs = [p.x * 1280 for p in pts]; ys = [(1 - p.y) * 720 for p in pts]; return min(xs), min(ys), max(xs), max(ys)
ul = {}
for b, (cx0, cx1) in cards.items():
    o = bpy.data.objects['Print example ' + b]
    fcs = {fc.array_index: fc for fc in o.animation_data.action.fcurves if fc.data_path == 'scale'}
    pk = int(round(max(fcs[0].keyframe_points, key=lambda kp: kp.co.y).co.x))
    b0 = bbox(o, pk)
    ax = max(range(3), key=lambda i: o.dimensions[i])
    fac = (cx1 - cx0) / (b0[2] - b0[0])
    for kp in fcs[ax].keyframe_points: kp.co.y *= fac; kp.handle_left.y *= fac; kp.handle_right.y *= fac
    fcs[ax].update()
    b1 = bbox(o, pk)
    dpx = ((cx0 + cx1) / 2) - ((b1[0] + b1[2]) / 2)
    if abs(dpx) > 0.2:
        cam = sc.camera; right = cam.matrix_world.to_quaternion() @ Vector((1, 0, 0))
        p0 = w2c(sc, cam, o.matrix_world.translation); p1 = w2c(sc, cam, o.matrix_world.translation + right * 0.001)
        ppu = (p1.x - p0.x) * 1280 / 0.001
        if o.parent is None: o.location += right * (dpx / ppu)
        else: o.location += (o.parent.matrix_world.inverted().to_3x3() @ right) * (dpx / ppu)
    b2 = bbox(o, pk)
    ul[b] = dict(peak=pk, factor=round(fac, 4), before=[round(v, 1) for v in b0], after=[round(v, 1) for v in b2], card=[cx0, cx1])
sc.frame_set(1)
print('UNDERLINES', json.dumps(ul))
