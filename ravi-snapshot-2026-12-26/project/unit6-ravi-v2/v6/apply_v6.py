"""Unit 6 v6 apply session (right-way methods, REV-METHOD.md). Base v5g -> v6, one Blender session.
 RD-J11: one static FILM_FRAME parent empty (Blender manual: parenting) re-frames the whole scene
   rigidly; no per-object re-key. Matrix = U5 stage1 (audit axes), so U5/U6 share the transform.
 RD-J4J12: 27 common shafts + Step shaft parented to their Hub empties (tail = hub by construction),
   Damped Track (TRACK_Z) to the head, length by Distance driver; alpha keys kept (sparse visibility).
   https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html (aim+stretch;
   Damped Track is the same family and keeps the mesh's Z axis)
 RD-J26: line radius driver max(base, k*Distance(camera,obj)) - driver Distance variable.
   https://docs.blender.org/manual/en/4.3/animation/drivers/drivers_panel.html
 FA-J24 drums +0.0124 world Z (delta_location), FA-J14 head/pin scale factors on existing curves.
 Grids/dashes: baked objects dumped to JSON and removed (Hadi 23:22/23:28); Hubs kept for the
   researched linked asset. No grids or dashes built here."""
import bpy, sys, time, json, math
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
import film_frame as FF
from mathutils import Vector, Matrix
t0=time.time(); OUT,JSONP=sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3]
sc=bpy.context.scene; bpy.context.preferences.edit.use_global_undo=False
O=Vector((3.7927,2.2242,1.0270)); D4=Vector((-1,-1,1)).normalized(); FAR=O-D4*1.023
AX=[Vector(v).normalized() for v in ((.978,-.208,0),(.117,.550,.827),(-.172,-.809,.562))]
ax_z=AX[2]; ax_x=(AX[0]-ax_z*AX[0].dot(ax_z)).normalized(); ax_y=ax_z.cross(ax_x)
R=Matrix((ax_x,ax_y,ax_z)).transposed()
M=Matrix.Translation(O)@R.to_4x4()@Matrix.Translation(-O); Minv=M.inverted()
rep={}
# 1) dump + strip baked grids and axis rods
def fc(o,p,i):
    if o.animation_data and o.animation_data.action:
        return o.animation_data.action.fcurves.find(p,index=i)
    return None
def sparse(c):
    out=[]
    if c:
        for k in c.keyframe_points:
            if not out or abs(out[-1][1]-k.co.y)>1e-4: out.append([round(k.co.x,1),round(k.co.y,5)])
    return out
grid=[o for o in bpy.data.objects if o.name.startswith('Origin grid') or o.name.startswith('Common grid')]
axes=[o for o in bpy.data.objects if o.name.startswith('Axis ') and len(o.name.split())==3]
dump=dict(hubs=dict(common=[round(x,6) for x in FAR],local=[round(x,6) for x in O]),
  grid_windows=[dict(hub='common',a=1,b=1348,pulse=558,why='fleet arrows from common origin subject; axes named'),
                dict(hub='common',a=1630,b=2346,why='take a copy back to the common origin; house fan')],
  dash_windows=[dict(hub='common',a=326,b=1348,axes='world X/Y/Z half-axes span 1.5L',alpha=0.36)],
  counts=dict(grid_objects=len(grid),axis_rods=len(axes)),objects={})
for o in grid:
    if o.parent is None:
        dump['objects'][o.name]=dict(loc_old_frame=[round(x,6) for x in o.location],
                                     scale_sparse={i:sparse(fc(o,'scale',i))[:8] for i in range(3)})
for o in axes:
    dump['objects'][o.name]=dict(loc_old_frame=[round(x,6) for x in o.location],
        color=[round(x,4) for x in o.color],alpha_sparse=sparse(fc(o,'color',3)))
json.dump(dump,open(JSONP,'w'),indent=1)
for o in grid+axes: bpy.data.objects.remove(o,do_unlink=True)
rep['stripped']=dump['counts']
# 2) RD-J11 FILM_FRAME parent empty
cam=sc.camera; samples=[o for o in bpy.data.objects if o.parent is None][:40]+[cam]; before={}
for f in (1,401,1348,1915,2346):
    sc.frame_set(f); ci=cam.matrix_world.inverted()
    before[f]={o.name:ci@o.matrix_world for o in samples}
ff=bpy.data.objects.new('FILM_FRAME',None); sc.collection.objects.link(ff); ff.hide_render=True
ff.matrix_world=Minv; bpy.context.view_layer.update()
roots=[o for o in bpy.data.objects if o.parent is None and o is not ff]
for o in roots:
    o.parent=ff; o.matrix_parent_inverse=Matrix.Identity(4)
bpy.context.view_layer.update(); rep['roots_parented']=len(roots)
worst=0.0
for f in (1,401,1348,1915,2346):
    sc.frame_set(f); ci=cam.matrix_world.inverted()
    for o in samples:
        d=ci@o.matrix_world-before[f][o.name]
        worst=max(worst,max(abs(d[i][j]) for i in range(4) for j in range(4)))
