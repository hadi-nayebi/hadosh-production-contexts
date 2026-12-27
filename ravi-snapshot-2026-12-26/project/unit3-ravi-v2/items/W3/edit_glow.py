"""W3: warm-amber glow on the galleon arrow (shaft + Arrowhead.002), Unit 3 word 'direction.' P=1518.
Unit 3 renders through opening/fast, which reads only nodes Glow/Body/Bounce. So the extra
emission s(f)*amber is folded into the Bounce emission of a material copy:
Bounce.color(f) = line + s(f)/0.36*amber, strength stays 0.36  ->  emitted = 0.36*line + s(f)*amber,
identical in Cycles and in the fast pass. s(f): 0 @P-6, PEAK @P, PEAK @P+6, 0 @P+14 (Bezier, auto-clamped)."""
import bpy, json, sys
from mathutils import Vector
PEAK=float(sys.argv[sys.argv.index('--')+1]); OUT=sys.argv[sys.argv.index('--')+2]
P=1518; AMBER=(0.922,0.521,0.125)
def dump():
    return {a.name+"|"+fc.data_path+"|"+str(fc.array_index):[(round(k.co[0],3),round(k.co[1],5)) for k in fc.keyframe_points] for a in bpy.data.actions for fc in a.fcurves}
before=dump()
src=bpy.data.materials["Map | galleon | line"]
new=src.copy(); new.name="Map | galleon | line | glow W3"
newact=src.node_tree.animation_data.action.copy(); newact.name="Shader NodetreeAction | galleon glow W3"
new.node_tree.animation_data_create(); new.node_tree.animation_data.action=newact
for n in ["Shaft | galleon","Arrowhead.002"]:
    for s in bpy.data.objects[n].material_slots:
        if s.material==src: s.material=new
# envelope via a temporary fcurve (same Bezier as Unit 2's warm-focus envelope)
tmp=bpy.data.actions.new("tmp_env"); env=tmp.fcurves.new("x")
for f,v in [(P-6,0.0),(P,PEAK),(P+6,PEAK),(P+14,0.0)]:
    k=env.keyframe_points.insert(f,v); k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
env.update()
b=new.node_tree.nodes["Bounce"]; p=b.inputs["Strength"].default_value
assert abs(p-0.36)<1e-6
curves=[fc for fc in newact.fcurves if fc.data_path=='nodes["Bounce"].inputs[0].default_value']
line=[fc.evaluate(P) for fc in sorted(curves,key=lambda c:c.array_index)]
for fc in curves:
    i=fc.array_index
    for f in range(P-7,P+16):
        assert abs(fc.evaluate(f)-line[i])<1e-7, "line colour not constant in window"
    if i==3: continue
    for f in range(P-7,P+16):
        s=max(0.0,env.evaluate(f)) if P-6<=f<=P+14 else 0.0
        k=fc.keyframe_points.insert(f,line[i]+s/p*AMBER[i],options={'FAST'}); k.interpolation='LINEAR'
    fc.update()
bpy.data.actions.remove(tmp)
new["w3_glow"]=json.dumps({"peak":PEAK,"color":AMBER,"P":P,"keys":[P-6,P,P+6,P+14],"bounce_strength":p})
after=dump()
changed=[k for k in before if after.get(k)!=before[k]]
added=[k for k in after if k not in before]
print("CHANGED_EXISTING",changed)
print("ADDED_ACTION_CURVES",len(added),set(k.split('|')[0] for k in added))
# verify: copied action equals original except the 3 Bounce colour curves inside the window
for k in added:
    path=k.split("|",2)[2]; orig=before.get("Shader NodetreeAction|"+path)
    if 'Bounce' in path and not path.endswith('|3'):
        outside=[kk for kk in after[k] if not (P-7<=kk[0]<=P+15)]
        assert outside==orig, k
    else: assert after[k]==orig, k
print("COPY_OK")
eff=[]
for f in range(P-10,P+20):
    bpy.context.scene.frame_set(f)
    c=b.inputs[0].default_value
    eff.append((f,round((c[0]*p-0.36*line[0])/AMBER[0],4)))
print("EFFECTIVE_S",eff)
vals=[v for _,v in eff]; print("MAX",max(vals),"MIN",min(vals))
# blink: any drop to ~0 then rise within 15 frames?
print("PIN",[s.material.name for s in bpy.data.objects["Porcelain pin.068"].material_slots],"users",[o.name for o in bpy.data.objects if any(s.material==new for s in o.material_slots)])
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
print("SAVED",OUT)
