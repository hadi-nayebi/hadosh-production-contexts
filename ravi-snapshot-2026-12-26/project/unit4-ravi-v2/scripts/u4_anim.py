# Unit 4 v2 items 12-14 (PACKAGE.md), at v1-retimed frames (pauses applied afterwards).
# 12: axis lines glow in turn, peaking on "size"@1094, "history"@1108, "speed"@1133, same bump
#     profile as the amber glow on "close"@1058 (measured from Map | houseboat | line | glow C6).
# 13: houseboat lifts on "home"@1216, settles with three shrinking bounces (contacts +0/+9/+15/+19).
# 14: underline grows under SPEED on "purpose"@1527, sweeps to the empty fourth slot, holds under
#     the "?" as it grows @1587-1597, shrinks as it lands, regrows with the others @1757.
# blender -b IN.blend -P u4_anim.py -- OUT.blend
import bpy, sys, json
from mathutils import Vector
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
def lin(h):
    a = [int(h.strip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in a]
PROFILE = {-5: 0, -4: 0, -3: .157, -2: .528, -1: .843, 0: 1, 1: 1, 2: 1, 3: .927, 4: .74, 5: .50, 6: .259, 7: .074, 8: 0, 9: 0}
log = {}
# ---- 12: axis glows. Size/history share one material: split it so they glow separately.
hist = bpy.data.objects['Principal measure.001']
hm = hist.material_slots[0].material.copy(); hm.name = 'Speed grid | History axis'
if hm.node_tree.animation_data and hm.node_tree.animation_data.action:
    hm.node_tree.animation_data.action = hm.node_tree.animation_data.action.copy()
hist.material_slots[0].material = hm
AXES = [('size', bpy.data.objects['Principal measure'].material_slots[0].material, '#2FA8A0', 1094),
        ('history', hm, '#6FA8D8', 1108),
        ('speed', bpy.data.objects['Spindle | inlay'].material_slots[0].material, '#9663D6', 1133)]  # bright tint of reserved SPEED violet #5B2A86 (was orange #E07B2A; recoloured Dec 23 17:24 review)
for name, mat, hexcol, peak in AXES:
    node = mat.node_tree.nodes['Glow']; inp = node.inputs[0]
    sc.frame_set(1095); bpy.context.view_layer.update()
    base = list(inp.default_value[:3])
    add = [v * (3.4 if name == 'history' else 2.2) for v in lin(hexcol)]
    for off, k in PROFILE.items():
        inp.default_value = [base[i] + add[i] * k for i in range(3)] + [1.0]
        inp.keyframe_insert('default_value', frame=peak + off)
    for c in mat.node_tree.animation_data.action.fcurves:
        if c.data_path == 'nodes["Glow"].inputs[0].default_value':
            for kp in c.keyframe_points:
                if peak - 5 <= kp.co.x <= peak + 9: kp.interpolation = 'BEZIER'
    log['glow_' + name] = dict(mat=mat.name, base=[round(v, 3) for v in base], peak=peak,
                               peak_rgb=[round(base[i] + add[i], 3) for i in range(3)])
# ---- 13: houseboat lift + three bounces
boat = bpy.data.objects['Fleet | Houseboat.001']
sc.frame_set(1216); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
ev = boat.evaluated_get(dg)
zs = [(boat.matrix_world @ Vector(c)).z for c in ev.bound_box]
height = max(zs) - min(zs); lift = 0.18 * height
parent3 = boat.parent.matrix_world.to_3x3()
step = parent3.inverted() @ Vector((0, 0, 1))          # delta_location for 1 world unit up
apex, contact = 1216, 1222
arcs = [(1213, apex, contact, 1.0), (contact, contact + 4.5, contact + 9, 0.45),
        (contact + 9, contact + 12, contact + 15, 0.20), (contact + 15, contact + 17, contact + 19, 0.08)]
def y_at(f):
    for a, p, b, h in arcs:
        if a <= f <= b:
            t = (f - p) / (p - a) if f <= p else (f - p) / (b - p)
            return lift * h * max(0.0, 1 - t * t)
    return 0.0
for f in range(1210, contact + 22):
    boat.delta_location = step * y_at(f)
    boat.keyframe_insert('delta_location', frame=f)
for c in boat.animation_data.action.fcurves:
    if c.data_path == 'delta_location':
        for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
log['home'] = dict(boat_height=round(height, 4), lift=round(lift, 4), apex=apex, contacts=[contact, contact + 9, contact + 15, contact + 19])
# ---- 14: underline sweep to the fourth slot
reg = bpy.data.objects['Coordinate register']
src = bpy.data.objects['Indicator | SPEED']
sc.frame_set(1463); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
ev = src.evaluated_get(dg)
xs = [(src.matrix_world @ Vector(c)).x for c in ev.bound_box]
ind_w = max(xs) - min(xs)
reg_sx = reg.matrix_world.to_scale().x
kx = min(1.0, 0.38 * reg_sx / ind_w) if ind_w > 0 else 1.0
empty = bpy.data.objects.new('B046 | FOURTH underline', None)
sc.collection.objects.link(empty); empty.parent = reg; empty['lesson'] = 4
empty.location = (0.654, -0.105, 0.031)
und = bpy.data.objects.new('Indicator | FOURTH', src.data)
sc.collection.objects.link(und); und.parent = empty; und.location = (0, 0, 0); und['lesson'] = 4; und.rotation_euler = src.rotation_euler
und.data = src.data.copy()
mat = src.material_slots[0].material.copy(); mat.name = 'Cue | FOURTH'
und.material_slots[0].material = mat
for f, k in ((1524, 0), (1532, 1), (1590, 1), (1597, 0), (1757, 0), (1765, 1)):
    empty.scale = (kx * k, k, k); empty.keyframe_insert('scale', frame=f)
for f, x in ((1524, 0.654), (1532, 0.654), (1548, 0.933), (1765, 0.933)):
    empty.location = (x, -0.105, 0.031); empty.keyframe_insert('location', frame=f)
log['underline'] = dict(indicator_w=round(ind_w, 4), reg_sx=round(reg_sx, 3), kx=round(kx, 3))
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
print('ANIM', json.dumps(log))
