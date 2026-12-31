"""Continuous local projection. All teaching objects refer to the original arrows."""
from pathlib import Path as P
import bpy,sys,json
import numpy as np
from mathutils import Vector as V,Quaternion as Q
import revise4 as R,materials as m,arrows,motion,map6 as A,r4data as D,wall6
from animate import channel,vector,visible
from timeline5 import F
s=bpy.context.scene;O=s.objects;cam=s.camera
H=motion.H;C=motion.C;B=A.B
def curve(o,k,i):return R.fc(o,k,i)
def vals(o,k,f,n=3):
 return np.array([R.get(o,k,i,int(f)) for i in range(n)])
def tab(o,k,fs,n=3):
 return np.array([[fc.evaluate(int(f))for f in fs] if (fc:=curve(o,k,i)) else np.full(len(fs),getattr(o,k)[i]) for i in range(n)]).T
def apply(o,k,fs,x):
 for i,v in enumerate(np.asarray(x).T):R.replace(o,k,i,fs[0],fs[-1],fs,v)
def fixed(o,k,fs,val):
 apply(o,k,fs,np.repeat([val],len(fs),axis=0))
def smooth(t,a,b):
 x=np.clip((t-a)/(b-a),0.,1.)
 return x*x*x*(10+x*(-15+6*x))
def tint(o,rows):
 for i in range(4):R.edit(o,'color',i,[(t,c[i])for t,c in rows])
def empty(name,pt):
 a=m._new(s,'R6 '+name,None,'Drawing');a.location=V(pt);a.empty_display_size=.0005
 return a
ink={'wood':(1.,.60,.263),'brick':(1.,.352,.25),'stone':(.50,.80,1.)}
gold=m.GOLD;cream=m.CREAM;pale=(.73,.891,.96)
def reset():
 for o in list(O):
  if o.type not in ['CURVE','MESH','FONT','SURFACE']:continue
  if o.name.startswith(('Material | ','Wood stem ','Wood displacement ','Compare cabin','Compare hut','Word light ','Sample | ','Evidence | ','Matched dimensions','Mean light | wood','Mean mark | wood','Type | word ','Home ')):
   # The small local illustrations are replaced with instances of the same curves.
   # No later shared text, geometry, or illumination is retired here.
   fc=curve(o,'hide_render',0)
   if fc and (fc.range()[0]>8260 or fc.range()[1]<4801):continue
   if o.name.startswith('Word light ') and fc and fc.range()[1]>8250:continue
   if o.name.startswith('Type | word ') and o.name[12:] not in D.HOMES:continue
   R.disable(o)
   if o.name.startswith('Home pin '):visible(o,[(4553,4893)])
 for k in ['shaft','head']:
  x=O['arrow/step.wood/'+k]
  R.alpha(x,[(253.25,0.),(266.49,0.),(266.98,1.),(267.14,1.)])
def camera_window(k,fs,x):
 # Preserve all inherited Bezier handles exactly. A linear rebuild of the
 # entire curve would alter the untouched sections between their keys.
 for j,v in enumerate(np.asarray(x).T):
  original=curve(cam,k,j)
  prev=[];nxt=[]
  for key in original.keyframe_points:
   f=key.co.x
   if fs[0]<=f<=fs[-1]:continue
   r=[f,key.co.y]
   if key.interpolation=='BEZIER':r.extend([*key.handle_left,*key.handle_right])
   elif key.interpolation=='CONSTANT':r.append(0)
   else:assert key.interpolation=='LINEAR'
   (prev if f<fs[0] else nxt).append(r)
  R.remove(cam,k,j)
  channel(cam,k,j,prev+list(zip(fs,v))+nxt)
def orbit():
 global Qs,Ps
 fs=np.arange(F(165.4),F(258.5)+1)
 baseQ=Q(vals(cam,'rotation_quaternion',F(235),4)).normalized()
 baseP=V(vals(cam,'location',F(235))-H).normalized()
 op=tab(cam,'location',fs);oq=tab(cam,'rotation_quaternion',fs,4)
 Ps=[];Qs=[];prev=None
 for i,f in enumerate(fs):
  t=(f-1)/30
  mix=float(smooth(t,165.4,171.68)*(1-smooth(t,248,258.5)))
  theta=28-33*smooth(t,164,211)+24*smooth(t,211,245)-15*smooth(t,245,261)
  r=.239-.024*smooth(t,178,207)+.011*smooth(t,210,229)-.012*smooth(t,230,247)
  turn=Q(V(B[:,2]),np.deg2rad(theta))
  first=Q(oq[i]).normalized()
  target=turn@baseQ
  q=first.slerp(target,mix).normalized()
  if prev is not None and prev.dot(q)<0:q.negate()
  oldOff=V(op[i]-H)
  dist=oldOff.length*(1-mix)+r*mix
  pos=V(H)+(q@(first.inverted()@oldOff.normalized()).lerp(baseQ.inverted()@baseP,mix).normalized())*dist
  Ps.append(tuple(pos) if mix>0 else op[i]);Qs.append(tuple(q) if mix>0 else oq[i]);prev=q
 camera_window('location',fs,Ps);camera_window('rotation_quaternion',fs,Qs)
