"""One uninterrupted journey. All bearings, markers and wheels live on the GEN boat axis."""
import bpy,math,json
from math import pi,cos,sin,sqrt,exp
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion
from bisect import bisect_right
from collections import Counter
spec={}
RAIL=[]
GEAR={}
GRAM={}
def smooth(t):
 u=max(0.,min(1.,t));return u*u*(3-2*u)
def ramp(t,a,b):return smooth((t-a)/(b-a))
def hermite(t,rows):
 if t<=rows[0][0]:return rows[0][1:]
 if t>=rows[-1][0]:return rows[-1][1:]
 i=bisect_right([r[0] for r in rows],t)-1
 def deriv(i,j):
  if i==0 or i==len(rows)-1:return 0.
  l,p,r=rows[i-1:i+2];a=p[0]-l[0];b=r[0]-p[0]
  m=(p[j]-l[j])/a;n=(r[j]-p[j])/b
  return 0 if m*n<=0 else 3*(a+b)/((a+2*b)/m+(2*a+b)/n)
 l,r=rows[i:i+2];h=r[0]-l[0];u=(t-l[0])/h
 return tuple(l[j]+(r[j]-l[j])*smooth(u)+u*(1-u)*h*((1-u)*deriv(i,j)-u*deriv(i+1,j)) for j in range(1,len(l)))
def color(h,fac=1):
 if not isinstance(h,str):return tuple(h[:3])
 return tuple(fac*(int(h.lstrip('#')[i:i+2],16)/255)**2.2 for i in (0,2,4))
def pv(x):return V(x)
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0));zero=V((0,0,0))
sea=color('66e5ce',1.15);ink=color('0a2430');gold=color('ffc574',1.12);white=color('fff6dc',1.28);verb=color('69d7ff',1.1);peach=color('ffb06a',1.23)
def fc(o,path,i=0):
 if o.animation_data and o.animation_data.action:return o.animation_data.action.fcurves.find(path,index=i)
def series(o,k,seq,i=0,mode='LINEAR',keep=False):
 c=fc(o,k,i)
 if not c:
  if not o.animation_data:o.animation_data_create()
  if not o.animation_data.action:o.animation_data.action=bpy.data.actions.new(o.name+' • R5')
  c=o.animation_data.action.fcurves.new(k,index=i)
 pts=c.keyframe_points
 pairs=dict((float(frame(t)),float(v)) for t,v in seq)
 if keep:
  L=min(pairs);R=max(pairs)
  for p in pts:
   if p.co.x<L-.02 or p.co.x>R+.02:pairs[float(p.co.x)]=float(p.co.y)
 pairs=sorted(pairs.items())
 pts.clear();pts.add(len(pairs))
 pts.foreach_set('co',[v for row in pairs for v in row])
 for p in pts:
  p.interpolation=mode
  if mode=='BEZIER':p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
 c.update()
def vec(o,k,seq,**kw):
 for i in range(len(seq[0][1])):series(o,k,[(t,v[i]) for t,v in seq],i,**kw)
def clear(o,path):
 if not o.animation_data or not o.animation_data.action:return
 a=o.animation_data.action
 for c in list(a.fcurves):
  if c.data_path==path:a.fcurves.remove(c)
def alpha(o,keys,hide=True):
 if hide:
  for k in ('hide_render','hide_viewport'):series(o,k,[(-14,1),(keys[0][0],0),(keys[-1][0]+.067,1)],mode='CONSTANT')
 series(o,'color',keys,3,'BEZIER')
def fade(a,b,c,d,w=1):return [(a,0),(b,w),(c,w),(d,0)]
def shade(o,c):
 for i,x in enumerate(c[:3]):o.color[i]=x
def new(n,mesh,parent,pos=zero,hue=white,env=None):
 o=bpy.data.objects.new(n,mesh);group.objects.link(o);o.parent=parent;o.location=pos;o.rotation_mode='QUATERNION';o.visible_shadow=False
 if not mesh:o.empty_display_size=.01
 o.color=(*hue,1)
 if env:alpha(o,env)
 return o
def dot(n,par,pt,r,c,g):
 o=new(n,origin,par,pt,c,g);o.scale=(r,)*3;return o
def line(n,par,paths,r,c,env=None):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;d.resolution_u=3;d.materials.append(origin.materials[0])
 for pts in paths:
  s=d.splines.new('POLY');s.points.add(len(pts)-1)
  s.points.foreach_set('co',[x for p in pts for x in (*p[:3],1)])
  if len(pts[0])==4:s.points.foreach_set('radius',[p[3] for p in pts])
 return new(n,d,par,zero,c,env)
def circle(r,a=X,b=Y,center=zero,u=0,v=2*pi,n=36):
 return [center+r*(a*cos(u+(v-u)*j/n)+b*sin(u+(v-u)*j/n)) for j in range(n+1)]
