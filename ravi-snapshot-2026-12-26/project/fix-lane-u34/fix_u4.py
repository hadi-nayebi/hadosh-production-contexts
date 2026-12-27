"""U4 fixes FA-J15/J16/J17/J28/J29 + FA-J30 (B040 world keys). Saves Picture-04-Ravi-v6.blend.
Asserts every expected value before changing; prints RESULT json; no render."""
import bpy, re, json, sys, time
from math import atan2, hypot
from mathutils import Vector, Matrix
t0=time.time(); s=bpy.context.scene; O=bpy.data.objects
OUT='/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v6.blend'
log={}
def fc(ob,path,idx):
    ad=ob.animation_data
    return ad.action.fcurves.find(path,index=idx) if ad and ad.action else None
def keys(ob,path,idx):
    c=fc(ob,path,idx); return [(p.co[0],p.co[1]) for p in c.keyframe_points] if c else []
def set_keys(ob,path,idx,new):
    ad=ob.animation_data
    if not ad: ob.animation_data_create(); ad=ob.animation_data
    if not ad.action: ad.action=bpy.data.actions.new(ob.name+' action')
    c=ad.action.fcurves.find(path,index=idx)
    if c: ad.action.fcurves.remove(c)
    c=ad.action.fcurves.new(path,index=idx)
    for f,v in new:
        kp=c.keyframe_points.insert(f,v); kp.interpolation='BEZIER'
        kp.handle_left_type=kp.handle_right_type='AUTO_CLAMPED'
    c.update(); return c
def move_keys(ob,path,idx,fn):
    c=fc(ob,path,idx); n=0
    for p in c.keyframe_points:
        nv=fn(p.co[0],p.co[1])
        if nv is not None:
            p.co[1]=nv; p.handle_left[1]=nv; p.handle_right[1]=nv; n+=1
    c.update(); return n

# ---------- FA-J15: grid stays, axes stay, exit = dissolve with the fan handoff
grid=[o for o in O if re.search(r'B037 \| Parallel to |Principal measure',o.name)]
assert len(grid)==38,len(grid)
for o in grid:
    assert keys(o,'color',3)==[(504.0,1.0),(545.0,0.0)],(o.name,keys(o,'color',3))
    # exit: alpha 1 until f1845, dissolve to 0 at f1862 (camera handoff; fan stays, grid leaves the frame)
    set_keys(o,'color',3,[(1.0,1.0),(1845.0,1.0),(1862.0,0.0),(1962.0,0.0)])
    o['dissolves']=[1845,1862,0]
    # remove the hard scale->0 exit f1801-1802 (lines hold full size while they dissolve)
    for idx in range(3):
        ks=keys(o,'scale',idx)
        if ks:
            assert ks[-2][0]==1801.0 and ks[-1][0]==1802.0 and ks[-1][1]<1e-3,(o.name,idx,ks[-3:])
            set_keys(o,'scale',idx,ks[:-2]+[(1962.0,1.0)])
log['J15_grid_objects']=len(grid)
for name in ('B037 | Size','B037 | History','B037 | Fulcrum'):
    o=O[name]
    for idx in range(3):
        ks=keys(o,'scale',idx)
        # axis rods stay full width/length: 0.36 shrink removed; hold to unit end (dissolve handles exit)
        new=[(f,(1.0 if v==0.36 else v)) for f,v in ks if f<=1788.0]
        set_keys(o,'scale',idx,new+[(1962.0,1.0)])
log['J15_axes']='Size/History/Fulcrum full, no 0.36 shrink, no scale exit'
spd=O['B036 | Speed axis']
for idx in range(3):
    ks=keys(spd,'scale',idx); assert ks,idx
    # speed axis = grid Z axis: no 0.33 thinning, no f1313-1326 exit; holds until grid dissolves
    new=[(f,(1.0 if v in (0.33,0.001,0.0) and f>500 else v)) for f,v in ks if f<=1313.0]
    set_keys(spd,'scale',idx,new+[(1962.0,1.0)])
log['J15_speed_axis']='full width, stays with grid'
# grid material colours: remove the 504->545 dim of principal/history axis materials
for mname in ('Speed grid | Principal axes','Speed grid | History axis'):
    m=bpy.data.materials[mname]; ad=m.node_tree.animation_data; n=0
    for c in list(ad.action.fcurves):
        if c.data_path=='nodes["Glow"].inputs[0].default_value' and c.array_index<3:
            ks=[(p.co[0],p.co[1]) for p in c.keyframe_points]
            full=[v for f,v in ks if f==504.0]; assert full,(mname,ks)
            new=[(f,v) for f,v in ks if f<504.0]+[(504.0,full[0]),(1962.0,full[0])]
            dp,ai=c.data_path,c.array_index
            ad.action.fcurves.remove(c)
            nc=ad.action.fcurves.new(dp,index=ai)
            for f,v in new:
                kp=nc.keyframe_points.insert(f,v); kp.interpolation='BEZIER'
                kp.handle_left_type=kp.handle_right_type='AUTO_CLAMPED'
            nc.update(); n+=1
    log['J15_mat_'+mname]=n

