"""U34-SESSIONS Unit 4 redo (one session): RD-J28, RD-J16, RD-J30 on Picture-04-Ravi-v7.blend -> v8.
Methods (Blender 4.3 manual):
 RD-J28 card lift as a parent offset control with 4 eased Bezier keys; the card's authored delta_location
        curve restored untouched (parenting: scene_layout/object/editing/parent.html; F-curve interpolation:
        editors/graph_editor/fcurves/properties.html). Bezier, flat (auto-clamped) handles at 1/3 = smoothstep.
 RD-J16 cutter leader rod as a live rig: Copy Location + Stretch To to an empty on the cutter model
        (animation/constraints/tracking/stretch_to.html); the rod's 273 per-frame keys removed.
 RD-J30 B040 photo world-held: one static world pose (no per-frame loc/rot keys); its grow restored as the
        original sparse scale keys (it was camera-parented with camera scale 1, so world scale = local scale).
args: -- OUT.blend"""
import bpy, sys, json, math
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/fix-u34-apply2/redo')
import rigkit as K
from mathutils import Vector, Matrix
P='/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project/opening/'
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]
R={}
def fcs(o,path):
    ad=o.animation_data
    return {c.array_index:c for c in ad.action.fcurves if c.data_path==path} if ad and ad.action else {}
def keydump(c):
    return [(k.co[0],k.co[1],tuple(k.handle_left),tuple(k.handle_right),k.interpolation,k.handle_left_type,k.handle_right_type) for k in c.keyframe_points]
def put_keys(c,keys):
    for (f,v,hl,hr,ip,hlt,hrt) in keys:
        k=c.keyframe_points.insert(f,v,options={'REPLACE','FAST'})
        k.interpolation=ip; k.handle_left_type=hlt; k.handle_right_type=hrt; k.handle_left=hl; k.handle_right=hr
    c.update()

# ---------- originals from the pre-fix scene
bpy.ops.wm.open_mainfile(filepath=P+'Picture-04-Ravi-v5-final.blend')
O=bpy.data.objects; sc=bpy.context.scene
w=O['Word | speedboat']
orig_d={i:keydump(c) for i,c in fcs(w,'delta_location').items()}
orig_static=tuple(w.delta_location)
orig_eval={}
for f in range(1,421):
    sc.frame_set(f); orig_eval[f]=tuple(w.delta_location)
b=O['B040']
assert b.parent==sc.camera
orig_bs={i:keydump(c) for i,c in fcs(b,'scale').items()}
R['orig']=dict(delta_curves={i:len(v) for i,v in orig_d.items()}, b040_scale_keys={i:len(v) for i,v in orig_bs.items()})

# ---------- edit scene
bpy.ops.wm.open_mainfile(filepath=P+'Picture-04-Ravi-v7.blend')
O=bpy.data.objects; sc=bpy.context.scene
def setf(f): sc.frame_set(int(f)); bpy.context.view_layer.update()

# ===== RD-J28
w=O['Word | speedboat']
v7w={}
for f in range(1,1963):
    setf(f); v7w[f]=w.matrix_world.copy()
v7d={}
for f in range(1,421):
    setf(f); v7d[f]=tuple(w.delta_location)
cur=fcs(w,'delta_location')
for i in range(3):
    c=cur.get(i)
    if i in orig_d:
        assert c is not None
        for k in [k for k in c.keyframe_points if k.co[0]<=330.5][::-1]: c.keyframe_points.remove(k)
        put_keys(c,[k for k in orig_d[i] if k[0]<=330.5])
    else:
        if c is not None:
            tail=[k.co[1] for k in c.keyframe_points if k.co[0]>330.5]
            assert all(abs(v-orig_static[i])<1e-6 for v in tail),(i,'tail not static')
            w.animation_data.action.fcurves.remove(c)
        w.delta_location[i]=orig_static[i]
derr=0.0
for f in range(1,421):
    setf(f); d=tuple(w.delta_location)
    ref=orig_eval[f] if f<=330 else v7d[f]
    derr=max(derr,max(abs(d[j]-ref[j]) for j in range(3)))
