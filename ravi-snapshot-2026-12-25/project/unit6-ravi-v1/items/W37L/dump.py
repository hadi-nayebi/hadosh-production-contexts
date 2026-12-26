import bpy, json, sys
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
s=bpy.context.scene; O=bpy.data.objects
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; off=int(a[1]) if len(a)>1 else 0
res={}
for lab,ld,P in (('ID houseboat','ID houseboat • leader',62),('ID cutter','ID cutter • leader',81),('House','Long label',1921)):
    if ld not in O: res[ld]='missing'; continue
    o=O[ld]; r=[]
    for f in range(P-12+off,P+4+off):
        s.frame_set(f); m=o.matrix_world
        p0=w2c(s,s.camera,m@Vector((0,0,0))); p1=w2c(s,s.camera,m@Vector((0,0,1)))
        r.append(dict(f=f,alpha=round(o.color[3],4),sz=round(o.scale.z,5),p0=[round(p0.x*1280,1),round((1-p0.y)*720,1)],p1=[round(p1.x*1280,1),round((1-p1.y)*720,1)],lab_s=round(O[lab].scale.x,4)))
    res[ld]=r
# other leaders named like "* • leader" for a home / patrol
res['leaders']=[n.name for n in O if 'leader' in n.name.lower() or n.name=='Long label']
json.dump(res,open(out,'w'),indent=0)
