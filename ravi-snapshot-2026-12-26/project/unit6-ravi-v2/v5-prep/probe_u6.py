import sys, json, collections
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector
import grid_prep as gp
og=gp.og
sc=bpy.context.scene
out={}
pre=collections.Counter(o.name.split(' |')[0].split(' •')[0] for o in sc.objects)
out['prefixes']=pre.most_common(80)
def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector())/8
def vis(f):
    sc.frame_set(f); cf=og._cam_frame(sc.camera,sc); r=[]
    for o in sc.objects:
        if o.type!='MESH' and o.type!='FONT': continue
        a=o.color[3] if o.type=='MESH' else 1
        if o.hide_render or a<.05 or o.matrix_world.to_scale().length<1e-9: continue
        p=og._project(ctr(o),cf)
        if p and -50<=p[0]<=1330 and -50<=p[1]<=770: r.append((o.name,[round(p[0]),round(p[1])],round(a,2)))
    return r
for f in (1,30,555,640,2220,2290,2346):
    v=vis(f); out['vis%d'%f]=dict(n=len(v), names=sorted(collections.Counter(n.split(' |')[0] for n,_,_ in v).items()), sample=v[:200] if f in (1,2346) else [])
fl=[]
for f in list(range(1,654,3))+list(range(2200,2347,3)):
    sc.frame_set(f); fl.append((f,round(gp.onscreen_floor(sc),5)))
out['floor']=fl
# Axis lines origin at f1 and f547
def axis_origin(f):
    sc.frame_set(f); lines=[]
    for j in range(3):
        pts=[ctr(sc.objects['Axis %d %d'%(j,i)]) for i in range(-10,10)]
        lines.append((pts[0],(pts[-1]-pts[0]).normalized()))
    (p0,d0),(p1,d1)=lines[0],lines[1]
    w=p0-p1;b=d0.dot(d1);den=1-b*b
    t0=(b*d1.dot(w)-d0.dot(w))/den;t1=(d1.dot(w)-b*d0.dot(w))/den
    o=((p0+d0*t0)+(p1+d1*t1))/2
    cf=og._cam_frame(sc.camera,sc)
    al=[round(sc.objects['Axis %d 0'%j].color[3],3) for j in range(3)]
    return dict(origin=list(o),ax=list(d0),ay=list(d1),az=list(lines[2][1]),screen=og._project(o,cf),alpha=al,
                cam=list(sc.camera.matrix_world.translation))
out['axis_f1']=axis_origin(1); out['axis_f547']=axis_origin(547)
sc.frame_set(1); out['cam_f1_mat']=[list(r) for r in sc.camera.matrix_world]; out['lens']=sc.camera.data.lens
sc.frame_set(2346); out['cam_f2346_mat']=[list(r) for r in sc.camera.matrix_world]
json.dump(out,open(sys.argv[-1],'w'),indent=1,default=str)
print('PROBE U6 OK')