R['J28_restore_max_err']=derr
assert derr<1e-5,('delta restore',derr)
# lift = v7 lift profile (z0.30,x0.06 * L): parent offset control
p0=w.parent
lift=bpy.data.objects.new('Word | speedboat • lift',None); lift.empty_display_size=0.02
(p0.users_collection[0]).objects.link(lift)
lift.parent=p0; lift.matrix_parent_inverse=Matrix.Identity(4); lift.hide_render=True
pinv=w.matrix_parent_inverse.copy()
w.parent=lift; w.matrix_parent_inverse=pinv
assert p0.matrix_world.to_3x3().is_orthogonal and abs(p0.matrix_world.to_scale().x-1)<1e-6
for f,s in ((1,0.0),(40,1.0),(240,1.0),(310,0.0)):
    lift.location=(0.06*s,0.0,0.30*s); lift.keyframe_insert('location',frame=f)
for c in lift.animation_data.action.fcurves:
    for k in c.keyframe_points: k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    c.update()
def ss(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def Lv3(f):
    if f<=40: return ss((f-1)/39)
    if f<=240: return 1.0
    return 1-ss((f-240)/70)
e3=0.0; ef1=None; steps=[]
prev=None
for f in range(1,1963):
    setf(f); m=w.matrix_world
    e=(m.translation-v7w[f].translation).length
    e3=max(e3,e); 
    if f==1: ef1=e
    if prev is not None: steps.append((m.translation-prev).length)
    prev=m.translation.copy()
R['J28']=dict(lift_keys=4,max_diff_vs_v7_u=round(e3,5),f1_diff=ef1,max_step_u=round(max(steps),4))
assert ef1<1e-6,'f1 join moved'
assert e3<0.01,('lift profile deviates from proven v3',e3)

# ===== RD-J16
th=O['Function | Patrol']; rod=O['Connection | Patrol']; patrol=O['B043 | Patrol course']
F=range(1021,1294)
ax=K.long_axis(rod) if False else None
old={}
setf(1200); ax=K.long_axis(rod)
for f in F:
    setf(f); a,bb=K.ends(rod,ax); old[f]=(a.copy(),bb.copy())
setf(1200)
assert abs(th.matrix_world.to_scale().x-1)<1e-4 and abs(patrol.matrix_world.to_scale().x-1)<1e-4,'ref scale'
setf(1200); mw_rod=rod.matrix_world.copy()
n=K.strip_fcurves(rod); R['J16_rod_fcurves_removed']=n
# thread location: per-frame constant bake -> one static value
tl=fcs(th,'location')
if tl and all(max(k.co[1] for k in c.keyframe_points)-min(k.co[1] for k in c.keyframe_points)<1e-6 for c in tl.values()):
    vals=[c.keyframe_points[0].co[1] for i,c in sorted(tl.items())]
    for c in list(tl.values()): th.animation_data.action.fcurves.remove(c)
    th.location=vals; R['J16_thread_loc']='constant per-frame bake -> static'
setf(1200)
# rod at ref: restore its ref pose from the dump (keys gone)
A,B=old[1200]
a_end_is_thread=(A-th.matrix_world.translation).length<(B-th.matrix_world.translation).length
if not a_end_is_thread: A,B=B,A
Rr,ea,eb=K.rig_line_from(rod,A,B,mw_rod,th,patrol,1200,'Patrol rod',rig_parent=th)
# grow/exit: Stretch To replaces the owner's Y scale, so the thread's scale ramp no longer shortens the rod.
# Professional way: target rides a Copy Location onto the anchor with keyed INFLUENCE (constraint influence,
# manual animation/constraints/interface/common.html). Thread's 243 per-frame scale keys -> 4 eased keys too.
tsc=fcs(th,'scale'); sx=tsc[0]
pts=[(k.co[0],k.co[1]) for k in sx.keyframe_points]
pts=[(int(round(f)),v) for f,v in pts]; full=[f for f,v in pts if v>0.999]; f_in1=full[0]; f_out0=full[-1]
f_in0=max(f for f,v in pts if v<1e-3 and f<f_in1); after=[f for f,v in pts if v<1e-3 and f>f_out0]; f_out1=after[0] if after else None
R['J16_thread_scale_ramp']=[f_in0,f_in1,f_out0,f_out1,len(pts)]
grow=[(f_in0,0.0),(f_in1,1.0),(f_out0,1.0)]+([(f_out1,0.0)] if f_out1 else [])
for c in list(tsc.values()): th.animation_data.action.fcurves.remove(c)
for f,v in grow:
    th.scale=(v,v,v); th.keyframe_insert('scale',frame=f)
cg=eb.constraints.new('COPY_LOCATION'); cg.name='Grow from anchor'; cg.target=ea
for f,v in grow:
    cg.influence=1.0-v; eb.keyframe_insert('constraints["Grow from anchor"].influence',frame=f)
for o in (th,eb):
    for c in o.animation_data.action.fcurves:
        if c.data_path=='scale' or 'influence' in c.data_path:
            for k in c.keyframe_points: k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
            c.update()
settled=set(range(f_in1,f_out0+1))
e16=[]
for f in F:
    setf(f); a,bb=K.ends(rod,ax); oa,ob=old[f]
    if not a_end_is_thread: oa,ob=ob,oa
    e16.append((max((a-oa).length,(bb-ob).length) if (a-oa).length<(bb-oa).length else max((bb-oa).length,(a-ob).length),f))
hid=[]
for f in range(1000,1310):
    setf(f)
    if th.matrix_world.to_scale().x<1e-3:
        a,bb=K.ends(rod,ax); hid.append(((bb-a).length,f))
R['J16_len_when_hidden']=[round(max(hid)[0],5),max(hid)[1]] if hid else None
assert not hid or max(hid)[0]<1e-3, R['J16_len_when_hidden']
e16s=[x for x in e16 if x[1] in settled]
R['J16_ramp_max_err_u']=round(max(e16)[0],4)
R['J16']=dict(proof_max_end_err_u=[round(max(e16s)[0],5),max(e16s)[1]],frames=[1021,1293],constraints=[(c.type,c.target.name) for c in Rr.constraints])
assert max(e16s)[0]<2e-3,('rod rig',max(e16s))

# ===== RD-J30
b=O['B040']
mats={}
for f in range(1,1963):
    setf(f); mats[f]=b.matrix_world.copy()
locs=[mats[f].translation for f in range(680,705)]
R['J30_v7_world_drift_u']=round(max((l-locs[-1]).length for l in locs),5)
rots=[mats[f].to_quaternion() for f in range(680,705)]
R['J30_v7_rot_drift_deg']=round(max(math.degrees(q.rotation_difference(rots[-1]).angle) for q in rots),4)
held=mats[704]
for pth in ('location','rotation_euler','rotation_quaternion','scale'):
    for c in list(fcs(b,pth).values()): b.animation_data.action.fcurves.remove(c)
loc,rot,scl=held.decompose()
b.location=loc; b.rotation_mode='XYZ'; b.rotation_euler=rot.to_euler('XYZ')
ac=b.animation_data.action
for i,keys in orig_bs.items():
    c=ac.fcurves.new('scale',index=i); put_keys(c,keys)
ws=[]
for f in range(1,1963):
    setf(f); m=b.matrix_world
    ws.append(((m.translation-held.translation).length, abs(m.to_scale().x-mats[f].to_scale().x), f))
R['J30']=dict(world_loc_err_vs_held=round(max(x[0] for x in ws),6), scale_err_vs_v7=round(max(x[1] for x in ws),6),
    scale_keys={i:len(k) for i,k in orig_bs.items()}, loc_rot_keys=0)
assert max(x[0] for x in ws)<1e-5 and max(x[1] for x in ws)<1e-4, R['J30']

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False); R['saved']=OUT
print('RDRESULT'+json.dumps(R,default=str))
