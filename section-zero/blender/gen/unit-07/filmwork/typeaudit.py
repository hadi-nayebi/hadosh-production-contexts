"""Read-only audit of Blender's visible type against camera edges, other visible
text and projected shafts and tips. A shaft passing behind a text box is only
a review candidate. An intersection of visible names merits inspection.
"""
import bpy
import os, sys
from mathutils import Vector
from pathlib import Path
from itertools import combinations
import argparse, json, time

args=argparse.ArgumentParser()
args.add_argument('out',type=Path)
args.add_argument('--step',type=int,default=1)
args.add_argument('--start',type=int,default=1)
args.add_argument('--stop',type=int)
args.add_argument('--min-alpha',type=float,default=.25)
opts=args.parse_args(sys.argv[sys.argv.index('--')+1:])
assert opts.step>0
assert opts.out.suffix=='.json'
t0=time.monotonic()
sc=bpy.context.scene
cam=sc.camera
w,h=1280,720
labels=[o for o in sc.objects if o.type=='FONT']
heads=[o for o in sc.objects if ('• head' in o.name or 'Head | ' in o.name)]
lines=[o for o in sc.objects if ('• shaft' in o.name or 'Shaft | ' in o.name)]
hits={};sizes={};samples={};roll=[];worst=10e6
def active(o):return not o.hide_render and o.color[3]>=opts.min_alpha
def coll(key,obj,frame):
    lst=hits.setdefault(key,{}).setdefault(obj,[])
    if not lst or frame-lst[-1][1]>opts.step:lst.append([frame,frame])
    else:lst[-1][1]=frame
def project(pos):
    q=proj @ pos.to_4d()
    if q.w<1.e-6:return None
    return w/2*(1.+q.x/q.w),h/2*(1.-q.y/q.w)
def bbox(o):
    corners=[project(o.matrix_world @ Vector(v)) for v in o.bound_box]
    if None in corners:return None
    x,y=zip(*corners)
    return min(x),min(y),max(x),max(y)
def cut(a,b,box,margin):
    lo,hi=0.,1.
    for k in [0,1]:
        di=b[k]-a[k];p=box[k]-margin-a[k];q=box[k+2]+margin-a[k]
        if abs(di)<1.e-7:
            if p>0 or q<0:return False
        else:
            u,v=sorted((p/di,q/di))
            if u>hi or v<lo:return False
            lo=max(lo,u);hi=min(hi,v)
    return True
def sep(r,t):
    return max(t[0]-r[2],r[0]-t[2],t[1]-r[3],r[1]-t[3])
def name(o):return o.name.replace('Type | ','').replace(' • shaft','').replace(' • head','')
frames=range(opts.start,min(opts.stop or sc.frame_end,sc.frame_end)+1,opts.step)
for f in frames:
    sc.frame_set(f)
    subjects=[o for o in labels if active(o)]
    if not subjects:continue
    dg=bpy.context.evaluated_depsgraph_get()
    proj=cam.calc_matrix_camera(dg,x=w,y=h) @ cam.matrix_world.normalized().inverted()
    objects={}
    for ob in subjects:
        n=name(ob);r=bbox(ob)
        if r is None:
            coll('behind',n,f);continue
        objects[n]=r
        x0,y0,x1,y1=r
        m=min(x0,w-x1,y0,h-y1)
        if m<0:coll('clipping',n,f)
        elif m<14:coll('near_edge',n,f)
        z=sizes.setdefault(n,dict(max_height=0,max_width=0,min_edge=1.e6,first=f,last=f))
        z.update(max_height=round(max(z['max_height'],y1-y0),1),max_width=round(max(z['max_width'],x1-x0),1),min_edge=round(min(z['min_edge'],m),1),last=f)
    if not roll or len(objects)>roll[0]:roll=[len(objects),f]
    for (n,r),(m,t) in combinations(objects.items(),2):
        d=sep(r,t)
        if d<0:coll('type_overlap',n+' / '+m,f)
        elif d<6:coll('type_close',n+' / '+m,f)
    for ob in heads:
        if not active(ob):continue
        p=project(ob.matrix_world.translation)
        if p is None:continue
        for n,r in objects.items():
            if r[0]-4<=p[0]<=r[2]+4 and r[1]-4<=p[1]<=r[3]+4:coll('near_tip',n+' / '+name(ob),f)
    for ob in lines:
        if not active(ob):continue
        a=project(ob.matrix_world.translation);b=project(ob.matrix_world @ Vector((0,0,1)))
        if a is None or b is None:continue
        for n,r in objects.items():
            if cut(a,b,r,-2):coll('shaft_crossing_box',n+' / '+name(ob),f)
    if f%30==1 or f==sc.frame_end:samples[f]={n:[round(x,1)for x in r] for n,r in objects.items()}
out=dict(scene=Path(bpy.data.filepath).name,objects=len(sc.objects),fps=sc.render.fps,
         frames=len(frames),step=opts.step,alpha_min=opts.min_alpha,
         labels=len(labels),head_count=len(heads),shaft_count=len(lines),
         max_active_and_frame=roll,hits=hits,sizes=sizes,samples=samples)
opts.out.write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
print('TYPE AUDIT',len(frames),'frames',len(labels),'labels',round(time.monotonic()-t0,2),'seconds')
for k,values in hits.items():print(k,len(values),list(values.items())[:6])
