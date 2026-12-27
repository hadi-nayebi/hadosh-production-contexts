"""FA-J12: every arrow tail = its Hub. Restore the 27 common-origin shafts from the pre-J11 scene
(rotated TURN^-1 about O_world), then re-lay: tail = Hub | common (FAR_new), far end (tip side) fixed,
radius kept. Fixes j11_rebuild's relay, which chose the end nearer FAR_new as the tail and so kept the
tail at the old hub and moved the tip side (check_scene: 0.853 u off hub on every frame)."""
import bpy, sys, time
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
from mathutils import Vector, Quaternion, Euler
import u5geom as g
t0=time.time()
argv=sys.argv[sys.argv.index('--')+1:]; PRE,OUT=argv[0],argv[1]
sc=bpy.context.scene; OW=g.W(g.O); Q=g.TURN.inverted(); FAR=Vector(bpy.data.objects['Hub | common'].location)
def rot(p): return OW+Q@(Vector(p)-OW)
names=['Shaft | '+k for k in g.names]+['Mean • shaft','House mean • shaft']+['House %02d • shaft'%i for i in range(12)]
with bpy.data.libraries.load(PRE) as (src,dst): dst.objects=list(names)
loaded=list(dst.objects)
for name,old in zip(names,loaded):
    cur=bpy.data.objects[name]; act=cur.animation_data.action
    for fc in list(act.fcurves):
        if fc.data_path in ('location','rotation_quaternion','rotation_euler','scale'): act.fcurves.remove(fc)
    ofcs={(c.data_path,c.array_index):c for c in old.animation_data.action.fcurves}
    def val(path,n,curv,f): return [ofcs[(path,i)].evaluate(f) if (path,i) in ofcs else curv[i] for i in range(n)]
    bb=cur.bound_box; z0=min(v[2] for v in bb); z1=max(v[2] for v in bb)
    cur.parent=None; cur.rotation_mode='QUATERNION'; cur.location=FAR
    for f in range(sc.frame_start,sc.frame_end+1):
        loc=rot(val('location',3,old.location,f)); scl=Vector(val('scale',3,old.scale,f))
        if ('rotation_quaternion',0) in ofcs: qq=Q@Quaternion(val('rotation_quaternion',4,old.rotation_quaternion,f)).normalized()
        else: qq=Q@Euler(val('rotation_euler',3,old.rotation_euler,f),old.rotation_mode).to_quaternion()
        far=loc+qq@Vector((0,0,z1*scl.z))
        v=far-FAR; L=v.length
        if L>1e-9: cur.rotation_quaternion=Vector((0,0,1)).rotation_difference(v/L)
        cur.scale=(scl.x,scl.y,L/(z1-z0) if L>1e-9 else scl.z)
        for i in range(4): cur.keyframe_insert('rotation_quaternion',index=i,frame=f)
        for i in range(3): cur.keyframe_insert('scale',index=i,frame=f)
    for fc in act.fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
    bpy.data.objects.remove(old,do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J12 DONE shafts',len(names),'secs',round(time.time()-t0,1))
