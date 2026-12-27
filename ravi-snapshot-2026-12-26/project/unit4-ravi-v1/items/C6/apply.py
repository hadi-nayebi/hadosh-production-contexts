"""C6 apply (U4-33): ONE short amber glow-up-and-back on BOTH houseboat and cutter arrows
(Shaft+Arrowhead each, not pins/filaments/leaders) peaking on "close" P=1067, Unit 4 original frames.
12f envelope (Unit 3 v2 W3 coordinator retime): 0 @P-4=1063, PEAK @P=1067, PEAK @P+2=1069, 0 @P+8=1075
(Bezier auto-clamped, baked per frame with 1 guard frame each side, linear between frames).
Fast renderer reads only Glow/Body/Bounce, so extra emission s(f)*amber is folded into Bounce
emission of a per-arrow material copy (own copied node-tree action):
  Bounce.color(f) = line + s(f)/0.36*amber, strength stays 0.36 -> emitted = 0.36*line + s(f)*amber
amber linear (0.922,0.521,0.125) = on-screen ~#F6BF63 (W3). Idempotent: existing C6 copies rebuilt
from the original materials. Run: blender -b X.blend -t 1 -P apply.py (saves in place)."""
import bpy, json
PEAK=1.0; P=1067; AMBER=(0.922,0.521,0.125)
ARROWS=[("houseboat","Map | houseboat | line",["Shaft | houseboat","Arrowhead.012"]),
        ("cutter","Map | cutter | line",["Shaft | cutter","Arrowhead.015"])]
tmp=bpy.data.actions.new("C6 tmp envelope"); env=tmp.fcurves.new("x")
for f,v in [(P-4,0.0),(P,PEAK),(P+2,PEAK),(P+8,0.0)]:
    k=env.keyframe_points.insert(f,v); k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
env.update()
for tag,SRC,OBJS in ARROWS:
    NEW=SRC+" | glow C6"; ACT=f"Shader NodetreeAction | {tag} glow C6"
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
    p=new.node_tree.nodes["Bounce"].inputs["Strength"].default_value
    assert abs(p-0.36)<1e-6, p
    curves=sorted([fc for fc in newact.fcurves if fc.data_path=='nodes["Bounce"].inputs[0].default_value'],key=lambda c:c.array_index)
    assert len(curves)==4
    for fc in curves[:3]:
        i=fc.array_index; line=fc.evaluate(P)
        # stale-key audit: no existing keys in/near window, line constant across it
        assert not [k for k in fc.keyframe_points if P-20<=k.co.x<=P+20], (tag,i,"stale key in window")
        for f in range(P-5,P+10): assert abs(fc.evaluate(f)-line)<1e-7, "line colour not constant in glow window"
        for f in range(P-5,P+10):
            s=max(0.0,env.evaluate(f)) if P-4<=f<=P+8 else 0.0
            k=fc.keyframe_points.insert(f,line+s/p*AMBER[i],options={'FAST'}); k.interpolation='LINEAR'
        fc.update()
    new["c6_glow"]=json.dumps({"peak":PEAK,"color":AMBER,"P":P,"keys":[P-4,P,P+2,P+8],"bounce_strength":p})
    print("C6 APPLIED",tag,NEW)
bpy.data.actions.remove(tmp)
bpy.ops.wm.save_mainfile()
print("C6 DONE")
