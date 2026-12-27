"""Choice variant of apply_label_standard.py: axis CAPS 16 px / boat lowercase 20 px,
SMALLER upright. Starts from a COPY of Picture-03-labelstd.blend (axis 24 / boat 16,
colours and nudges already applied), so it only rescales: boats x20/16, axis x16/24.
Colours, key times and kit defaults are untouched. Nudges (px) as JSON argv, labels only."""
import bpy, sys, json, mathutils
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
out = sys.argv[sys.argv.index('--')+1]
NUDGE = json.loads(sys.argv[sys.argv.index('--')+2]) if len(sys.argv) > sys.argv.index('--')+2 else {}
sc = bpy.context.scene; cam = sc.camera; F = 2700; sc.frame_set(F)
BOAT_K, AXIS_K = 20/16, 16/24
FOCUS = {'canoe', 'kayak'}
def proj(p):
    v = w2c(sc, cam, p); return Vector((v.x*1280, (1-v.y)*720))
def ppu_up(o):
    p = o.matrix_world.translation
    up = (o.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    return (proj(p+up*0.1)-proj(p)).length*10
def extent(m):
    s = m.matrix_world.to_scale(); me = m.data
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    return (max(xs)-min(xs))*abs(s.x), (max(ys)-min(ys))*abs(s.y)
def set_extent(m, W, H):   # same as apply_label_standard.py
    s = m.matrix_world.to_scale(); me = m.data
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    dw = (W/s.x)/2-(max(xs)-min(xs))/2; dh = (H/s.y)/2-(max(ys)-min(ys))/2
    for v in me.vertices:
        v.co.x += dw if v.co.x > 1e-6 else (-dw if v.co.x < -1e-6 else 0)
        v.co.y += dh if v.co.y > 1e-6 else (-dh if v.co.y < -1e-6 else 0)
    me.update()
log = []
for b in [o.name.split('| ')[1] for o in bpy.data.objects if o.name.startswith('Word | ')]:
    root = bpy.data.objects['Word | '+b]
    ink = [c for c in root.children if c.type == 'FONT'][0]
    gl = bpy.data.objects['Glaze | '+b]; rim = bpy.data.objects['Rim | '+b]
    sc.frame_set(F); bpy.context.view_layer.update()
    W, H = extent(gl); bw = (3 if b in FOCUS else 2)/ppu_up(ink)
    ink.scale = tuple(v*BOAT_K for v in ink.scale)
    set_extent(gl, W*BOAT_K, H*BOAT_K)
    set_extent(rim, W*BOAT_K+2*bw, H*BOAT_K+2*bw)
    log.append(dict(boat=b, card_w=round(W*BOAT_K, 3)))
for t in ('SIZE', 'EARLIER', 'RECENT'):
    tag = bpy.data.objects['Tag | '+t]
    tag.delta_scale = tuple(v*AXIS_K for v in tag.delta_scale)
    log.append(dict(axis=t, delta_scale=round(tag.delta_scale.x, 3)))
sm = bpy.data.objects['Ink | smaller']
sm.delta_scale = tuple(v*AXIS_K for v in sm.delta_scale)
sm.data.shear = -0.20   # counter the tray-perspective slant so it reads upright on screen
log.append(dict(axis='SMALLER', delta_scale=round(sm.delta_scale.x, 3), shear=sm.data.shear))
for name, (dx, dy) in NUDGE.items():   # same nudge code as apply_label_standard.py
    o = bpy.data.objects[name]; p = o.matrix_world.translation; a = proj(p)
    px = (proj(p+Vector((0.1, 0, 0)))-a)*10; py = (proj(p+Vector((0, 0.1, 0)))-a)*10
    Mx = mathutils.Matrix(((px.x, py.x), (px.y, py.y))); w = Mx.inverted() @ Vector((dx, dy))
    P = (o.parent.matrix_world @ o.matrix_parent_inverse).inverted().to_3x3() if o.parent else mathutils.Matrix.Identity(3)
    o.delta_location = Vector(o.delta_location)+P @ Vector((w.x, w.y, 0))
    log.append(dict(nudge=name, px=(dx, dy)))
sc.frame_set(F); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
boxes = {}
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name.startswith('Rim |') or o.name.endswith('| enamel')) and not o.hide_render:
        oe = o.evaluated_get(dg); pts = [proj(oe.matrix_world @ Vector(c)) for c in oe.bound_box]
        bx = (min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts))
        if bx[2]-bx[0] > 3: boxes[o.name] = [round(v) for v in bx]
ks = sorted(boxes); tight = []
for i, a in enumerate(ks):
    for c in ks[i+1:]:
        A, B = boxes[a], boxes[c]
        g = max(B[0]-A[2], A[0]-B[2], B[1]-A[3], A[1]-B[3])
        if g < 6: tight.append((a, c, g))
json.dump(dict(log=log, boxes=boxes, tight=tight), open(out+'.json', 'w'), indent=1)
print('BOXES', json.dumps(boxes))
print('TIGHT', tight)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