def directions():
 fs=np.arange(4893,8231);t=(fs-1)/30
 gain=.02+.98*smooth(t,(4893-1)/30,(4965-1)/30)
 tail=C+smooth(t,166.56,170.67)[:,None]*(H-C)
 for i,n in enumerate(D.HOMES):
  tip,rod,bend=[O['arrow/home.'+n+'/'+k] for k in ('head','shaft','bend')]
  end=H+gain[:,None]*(A.pos[i]-H)
  length=tab(tip,'scale',fs)[:,2]
  local=smooth(t,165.9,170.9)*(1-smooth(t,263.2,266.68))
  radii=tab(tip,'scale',fs)[:,0]
  length=length*(1-local)+.0037*local
  radii=radii*(1-local)+.00113*local
  sr=tab(rod,'scale',fs)[:,0]*(1-local)+.000328*local
  unit=end-tail;norm=np.linalg.norm(unit,axis=1);unit/=norm[:,None]
  prev=Q(vals(tip,'rotation_quaternion',4893,4));rows=[]
  for v in unit:
   prev=arrows.orient(v,prev);rows.append(tuple(prev))
  apply(tip,'location',fs,end);apply(tip,'scale',fs,np.column_stack((radii,radii,length)))
  apply(tip,'rotation_quaternion',fs,rows)
  stop=8006-4893
  apply(rod,'rotation_quaternion',fs[:stop],rows[:stop])
  apply(rod,'scale',fs[:stop],np.column_stack((sr,sr,norm-length))[:stop])
  apply(rod,'location',fs[:stop],tail[:stop])
  cf=bend.data
  span=np.arange(8006,8230)
  origins=np.array([[curve(cf,'splines[0].bezier_points[0].co',j).evaluate(int(f))for j in range(3)]for f in span])
  bad=np.linalg.norm(origins-H,axis=1)<1e-6;origins[bad]=H+1e-5*(C-H)
  _,path=motion._house_turn(origins,np.broadcast_to(A.pos[i],origins.shape),length[span-4893])
  for ix in range(4):
   for off,key in [(-1,'handle_left'),(0,'co'),(1,'handle_right')]:
    idx=ix*3+off
    if not 0<=idx<=9:continue
    for j in range(3):
     field=f'splines[0].bezier_points[{ix}].{key}'
     R.remove(cf,field,j);channel(cf,field,j,list(zip(span,path[:,idx,j])))
  group=next(k for k,v in D.GROUPS.items()if n in v)
  br=group=='brick';st=group=='stone';wo=group=='wood'
  for ob in [tip,rod]:
   col=tuple(vals(ob,'color',4940));new=ink[group];source=tuple(vals(ob,'color',F(267.3),4))
   if ob==rod:new=tuple(.86*v for v in new)
   def level(v):return (*col,v)
   def seen(v):return (*new,v)
   rows=[(166.,tuple(vals(ob,'color',F(166),4))),(170.,level(.92)),(172.6,level(.91)),
    (174.3,level(1 if n in ('cabin','cottage','mansion')else .49)),(177.24,level(1 if n in ('cabin','cottage','mansion')else .49)),
    (178.1,level(1 if n=='cave' else .38)),(183.56,level(1 if n=='cave' else .38)),(184.75,level(.93)),(195.53,level(.93)),
    (196.92,level(1 if n in ('villa','high-rise') else .22)),(204.8,level(1 if n in ('villa','high-rise') else .22)),
    (206.81,seen(1) if n in ('villa','high-rise') else level(.22)),(207.8,seen(1) if n in ('villa','high-rise')else level(.22)),
    (209.33,seen(1)if br else level(.245)),(211.55,seen(1)if br else level(.245)),(212.7,seen(.89) if br else level(.88)),
    (215.7,seen(.89) if br else level(.88)),(217.24,seen(1)if br else level(.19)),(221.9,seen(1)if br else level(.19)),
    (223.3,seen(.8)if br else level(.79)),(226.91,seen(.8)if br else level(.79)),(228.98,seen(1 if n=='villa'else .28)if br else level(.16)),
    (232.03,seen(1 if n=='villa'else .28)if br else level(.16)),(233.58,seen(1) if br else level(.18)),
    (239.76,seen(1) if br else level(.18)),(242.24,seen(.62)if br else level(.18)),
    (246.2,seen(.62)if br else level(.18)),(249.11,seen(.13 if n=='villa'else .27)if br else level(.22)),(252.85,seen(.13 if n=='villa'else .27)if br else level(.22)),
    (254.76,level(1)if st else seen(.27)if br else level(.18)),(256.7,level(1)if st else seen(.27)if br else level(.18)),
    (258.45,seen(.57 if st else .24)if not wo else level(.18)),(259.56,seen(.57 if st else .24)if not wo else level(.18)),
    (260.6,level(1)if wo else seen(.26)),(263.21,level(1)if wo else seen(.26)),(264.83,seen(.61 if wo else .31)),(266.32,seen(.46)),(267.3,source)]
   tint(ob,rows)

 s['display_coordinates']=json.dumps(A.T6.tolist())
 s['comparison']='One view at landing. Equal-distance joint frequencies and equal-volume weight. The example is illustrative.'
