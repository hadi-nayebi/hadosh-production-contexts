"""FA-J11 correction: 'Step - original - shaft' starts at the boatness tip (local hub M), not FAR; the
relay moved it. Restore it from the pre-J11 scene, rotated by TURN^-1 about O_world like everything else.
Location is a constant (the mean point) in the source; rotation/scale are keyed."""
import bpy, sys
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
from mathutils import Vector, Quaternion, Euler
import u5geom as g
argv=sys.argv[sys.argv.index('--')+1:]; PRE,OUT=argv[0],argv[1]
sc=bpy.context.scene; OW=g.W(g.O); Q=g.TURN.inverted()
def rot(p): return OW+Q@(Vector(p)-OW)
with bpy.data.libraries.load(PRE) as (src,dst):
    dst.objects=['Step • original • shaft']
old=dst.objects[0]
cur=bpy.data.objects['Step • original • shaft']
act=cur.animation_data.action
for fc in list(act.fcurves):
    if fc.data_path in ('location','rotation_quaternion','rotation_euler','scale'): act.fcurves.remove(fc)
ofcs={(c.data_path,c.array_index):c for c in old.animation_data.action.fcurves}
def val(path,n,curv,f): return [ofcs[(path,i)].evaluate(f) if (path,i) in ofcs else curv[i] for i in range(n)]
cur.parent=None; cur.rotation_mode='QUATERNION'
cur.location=rot(old.location)
for f in range(sc.frame_start,sc.frame_end+1):
    if ('rotation_quaternion',0) in ofcs: qq=Quaternion(val('rotation_quaternion',4,old.rotation_quaternion,f)).normalized()
    else: qq=Euler(val('rotation_euler',3,old.rotation_euler,f),old.rotation_mode).to_quaternion()
    cur.rotation_quaternion=Q@qq
    for i in range(4): cur.keyframe_insert('rotation_quaternion',index=i,frame=f)
    scl=val('scale',3,old.scale,f)
    for i in range(3):
        cur.scale[i]=scl[i]; cur.keyframe_insert('scale',index=i,frame=f)
for fc in act.fcurves:
    for k in fc.keyframe_points: k.interpolation='LINEAR'
bpy.data.objects.remove(old,do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J11B DONE loc',list(cur.location))