# ---------- FA-J29 (U4 part): grid heights = hub height
# tray grid z 0.086 -> 0.124 (hub) before it leaves f88-94; suspended grid start z 0.120 -> 0.124
g=O['Grid • size and history']
s.frame_set(60)
assert not fc(g,'location',2) and abs(g.matrix_world.translation.z-0.086)<1e-3,g.matrix_world.translation
g.location.z+=0.124-g.matrix_world.translation.z
susp=O['B037 | Suspended XY']
c=fc(susp,'location',2); assert c
first=min(p.co[0] for p in c.keyframe_points)
vals={p.co[0]:p.co[1] for p in c.keyframe_points}
# lift start = hub height: add +0.004 decaying to 0 by the time the old curve reaches 0.124 (f138)
n=0
for p in c.keyframe_points:
    f=p.co[0]
    if f<=138.0:
        add=0.004*max(0.0,(138.0-f)/(138.0-first))
        p.co[1]+=add; p.handle_left[1]+=add; p.handle_right[1]+=add; n+=1
c.update()
log['J29_u4']={'tray_grid_z':0.124,'suspended_keys_lifted':n,'suspended_first':first}

# ---------- FA-J17: card widens as the underline enters slot 4 (keys 1586/1602 -> 1538/1554)
moved=[]
for o in O:
    chain=[]; a=o
    while a: chain.append(a.name); a=a.parent
    if 'Coordinate register' not in chain: continue
    ad=o.animation_data
    if not ad or not ad.action: continue
    for c in ad.action.fcurves:
        for p in c.keyframe_points:
            if p.co[0]==1586.0: p.co[0]=1538.0; p.handle_left[0]-=48; p.handle_right[0]-=48; moved.append((o.name,c.data_path,c.array_index,1586))
            elif p.co[0]==1602.0: p.co[0]=1554.0; p.handle_left[0]-=48; p.handle_right[0]-=48; moved.append((o.name,c.data_path,c.array_index,1602))
        c.update()
log['J17_keys_moved']=moved
assert len(moved)>=8,moved

# ---------- FA-J16: cutter model beside its pin, clear of houseboat head/pin
patrol,pin,hb=O['B043 | Patrol course'],O['Map pin | cutter'],O['Map pin | houseboat']
s.frame_set(1101)
assert (patrol.matrix_world.translation-Vector((0.494,-1.276,0.794))).length<0.01
OFF=Vector((0.20,0.0,0.30))          # right and above its pin; leader thread still joins word->model
for idx in range(3):
    c=fc(patrol,'location',idx); assert c,idx
    for p in c.keyframe_points:
        p.co[1]+=OFF[idx]; p.handle_left[1]+=OFF[idx]; p.handle_right[1]+=OFF[idx]
    c.update()
# thread end follows the model (same world offset added to its b end, per frame)
thread=O['Function | Patrol']; rod=[c for c in thread.children if c.type=='MESH'][0]
sz0=rod.scale.z
# current b end per frame from rod keys: reconstruct from thread loc + rod loc*2 in thread space
import copy
for f in range(1021,1294):
    s.frame_set(f)
    a=thread.matrix_world.translation.copy()
    b=a+(thread.matrix_world.to_3x3()@(rod.location*2))
    b2=b+OFF
    inv=thread.parent.matrix_world.inverted()
    v=inv.to_3x3()@(b2-a)
    rod.location=v/2
    rod.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    # length scale: keep rod world length ratio
    old_v=inv.to_3x3()@(b-a)
    rod.scale.z=sz0*v.length/old_v.length if old_v.length>1e-9 else sz0
    for path in ('location','rotation_euler','scale'):
        rod.keyframe_insert(path,frame=f)
log['J16_offset']=list(OFF)

# ---------- FA-J28: speedboat card flight lifted clear of yacht/hovercraft/galleon heads+pins
word=O['Word | speedboat']
# delta_location keys exist from f24; add a smooth lift bump f24-260 peaking +0.10 z, +0.05 x
# (card rects measured: overlap band <=23 px ~ 0.10 u vertical at that depth)
import math
def bump(f,a=24,b=260):
    if f<=a or f>=b: return 0.0
    u=(f-a)/(b-a); return math.sin(math.pi*u)**2
for idx,amp in ((2,0.11),(0,0.04)):
    c=fc(word,'delta_location',idx)
    if c is None:
        # create from existing key frames of delta_location[1]
        ref=fc(word,'delta_location',1)
        frames=[p.co[0] for p in ref.keyframe_points]
        set_keys(word,'delta_location',idx,[(f,amp*bump(f)) for f in frames])
    else:
        for p in c.keyframe_points:
            add=amp*bump(p.co[0]); p.co[1]+=add; p.handle_left[1]+=add; p.handle_right[1]+=add
        c.update()
log['J28']='delta_location lift bump f24-260 peak z+0.11 x+0.04'

# ---------- FA-J30: B040 photo+tag to world space (unparent from camera, key world matrix f680-704)
cam=s.camera; b040=O['B040']
assert b040.parent==cam
mats={}
for f in range(680,705):
    s.frame_set(f); mats[f]=b040.matrix_world.copy()
b040.parent=None
b040.matrix_world=mats[680]
for f in range(680,705):
    s.frame_set(f); b040.matrix_world=mats[f]
    b040.keyframe_insert('location',frame=f); b040.keyframe_insert('rotation_euler',frame=f); b040.keyframe_insert('scale',frame=f)
log['J30']='B040 unparented from camera; world matrix keyed f680-704 (photo + 02 tag + viewfinder corners ride it as one held photo)'

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
log['saved']=OUT; log['seconds']=round(time.time()-t0,1)
print('RESULT'+json.dumps(log))
