"""W4 apply: on the word 'both' ("Yet both are boats.", Unit 3 original frame P=2913) the CANOE and
HOVERCRAFT arrowheads (Arrowhead.005, Arrowhead.011 only; not shafts, not pins) pulse together with the
same warm-amber glow W3 puts on the galleon arrow.
Run: blender -b X.blend -P apply.py   (saves in place)

Same mechanism as W3 (Unit 3 renders through opening/fast, which reads only nodes Glow/Body/Bounce):
each arrowhead gets its own copy of 'Map | <boat> | line' with its own copied node-tree action, and the
extra emission s(f)*amber is folded into the Bounce emission colour:
  Bounce.color(f) = line(f) + s(f)/0.36*amber, strength stays 0.36 -> emitted = 0.36*line(f) + s(f)*amber
s: 0 @2907, PEAK @2913, PEAK @2919, 0 @2927 (Unit 2 warm-focus envelope, Bezier auto-clamped), PEAK=1.0 (W3).
W4-specific: the existing teal->neutral Bounce colour ramp starts at 2923, inside the glow window, so
line(f) is evaluated per frame from the ORIGINAL curve and the bake runs every frame 2906..2943 (up to,
not including, the ramp's end key at 2944). Every whole frame of the ramp is therefore unchanged except
for the added amber; Body curves and Bounce strength are untouched.
Idempotent: if the W4 materials exist, slots are restored and the copies rebuilt from the originals."""
import bpy, json
PEAK = 1.0; P = 2913; AMBER = (0.922, 0.521, 0.125)
ENV = [(P - 6, 0.0), (P, PEAK), (P + 6, PEAK), (P + 14, 0.0)]
BAKE = range(P - 7, 2944)          # 2906..2943 inclusive; 2944 = original ramp end key, left as is
TARGETS = [("Arrowhead.005", "canoe"), ("Arrowhead.011", "hovercraft")]

tmp = bpy.data.actions.new("W4 tmp envelope"); env = tmp.fcurves.new("x")
for f, v in ENV:
    k = env.keyframe_points.insert(f, v); k.interpolation = 'BEZIER'
    k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
env.update()
def s(f):
    return max(0.0, env.evaluate(f)) if ENV[0][0] <= f <= ENV[-1][0] else 0.0

for obj_name, boat in TARGETS:
    SRC = f"Map | {boat} | line"; NEW = f"Map | {boat} | head glow W4"
    ACT = f"Shader NodetreeAction | {boat} head glow W4"
    src = bpy.data.materials[SRC]; obj = bpy.data.objects[obj_name]
    old = bpy.data.materials.get(NEW)
    if old:
        for sl in obj.material_slots:
            if sl.material == old: sl.material = src
        bpy.data.materials.remove(old)
    if bpy.data.actions.get(ACT): bpy.data.actions.remove(bpy.data.actions[ACT])
    assert obj.data.users == 1, obj_name + " mesh is shared; slot change would leak"
    new = src.copy(); new.name = NEW
    newact = src.node_tree.animation_data.action.copy(); newact.name = ACT
    if new.node_tree.animation_data is None: new.node_tree.animation_data_create()
    new.node_tree.animation_data.action = newact
    hit = False
    for sl in obj.material_slots:
        if sl.material == src: sl.material = new; hit = True
    assert hit, obj_name + " does not use " + SRC
    p = new.node_tree.nodes["Bounce"].inputs["Strength"].default_value
    assert abs(p - 0.36) < 1e-6, p
    orig = sorted([fc for fc in src.node_tree.animation_data.action.fcurves
                   if fc.data_path == 'nodes["Bounce"].inputs[0].default_value'], key=lambda c: c.array_index)
    curves = sorted([fc for fc in newact.fcurves
                     if fc.data_path == 'nodes["Bounce"].inputs[0].default_value'], key=lambda c: c.array_index)
    assert len(curves) == 4 and len(orig) == 4
    for fc, ofc in zip(curves[:3], orig[:3]):
        i = fc.array_index
        line = {f: ofc.evaluate(f) for f in BAKE}
        for f in BAKE:
            k = fc.keyframe_points.insert(f, line[f] + s(f) / p * AMBER[i], options={'FAST'})
            k.interpolation = 'LINEAR'
        fc.update()
    new["w4_glow"] = json.dumps({"peak": PEAK, "color": AMBER, "P": P, "keys": [e[0] for e in ENV],
                                 "bounce_strength": p, "bake": [BAKE.start, BAKE.stop - 1]})

bpy.data.actions.remove(tmp)
bpy.ops.wm.save_mainfile()
print("W4 APPLIED")