rep['camera_relative_worst_diff']=worst
hub_c=FF.hub('common',location=tuple(FAR)); hub_l=FF.hub('local',location=tuple(O))
# 3) FA-J24 drums: delta Z in world = local delta through FILM_FRAME rotation Minv
dz=(Minv.to_3x3()@Vector((0,0,0.0124)))
drums=[o for o in bpy.data.objects if o.name.startswith('Drum ')]
for o in drums: o.delta_location=Vector(o.delta_location)+dz
rep['drums']=len(drums)
# 4) FA-J14 sizes on existing scale curves
nh=np_=0
for o in bpy.data.objects:
    if o.name.startswith('Head | ') or o.name.endswith('• head'):
        fac=1.35; nh+=1
    elif o.name.startswith('Pin | '):
        fac=0.55; np_+=1
    else: continue
    if o.animation_data and o.animation_data.action:
        for i in (0,1):
            c=fc(o,'scale',i)
            if c:
                for k in c.keyframe_points: k.co.y*=fac; k.handle_left.y*=fac; k.handle_right.y*=fac
                c.update()
    o.scale.x*=fac; o.scale.y*=fac
rep['heads_scaled']=nh; rep['pins_scaled']=np_
# 5) RD-J4J12 shafts parented to Hubs, Damped Track to head, Distance length driver
NAMES=['canoe','kayak','longship','coracle','runabout','speedboat','galleon','yacht','hovercraft',
       'houseboat','cutter','carrack','trireme']
shafts=[('Shaft | '+k,'Head | '+k,hub_c) for k in NAMES]
shafts+=[('Mean • shaft','Mean • head',hub_c),('House mean • shaft','House mean • head',hub_c)]
shafts+=[('House %02d • shaft'%i,'House %02d • head'%i,hub_c) for i in range(12)]
def driver(obj,path,index,expr,vars_):
    fc_=obj.driver_add(path,index); d=fc_.driver; d.type='SCRIPTED'; d.expression=expr
    for name,typ,tgt in vars_:
        v=d.variables.new(); v.name=name; v.type=typ
        if typ=='LOC_DIFF':
            v.targets[0].id=tgt[0]; v.targets[1].id=tgt[1]
        else:
            v.targets[0].id=tgt
    return fc_
done=[]; missing=[]
for sname,hname,hub in shafts:
    so=bpy.data.objects.get(sname); ho=bpy.data.objects.get(hname)
    if so is None or ho is None: missing.append((sname,hname)); continue
    act=so.animation_data.action if so.animation_data else None
    base_r=0.0
    if act:
        c=act.fcurves.find('scale',index=0)
        if c: base_r=max(k.co.y for k in c.keyframe_points)
        for c in list(act.fcurves):
            if c.data_path in ('location','rotation_quaternion','rotation_euler','scale'):
                act.fcurves.remove(c)
    so.parent=hub; so.matrix_parent_inverse=Matrix.Identity(4)
    so.location=(0,0,0); so.rotation_mode='QUATERNION'; so.rotation_quaternion=(1,0,0,0)
    so.scale=(base_r,base_r,1.0)
    con=so.constraints.new('DAMPED_TRACK'); con.target=ho; con.track_axis='TRACK_Z'
    driver(so,'scale',2,'d',[('d','LOC_DIFF',(hub,ho))])
    done.append(sname)
rep['shafts_hub_parented']=len(done); rep['shafts_missing']=missing
# Step shaft: tail at Hub|local, aim at its head if present
step=bpy.data.objects.get('Step • original • shaft')
if step:
    act=step.animation_data.action if step.animation_data else None
    if act:
        for c in list(act.fcurves):
            if c.data_path in ('location','rotation_quaternion','rotation_euler'):
                act.fcurves.remove(c)
    # keep its baked scale (length/radius envelope) but move the tail onto Hub|local
    step.parent=hub_l; step.matrix_parent_inverse=Matrix.Identity(4); step.location=(0,0,0)
    rep['step_shaft']='parented to Hub|local, baked scale kept'
# 6) RD-J26 radius drivers on line cylinders (bbox x,y in +-1, z 0..1), floor 1.5 px
FPX=cam.data.lens/cam.data.sensor_width*sc.render.resolution_x
K=0.75/FPX
def is_line(o):
    if o.type!='MESH' or o.name.startswith(('Drum ','Origin grid','Common grid')): return False
    xs=[v[0] for v in o.bound_box]; zs=[v[2] for v in o.bound_box]
    return abs(min(xs)+1)<1e-4 and abs(max(xs)-1)<1e-4 and abs(min(zs))<1e-4 and abs(max(zs)-1)<1e-4
lines=[o for o in bpy.data.objects if is_line(o)]
for o in lines:
    act=o.animation_data.action if o.animation_data else None
    base=0.0
    if act:
        c=act.fcurves.find('scale',index=0)
        if c: base=max(k.co.y for k in c.keyframe_points)
    for i in (0,1):
        driver(o,'scale',i,'max(%.8g,%.8g*d)'%(base,K),[('d','LOC_DIFF',(cam,o))])
rep['line_drivers']=len(lines); rep['K']=K
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
rep['objects_left']=len(bpy.data.objects)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('APPLY_V6 DONE',json.dumps(rep),'secs',round(time.time()-t0,1))