def label(n,parent,body,size,xy,col,env):
 tag=new('Tag | '+n,None,parent);tag['pixel_size']=float(size);tag['text']=body
 c=tag.constraints.new('COPY_ROTATION');c.target=scene.camera;c.owner_space=c.target_space='WORLD'
 probe=new('Range | '+n,None,scene.camera);probe.constraints.new('COPY_LOCATION').target=tag
 scale=new('Optical size | '+n,None,tag)
 for i in range(3):
  d=scale.driver_add('scale',i).driver
  v=d.variables.new();v.name='z';v.type='TRANSFORMS';t=v.targets[0];t.id=probe;t.transform_type='LOC_Z';t.transform_space='LOCAL_SPACE'
  d.expression='max(0.00001,-z)*'+str(size)+'*36/(1280*35)'
 curve=by['Text | Meet verbs'].data.copy();curve.name='Lora | '+n;curve.body=body
 for role in ('Shade','Text'):
  sh=role=='Shade'
  new(role+' | '+n,curve,scale,((xy[0]+(.8 if sh else 0))/size,(xy[1]-(1.4 if sh else 0))/size,-.018 if sh else 0),(.001,.005,.011) if sh else col,env)
 return tag
def frame(t):return 1+t*30
by=bpy.data.objects
scene=bpy.context.scene
origin=by['boat | origin 0'].data
def collection(name):
 global group
 group=bpy.data.collections.new(name);scene.collection.children.link(group)
 return group
def heading(yaw=-18,pitch=-5,roll=0):
 return Matrix.Rotation(math.radians(yaw),3,'Y')@Matrix.Rotation(math.radians(pitch),3,'X')@Matrix.Rotation(math.radians(roll),3,'Z')
F=1280*35/36
def eye(q,x=937,y=485,d=5):
 return q@V(((640-x)*d/F,(y-360)*d/F,d))
def camera(times):
 where=[];rots=[];q0=None
 for t,p,q in times:
  h=q.to_quaternion() if isinstance(q,Matrix) else q
  if q0 and q0.dot(h)<0:h.negate()
  q0=h;where.append((t,p));rots.append((t,h))
 vec(scene.camera,'location',where,keep=True);vec(scene.camera,'rotation_quaternion',rots,keep=True)
def sized(o,seq):
 vec(o,'scale',[(t,(x,)*3) for t,x in seq],mode='BEZIER')
def pathobj(name,parent,end,hue,g,t0,t1,r=.0045,frompt=zero,bend=None):
    end=V(end);a=V(frompt);d=end-a
    control=a+V(bend) if bend else a+d.length*.22*Z
    p=end-(end-control).normalized()*r*8.8
    ps=[(1-u)**2*a+2*(1-u)*u*control+u*u*p for u in (i/48 for i in range(49))]
    o=line(name+' · shaft',parent,[ps],r,hue,g)
    head=new(name+' · head',by['Build · head'].data,parent,zero,hue,g)
    anim=[];rots=[];w=[];lo=[]
    for j in range(26):
      t=t0+(t1-t0)*j/25;u=smooth(j/25);k=min(47,int(u*48))
      v=ps[k].lerp(ps[k+1],u*48-k);q=(ps[k+1]-ps[k]).normalized()
      rad=r*(.015+.985*ramp(u,0,.19))
      quat=q.to_track_quat('Z','Y')
      if rots and quat.dot(rots[-1][1])<0:quat.negate()
      anim.append((t,u));rots.append((t,quat));w.append((t,(rad*3.7,rad*3.7,rad*10.9)));lo.append((t,v-2.1*rad*q))
    series(o.data,'bevel_factor_end',anim);vec(head,'rotation_quaternion',rots);vec(head,'scale',w);vec(head,'location',lo)
    return o,head,ps
def lamp(parent,name,t0,t1,hue=gold,r=.04):
 for i,(k,a) in enumerate(((1,1.0),(1.75,.28),(2.8,.125),(4.3,.055),(6.8,.024))):
  dot('Centre • '+name+' '+str(i),parent,zero,k*r,white if not i else hue,fade(t0,t0+.72,t1-.78,t1,a))
def orient(o,dir):
 o.rotation_quaternion=V(dir).normalized().to_track_quat('Z','Y')
def grid(parent,name,basis,a,b,level=.44,size=.8):
 src=by['Local map | boat'];ob=src.copy()
 if ob.animation_data:
  ob.animation_data.action=None
  for curve in ob.animation_data.drivers:
   for var in curve.driver.variables:
    for target in var.targets:
     if target.id==src:target.id=ob
 group.objects.link(ob);ob.name='Coordinate field • '+name;ob.parent=parent;ob.location=zero;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=basis.to_quaternion();ob.scale=(size,)*3
 for k in ('hide_render','hide_viewport'):series(ob,k,[(-14,1),(a,0),(b+.1,1)],mode='CONSTANT')
 series(ob,'["grid_alpha"]',fade(a,a+1.6,b-1.3,b,level),mode='BEZIER')
 series(ob,'["grid_reveal"]',[(a,0),(a+1.6,1)],mode='BEZIER')
 return ob
def link(name,parent,to,hue,env,start,done,r=.01,bend=None):
 tip=V(to)
 shaft,head,points=pathobj(name,parent,tip,hue,env,start,done,r,bend=bend)
 end=new('Tip R5 • '+name,None,parent,tip)
 return end,shaft,head
def moving(name,ob,points):
 vec(ob,'location',points,mode='BEZIER')
 return ob
