"""C1 contrast fix (copy of W3_apply.py, only AMBER changed). W3 apply: warm-amber glow on the GALLEON arrow (Shaft | galleon + Arrowhead.002, not the pin)
on the word 'direction.' (Unit 3 original frame P=1518). Run: blender -b X.blend -P apply.py (saves in place).
Unit 3 renders through opening/fast, which reads only the nodes Glow/Body/Bounce, so the extra emission
s(f)*amber is folded into the Bounce emission of a material copy (own copied node-tree action):
  Bounce.color(f) = line + s(f)/0.36*amber, strength stays 0.36 -> emitted = 0.36*line + s(f)*amber
(identical in Cycles and in the fast pass). s: 0 @1512, PEAK @1518, PEAK @1524, 0 @1532
(Unit 2 warm-focus 20-frame envelope, Bezier auto-clamped, baked per frame, linear between frames).
Idempotent: if the W3 material already exists, it is rebuilt from the original material."""
import bpy, json
PEAK=1.0; P=1518; AMBER=(0.440,0.090,0.0)  # C1 contrast fix: deep ember amber, peak ~sRGB 184,98,18 (~3.5:1 on cream)
SRC="Map | galleon | line"; NEW="Map | galleon | line | glow W3"; ACT="Shader NodetreeAction | galleon glow W3"
OBJS=["Shaft | galleon","Arrowhead.002"]
src=bpy.data.materials[SRC]
old=bpy.data.materials.get(NEW)
if old:  # re-run: restore slots, drop previous copy
    for n in OBJS:
        for s in bpy.data.objects[n].material_slots:
            if s.material==old: s.material=src
    bpy.data.materials.remove(old)
if bpy.data.actions.get(ACT): bpy.data.actions.remove(bpy.data.actions[ACT])
new=src.copy(); new.name=NEW
newact=src.node_tree.animation_data.action.copy(); newact.name=ACT
new.node_tree.animation_data_create(); new.node_tree.animation_data.action=newact
for n in OBJS:
    hit=False
    for s in bpy.data.objects[n].material_slots:
        if s.material==src: s.material=new; hit=True
    assert hit, n+" does not use "+SRC
tmp=bpy.data.actions.new("W3 tmp envelope"); env=tmp.fcurves.new("x")
for f,v in [(P-4,0.0),(P,PEAK),(P+2,PEAK),(P+8,0.0)]:
    k=env.keyframe_points.insert(f,v); k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
env.update()
p=new.node_tree.nodes["Bounce"].inputs["Strength"].default_value
assert abs(p-0.36)<1e-6, p
curves=sorted([fc for fc in newact.fcurves if fc.data_path=='nodes["Bounce"].inputs[0].default_value'],key=lambda c:c.array_index)
assert len(curves)==4
for fc in curves[:3]:
    i=fc.array_index; line=fc.evaluate(P)
    for f in range(P-7,P+16): assert abs(fc.evaluate(f)-line)<1e-7, "line colour not constant in glow window"
    for f in range(P-7,P+16):
        s=max(0.0,env.evaluate(f)) if P-4<=f<=P+8 else 0.0
        k=fc.keyframe_points.insert(f,line+s/p*AMBER[i],options={'FAST'}); k.interpolation='LINEAR'
    fc.update()
bpy.data.actions.remove(tmp)
new["w3_glow"]=json.dumps({"peak":PEAK,"color":AMBER,"P":P,"keys":[P-4,P,P+2,P+8],"bounce_strength":p})
bpy.ops.wm.save_mainfile()
print("W3 APPLIED", NEW)
