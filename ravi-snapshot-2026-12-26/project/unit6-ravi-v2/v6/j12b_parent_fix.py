"""FA-J12 finish: check_scene still found 6 fleet shafts 0.853352 u off Hub|common at f2220/2346 and
the Step shaft 0.0059 u off Hub|local. Cause (code): j12_relay_fix set parent=None but left
matrix_parent_inverse from the old parent, so world = mpi @ local shifted those shafts back to the
rotated old hub; the shafts that pass had identity mpi. Fix: identity mpi + no parent on all 27
common shafts, re-lay tail=FAR_new far end kept (idempotent), and set Hub|local to the Step shaft's
own tail (the boatness tip it starts from) so tail == Hub exactly. Prints parents/mpi norms as proof."""
import bpy, sys, time
from mathutils import Vector, Matrix
t0=time.time(); OUT=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene; FAR=Vector(bpy.data.objects['Hub | common'].location)
import json
names=['Shaft | '+k for k in ['canoe','kayak','longship','coracle','runabout','speedboat','galleon',
 'yacht','hovercraft','houseboat','cutter','carrack','trireme']]+['Mean • shaft','House mean • shaft']+['House %02d • shaft'%i for i in range(12)]
diag={}
for name in names:
    o=bpy.data.objects[name]
    mpi=o.matrix_parent_inverse
    diag[name]=dict(parent=o.parent.name if o.parent else None,
                    mpi_off=round((mpi.translation).length,6),
                    mpi_rot=round(max(abs(mpi[i][j]-(1.0 if i==j else 0.0)) for i in range(3) for j in range(3)),6))
    # current world far end, per frame, before touching anything
    bb=o.bound_box; z0=min(v[2] for v in bb); z1=max(v[2] for v in bb)
    act=o.animation_data.action if o.animation_data else None
    far={}
    for f in range(sc.frame_start,sc.frame_end+1):
        sc.frame_set(f); M=o.matrix_world.copy()
        far[f]=(M@Vector((0,0,z1)), o.scale.copy(), M@Vector((0,0,z0)))
    o.parent=None; o.matrix_parent_inverse=Matrix.Identity(4); o.rotation_mode='QUATERNION'; o.location=FAR
    if act:
        for fc in list(act.fcurves):
            if fc.data_path in ('location','rotation_quaternion','rotation_euler'): act.fcurves.remove(fc)
    for f in range(sc.frame_start,sc.frame_end+1):
        fe,scl,te=far[f]; v=fe-FAR; L=v.length
        if (fe-te).length<1e-9 or L<1e-9:   # collapsed/hidden shaft: keep it collapsed, tail at hub
            o.scale=(scl.x,scl.y,0.0)
        else:
            o.rotation_quaternion=Vector((0,0,1)).rotation_difference(v/L)
            o.scale=(scl.x,scl.y,L/(z1-z0))
        for i in range(4): o.keyframe_insert('rotation_quaternion',index=i,frame=f)
        for i in range(3): o.keyframe_insert('scale',index=i,frame=f)
    if act:
        for fc in act.fcurves:
            for k in fc.keyframe_points: k.interpolation='LINEAR'
step=bpy.data.objects['Step • original • shaft']
sc.frame_set(1500); tail=step.matrix_world@Vector((0,0,min(v[2] for v in step.bound_box)))
hub=bpy.data.objects['Hub | local']; old=list(hub.location); hub.location=tail
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J12B DONE diag',json.dumps({k:v for k,v in diag.items() if v['parent'] or v['mpi_off']>1e-6 or v['mpi_rot']>1e-6}),
      'hub_local',old,'->',[round(x,6) for x in tail],'secs',round(time.time()-t0,1))
