"""C2 contrast fix = W4b apply with a DEEP HONEY colour (#B16D19, same hue family as kit HONEY #E69F37) so the heads
render ~sRGB 168,108,28 (~3.5:1 on cream) instead of 209,150,57 (2.0:1). Everything else identical to W4b:
same material/action names, mechanism, keys and timing.

Original W4b doc:
W4b apply (supersedes W4's amber glow): on the word "both" ("Yet both are boats.", Unit 3 original
frame P=2913) the CANOE and HOVERCRAFT arrowheads (Arrowhead.005, Arrowhead.011 only; not shafts, not pins)
turn ONE matching colour, kit HONEY #E69F37, using Unit 2's colour-change mechanism (Body + Bounce colour
keys, 10-frame ramp 2913->2923). They hold HONEY, then ride the existing neutral return so both heads land
on the same neutral as before at 2944.
Run: blender -b X.blend -P apply.py   (saves in place)

Mechanism / values
- Each arrowhead gets its own copy of 'Map | <boat> | line' with its own copied node-tree action (shaft and
  pin keep the original material, so they are untouched).
- All Unit 3 Map/Fleet ramps key Bounce colour == Body colour (checked on every keyed pair), strength 0.36.
  So Bounce = Body = HONEY_lin. Renderer opening/fast reads only Body/Bounce: fill = 0.36*Bounce,
  direct = (.91355,.8497,.7492)*Body*sun. Same relationship as every other Map colour.
- Easing = the original 2923->2944 ramp's own normalised curve u(f) (Bezier, auto handles):
  2913..2923  v = teal + (HONEY - teal) * u(2923 + (f-2913)*21/10)   (same shape, compressed to 10 f)
  2923..2944  v = HONEY + (neutral - HONEY) * u(f)                     (rides the original return)
  baked per whole frame as LINEAR keys 2913..2943; the 2944 key is the original one.
- All original keys in the copied curves get FREE handles at their current coordinates first, so inserting
  keys cannot re-shape any segment outside 2913..2944 (verified: curves identical on every frame 1..4084
  outside 2914..2943).
Idempotent: removes W4 / W4b copies first and restores the original slot material."""
import bpy, json, sys, os
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender'))
from kit import style
P, END_IN, END = 2913, 2923, 2944
HEX = '#B16D19'   # C2 deep honey (try1 #B9721B gave 3.26:1; x0.91 linear); calibrated: pixel_lin ~= (0.805,0.89,1.08) x colour_lin, target sRGB 168,108,28
assert style.HONEY.upper() == '#E69F37'
HONEY = tuple(style._lin(int(HEX[i:i + 2], 16)) for i in (1, 3, 5))
TARGETS = [("Arrowhead.005", "canoe"), ("Arrowhead.011", "hovercraft")]
PATHS = ['nodes["Body"].inputs[0].default_value', 'nodes["Bounce"].inputs[0].default_value']

for obj_name, boat in TARGETS:
    SRC = f"Map | {boat} | line"
    src = bpy.data.materials[SRC]; obj = bpy.data.objects[obj_name]
    # undo earlier W4 / W4b runs
    for tag in ("head glow W4", "head honey W4b"):
        old = bpy.data.materials.get(f"Map | {boat} | {tag}")
        if old:
            for sl in obj.material_slots:
                if sl.material == old: sl.material = src
            bpy.data.materials.remove(old)
    for an in (f"Shader NodetreeAction | {boat} head glow W4", f"Shader NodetreeAction | {boat} head honey W4b"):
        if bpy.data.actions.get(an): bpy.data.actions.remove(bpy.data.actions[an])
    assert obj.data.users == 1, obj_name + " mesh is shared; slot change would leak"
    new = src.copy(); new.name = f"Map | {boat} | head honey W4b"
    act = src.node_tree.animation_data.action.copy(); act.name = f"Shader NodetreeAction | {boat} head honey W4b"
    if new.node_tree.animation_data is None: new.node_tree.animation_data_create()
    new.node_tree.animation_data.action = act
    hit = False
    for sl in obj.material_slots:
        if sl.material == src: sl.material = new; hit = True
    assert hit, obj_name + " does not use " + SRC
    assert abs(new.node_tree.nodes["Bounce"].inputs["Strength"].default_value - 0.36) < 1e-6
    oa = src.node_tree.animation_data.action
    for path in PATHS:
        for i in range(3):
            ofc = oa.fcurves.find(path, index=i); fc = act.fcurves.find(path, index=i)
            keys = [k.co[0] for k in ofc.keyframe_points]
            assert END_IN in keys and END in keys and not any(P <= x < END and x != END_IN for x in keys), keys
            teal, neut = ofc.evaluate(END_IN), ofc.evaluate(END)
            assert abs(ofc.evaluate(P) - teal) < 1e-7      # flat teal hold before the ramp
            u = lambda f: (ofc.evaluate(f) - teal) / (neut - teal)
            vals = {}
            for f in range(P, END_IN + 1):
                vals[f] = teal + (HONEY[i] - teal) * u(END_IN + (f - P) * (END - END_IN) / (END_IN - P))
            for f in range(END_IN + 1, END):
                vals[f] = HONEY[i] + (neut - HONEY[i]) * u(f)
            vals[P] = teal; vals[END_IN] = HONEY[i]
            for k in fc.keyframe_points:                    # freeze existing shapes
                hl, hr = tuple(k.handle_left), tuple(k.handle_right)
                k.handle_left_type = k.handle_right_type = 'FREE'
                k.handle_left, k.handle_right = hl, hr
            for k in list(fc.keyframe_points):
                if k.co[0] == END_IN: fc.keyframe_points.remove(k)
            for f in sorted(vals):
                k = fc.keyframe_points.insert(f, vals[f], options={'FAST'})
                k.interpolation = 'LINEAR'
                k.handle_left_type = k.handle_right_type = 'FREE'
                k.handle_left = (f - 1 / 3, vals[f]); k.handle_right = (f + 1 / 3, vals[f])
            fc.update()
    new["w4b_honey"] = json.dumps({"hex": HEX, "linear": HONEY, "ramp_in": [P, END_IN], "return": [END_IN, END],
                                   "bake": [P, END - 1], "bounce_equals_body": True, "c2_deep_honey": True})
bpy.ops.wm.save_mainfile()
print("C2 APPLIED", HEX, HONEY)
