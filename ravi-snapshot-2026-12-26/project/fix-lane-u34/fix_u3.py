"""U3 fixes FA-J19/J20/J21/J29(U3). Saves Picture-03-Ravi-v7.blend. Asserts first; no render."""
import bpy, json, time, math
from math import atan2, hypot
from mathutils import Vector
t0=time.time(); s=bpy.context.scene; O=bpy.data.objects
OUT='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v7.blend'
log={}
def fc(ob,path,idx):
    ad=ob.animation_data
    return ad.action.fcurves.find(path,index=idx) if ad and ad.action else None
def set_keys(ob,path,idx,new):
    ad=ob.animation_data
    if not ad: ob.animation_data_create(); ad=ob.animation_data
    if not ad.action: ad.action=bpy.data.actions.new(ob.name+' action')
    c=ad.action.fcurves.find(path,index=idx)
    if c: ad.action.fcurves.remove(c)
    c=ad.action.fcurves.new(path,index=idx)
    for f,v in new:
        kp=c.keyframe_points.insert(f,v); kp.interpolation='LINEAR'
    c.update()

# ---------- FA-J21: thread shadows off (consistent with copper line)
threads=[o for o in O if o.name.startswith('Leader thread | ')]
for o in threads: o.visible_shadow=False
log['J21']=[o.name for o in threads]

# ---------- FA-J29 (U3): tray grid at hub height 0.124
g=O['Grid • size and history']
s.frame_set(2700)
assert not fc(g,'location',2) and abs(g.matrix_world.translation.z-0.086)<1e-3,g.matrix_world.translation
g.location.z+=0.124-g.matrix_world.translation.z
log['J29_u3']='tray grid z 0.086->0.124 (hub)'

# ---------- FA-J19: heads rest on tray, standard ratio
# boat heads: cone mesh child of Head | k; scale mesh so base radius = current centre height above tray (0.124-0.086=0.038)
# keeping cone axis/centre/tip: mesh-local radial axes are the two smallest dims; length axis = largest dim.
s.frame_set(4084)
heads={}
for o in O:
    if o.type=='MESH' and o.parent and o.parent.name.startswith('Head | ') and not o.name.startswith('Clear'):
        heads[o.parent.name[7:]]=o
log['J19_boats']={}
for k,o in sorted(heads.items()):
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    zmin=min(v.z for v in bb); zc=sum(v.z for v in bb)/8
    dims=list(o.dimensions); li=dims.index(max(dims))
    radius=max(dims[i] for i in range(3) if i!=li)/2
    target_r=zc-0.086                      # rest on tray surface
    f=target_r/radius
    # scale mesh radially about its own origin (cone centre), length unchanged
    me=o.data
    for v in me.vertices:
        for i in range(3):
            if i!=li: v.co[i]*=f
    me.update()
    bb2=[o.matrix_world@Vector(c) for c in o.bound_box]
    log['J19_boats'][k]={'zmin_before':round(zmin,4),'zmin_after':round(min(v.z for v in bb2),4),
                         'radius_before':round(radius,4),'radius_after':round(radius*f,4),'length':round(max(dims),4)}
# B023 history axis heads (EARLIER/RECENT): find cone meshes not under Head | with big base
cand=[]
for o in O:
    if o.type!='MESH' or o.name.startswith('Clear'): continue
    if o.parent and o.parent.name.startswith('Head | '): continue
    d=list(o.dimensions)
    if max(d)>0.15 and min(d)>0.1 and o.matrix_world.to_scale().length>1e-3:
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        cand.append((o.name,o.parent.name if o.parent else None,[round(x,3) for x in d],
                     round(min(v.z for v in bb),3),[round(x,3) for x in sum(bb,Vector())/8]))
log['J19_b023_candidates']=cand

# ---------- FA-J20: tether anchor live from Word | speedboat
# authored anchor in word-local space (original build): (-0.275, 0.075, -0.043)
ANCH=Vector((-0.275,0.075,-0.043))
teth,word,pin=O['B035 | Tether'],O['Word | speedboat'],O['Map pin | speedboat']
assert teth.parent.name.startswith('03.04')
parent=teth.parent
# tether life: scale keys 2569-3849; key anchor/rotation/length per frame 2560-4084
old_grow=None
c=fc(teth,'scale',0)
grow=[(p.co[0],p.co[1]) for p in c.keyframe_points if p.co[0]<3704]
log['J20_old_grow_keys']=grow
def anchor(f):
    s.frame_set(f)
    return word.matrix_world@ANCH
def pinw(f):
    s.frame_set(f)
    p=pin.matrix_world.translation.copy(); p.z=0.137
    return p
# grow-in: keep old timing shape, scale to new full length
a0=anchor(2700); p0=pinw(2700)
full_new=hypot(p0.x-a0.x,p0.y-a0.y)-0.023
full_old=max(v for f,v in grow)
log['J20_lengths']={'old':round(full_old,4),'new':round(full_new,4),'anchor':[round(v,3) for v in a0]}
locs={0:[],1:[],2:[]}; rots={0:[],1:[],2:[]}; scls={0:[],1:[],2:[]}
inv_parent=None
for f in range(2560,4085):
    s.frame_set(f)
    if inv_parent is None: inv_parent=parent.matrix_world.inverted()
    a=word.matrix_world@ANCH
    p=pin.matrix_world.translation.copy(); p.z=a.z
    # grow factor from old keys (before slide), 1 during/after slide
    if f<3704:
        # evaluate old scale curve shape
        gf=fc(teth,'scale',0).evaluate(f)/full_old if full_old else 0
    else:
        gf=1.0
    length=max(0.0,(hypot(p.x-a.x,p.y-a.y)-0.023))*gf
    la=inv_parent@a
    for i in range(3): locs[i].append((float(f),la[i]))
    rots[0].append((float(f),0.0)); rots[1].append((float(f),0.0))
    rots[2].append((float(f),atan2(p.y-a.y,p.x-a.x)))
    scls[0].append((float(f),length)); scls[1].append((float(f),1.0)); scls[2].append((float(f),1.0))
for i in range(3):
    set_keys(teth,'location',i,locs[i]); set_keys(teth,'rotation_euler',i,rots[i]); set_keys(teth,'scale',i,scls[i])
# houseboat leader end live too (same stale-anchor pattern, X4): re-aim thread at word anchor each frame it is on
hl=[o for o in O if o.name.startswith('Leader thread | houseboat')]
hw=O['Word | houseboat']; hp=O['Map pin | houseboat']
if hl:
    o=hl[0]
    s.frame_set(2700)
    # authored end in word-local from original: end (0.152,-0.804) world-ish; measure current end vs word
    log['J20_house_leader']={'thread':o.name,'word_w':[round(v,3) for v in hw.matrix_world.translation],
                             'pin_w':[round(v,3) for v in hp.matrix_world.translation]}
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
log['saved']=OUT; log['seconds']=round(time.time()-t0,1)
print('RESULT'+json.dumps(log))
