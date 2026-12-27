import sys, json, statistics
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector
import grid_prep as gp
og=gp.og; sc=bpy.context.scene
def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector())/8
sc.frame_set(547)
lines=[]
for j in range(3):
    pts=[ctr(sc.objects['Axis %d %d'%(j,i)]) for i in range(-10,10)]
    lines.append((pts[0],(pts[-1]-pts[0]).normalized()))
(p0,d0),(p1,d1)=lines[0],lines[1]
w=p0-p1;b=d0.dot(d1);den=1-b*b
t0=(b*d1.dot(w)-d0.dot(w))/den;t1=(d1.dot(w)-b*d0.dot(w))/den
origin=((p0+d0*t0)+(p1+d1*t1))/2
cf=og._cam_frame(sc.camera,sc); op=og._project(origin,cf)
pins=[o for o in sc.objects if o.name.startswith('Pin |') and o.color[3]>.05]
med=statistics.median([((og._project(ctr(o),cf)[0]-op[0])**2+(og._project(ctr(o),cf)[1]-op[1])**2)**.5 for o in pins])
L=med*op[2]/cf[4]; cam=sc.camera.matrix_world.translation
origin=cam+(origin-cam)*1.12; L*=1.12
out={}
for f in (1,30):
    sc.frame_set(f); cf=og._cam_frame(sc.camera,sc)
    r=dict(origin=og._project(origin,cf))
    for n,a in zip('xy',(d0,d1)): r[n]=og._project(origin+a*L,cf)
    out['f%d'%f]=r
out['L']=L; out['median_pin_px']=med
json.dump(out,open(sys.argv[-1],'w'),indent=1,default=str); print('PROBE U6GEO OK')
