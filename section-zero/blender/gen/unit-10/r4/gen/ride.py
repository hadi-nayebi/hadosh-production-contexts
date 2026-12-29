"""One uninterrupted journey. All bearings, markers and wheels live on the GEN boat axis."""
import bpy,math,json
from math import pi,cos,sin,sqrt,exp
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion
from bisect import bisect_right
from collections import Counter
spec=json.loads(Path(__file__).with_name('rig.json').read_text())
RAIL=[r[1:] for r in spec['railShots']]
GEAR=spec['transport']
GRAM=spec['grammar']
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
  if not o.animation_data.action:o.animation_data.action=bpy.data.actions.new(o.name+' • R4')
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
def textfix(n,size,px,py,c=None,env=None):
 tag=by['Tag | '+n];tag['pixel_size']=float(size)
 for part in ('Text','Shade'):
  o=by[part+' | '+n];clear(o,'location')
  sh=part=='Shade'
  o.location=((px+(.8 if sh else 0))/size,(py-(1.4 if sh else 0))/size,(-.018 if sh else 0))
  if c and not sh:shade(o,c)
  if env:alpha(o,env)
 return tag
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
def travel(p,start,end,t0,t1,pts,env,r=.01,c=white):
 o=dot(p+' • current',start,zero,r,c,env);moves=[]
 for i,v in enumerate(pts):moves.append((t0+(t1-t0)*i/(len(pts)-1),v))
 vec(o,'location',moves)
 return o
def apply(s,objects,mark,base=None):
 global scene,by,frame,group,origin,road,plan,frames,hop,carrier,root,front,track
 scene=s;by=objects;frame=mark;root=Path(base or 'package/filmwork/r3')
 s.frame_set(1)
 group=bpy.data.collections.new('10.4 • Boat and the five steps');s.collection.children.link(group)
 origin=by['boat | origin 0'].data;road=by['Boat • One bearing'];carrier=by['Word | English'];front=by['Landmark | common']
 plan=json.loads((root/'blocking.json').read_text());frames=plan['frames']
 hop=lambda t:frames[round(t*30)][1]
 track=ridecam()
 wagon()
 spaces()
 grammar()
 meet()
 finish()
 s.frame_set(1)
 print('Ride',len(group.objects),'objects',flush=True)
def ridecam():
 # Decelerate towards the grammar plain while the lens swings sideways.
 # Perspective compression holds the common origin back until the five steps depart.
 rail=road.matrix_world.copy();q0=road.rotation_quaternion
 def rot(a,b,c):return Matrix.Rotation(math.radians(-a),3,'Y')@Matrix.Rotation(math.radians(-b),3,'X')@Matrix.Rotation(math.radians(-c),3,'Z')
 cam=scene.camera;ks=[fc(cam,'rotation_quaternion',i)for i in range(4)]
 moves=[];orient=[];journey=[];vals={}
 table=[(110,4.68,765,368,1.388,41,3,0),(111,4.25,796,379,1.44,40,3,0),(112,3.12,885,394,1.72,36,3,-.45),
 (113.15,1.83,990,402,2.18,32,3.6,-.7),(114.55,1.51,1015,411,2.325,32.2,4.6,0),(115.95,1.345,1002,415,2.27,34.35,4.5,1.0),(117.12,1.208,982,394,2.22,35.7,3,-.6),
 (117.82,1.114,988,406,2.21,36.1,2.0,-.45),(119.6,.913,1012,426,2.19,38,2.9,.36),(120.9,.8,1014,427,2.18,38.9,4,.65),
 (121.35,.715,1003,424,2.148,39.4,4,.45),(122.45,.398,904,418,1.98,38.1,3,0),(123.2,.163,758,418,1.68,37.5,3,0),(124,0,678,429,1.44,39,3,0),(125,0,675,442,1.48,40,3,0)]
 last=Quaternion([c.evaluate(frame(36.95)) for c in ks])
 for j in range(37*30,125*30+1):
  t=j/30;_,u,_,_,x,y,d,a,b,c,*e=frames[j];base=(u,x,y,d,a,b,c)
  if t<110:
   yaw,pitch,roll,fx,fy,push=hermite(t,RAIL)
   a+=yaw;b+=pitch;c+=roll;x+=fx;y+=fy;d+=push
  else:
   weight=ramp(t,110,111.5)*(1-ramp(t,123.25,124.0))
   u,x,y,d,a,b,c=[p+(q-p)*weight for p,q in zip(base,hermite(t,table))]
   journey.append((t,q0@(u*Z)))
  r=rot(a,b,c);p=V(((640-x)*d*36/44800,(y-360)*d*36/44800,d))
  eye=u*Z+r@p;orient0=(rail.to_3x3()@r).to_quaternion()
  if last.dot(orient0)<0:orient0.negate()
  moves.append((t,rail@eye));orient.append((t,orient0));last=orient0
  vals[j]=(u,x,y,d,a,b,c)
 assert all(y[0]<=x[0]+1e-6 for x,y in zip(list(vals.values()),list(vals.values())[1:]))
 vec(cam,'location',moves,keep=True);vec(cam,'rotation_quaternion',orient,keep=True)
 vec(carrier,'location',journey,keep=True)
 for w in ['invention','idea','noun']:vec(by['Inheritance | '+w],'location',[(j/30,Z*vals[j][0]) for j in range(3300,3751)],keep=True)
 return vals
def wagon():
 # A pair of geared rollers, pearl rail, and the same tip label collecting its history.
 glass=color('91cbd2');dark=color('102934');brass=color('f5c477')
 arm=by['Optical size | Home']; unit=by['Tag | Home']['pixel_size']
 scene['carriage_reference']='Held to the suffix foot, units follow the inherited optical-scale driver'
 env=fade(31.6,34.7,122,123.93)
 def decal(n,paths,r,c,keys=env):
  o=line('Traveller • '+n,arm,[[V((x/unit,y/unit,z/unit)) for x,y,z in pts] for pts in paths],r/unit,c,keys)
  return o
 def post(n,x,y,r,c,g=env,z=16):
  return dot('Traveller • '+n,arm,V((x,y,z))/unit,r/unit,c,g)
 # Facing the viewer, supported on the original rail. The little brass arms sit behind the wheels.
 decal('coupling',[[(-58,-2,15),(-38,-29,15),(38,-29,15),(58,4,15)],[(-40,-29,15),(-55,-42,15)],[(40,-29,15),(55,-42,15)]],2.35,brass)
 decal('suspension',[[(-43,-28,18),(43,-28,18)],[(-33,-31,18),(33,-31,18)]],1.25,glass)
 for i in (-1,1):
  cx,cy=GEAR['halfAxle']*i,-1.75*i
  near=GEAR['screenDepth']
  # A constant optical offset keeps both faces in front of the deepest rail.
  # Compensate for the resulting magnification, keeping the hub on the bearing.
  fac=1-near*36/(35*1280);cx*=fac;cy*=fac
  post('tyre '+str(i),cx,cy,GEAR['radius']+.5,dark,z=near)
  decal('outer ring '+str(i),[circle(GEAR['radius'],center=V((cx,cy,near+4)))],1.78,brass)
  decal('inner ring '+str(i),[circle(12.0,center=V((cx,cy,near+7)))],.91,glass)
  strokes=[]
  for j in range(4):
   q=2*pi*j/4;u=X*cos(q)+Y*sin(q)
   strokes.append([2*u,11.4*u])
  strokes.append(circle(13.7,u=.04,v=1.62,n=12))
  w=decal('drive '+str(i),strokes,1.68,white);w.location=V((cx,cy,near+18))/unit
  # The phase lives on the final film clock. Axis-angle constructors wrap
  # at pi, which reverses the interpolation between two equivalent quaternions.
  # Write a continuous quaternion for each film frame and both driven wheels.
  newmap=json.loads((Path(__file__).resolve().parent.parent/'conform/clock.json').read_text())['map']
  oldmap=json.loads(Path(__file__).with_name('previous.json').read_text())['map']
  import numpy as np
  output=np.arange(1,len(newmap)+1,dtype=float)
  tgrid=np.arange(len(newmap))/30-14
  span=np.arange(int(newmap[1377]),int(newmap[4140])+2)
  ts=np.interp(span,newmap,tgrid)
  base=np.array([track.get(j,frames[j][1:2]+frames[j][4:10]) for j in range(30*30,125*30+1)])
  u,x,y,d,yaw,pitch,roll=[np.interp(ts,np.arange(len(base))/30+30,col) for col in base.T]
  # Use the foreshortened displacement along the rail as the mechanical input.
  yaw=np.radians(yaw)
  px=np.abs(np.gradient(u))*1244/d*(np.sin(yaw)+(x-640)/1244*np.cos(yaw))
  # The hub has one eccentric index. Govern spoke speed to stay comfortably
  # below a quarter turn per sample during the dive. The reduction gear
  # keeps the index visible even while axial movement is foreshortened.
  raw=0.048+.216*np.tanh(px/(GEAR['radius']*.67))
  kernel=np.hanning(17);kernel/=kernel.sum()
  omega=np.convolve(np.pad(raw,(8,8),mode='edge'),kernel,mode='valid')
  phase=.33+np.cumsum(omega)
  keys=np.interp(span,newmap,oldmap).astype('f')
  for axis,col in enumerate((np.cos(phase*.5),np.zeros(len(phase)),np.zeros(len(phase)),np.sin(phase*.5))):
   if not w.animation_data.action:w.animation_data.action=bpy.data.actions.new(w.name+' • spin')
   c=w.animation_data.action.fcurves.new('rotation_quaternion',index=axis)
   pts=c.keyframe_points;pts.add(len(keys));pts.foreach_set('co',np.column_stack((keys,col)).astype('f').ravel())
   for p in pts:p.interpolation='LINEAR'
   c.update()
  w['rotation_contract']='Positive phase in picture time, one continuous quaternion sample per frame'
  post('axle '+str(i),cx,cy,4.25,brass,z=near+23)
  post('bearing '+str(i),cx,cy,1.92,white,z=near+26)
 # The names are attached when their junction reaches the roller, not while in the distance.
 for sh in ('Shade','Text'):
  o=by[sh+' | Home']
  y=o.location.y
  k=fc(o,'location',1);old=k.evaluate(frame(29))
  series(o,'location',[(29,old),(34.1,(-64-(1.4 if sh=='Shade' else 0))/unit),(121.5,(-64-(1.4 if sh=='Shade' else 0))/unit),(124.35,old)],1,'BEZIER',True)
 for i,(w,t,start,w0) in enumerate(spec['cards']):
  labelcolor=gold if i else white
  y=GEAR['upperBracket']-GEAR['rowStep']*i;v=fade(start,t+.18,121.6+.17*i,123.86+.13*i)
  if i:
   textfix('Family '+w,40,0,y,color('ffe1aa'))
  # Bracket edges and an articulating joint indicate which elements have been taken along.
  parts=[]
  for s in (-1,1):
   parts.extend([[(s*(w0-10),y+18,8),(s*w0,y+18,8),(s*w0,y-18,8),(s*(w0-10),y-18,8)]])
  o=decal('seat '+w,parts,1.45,labelcolor,[(start,0),(t,.97),(t+.79,.54),(121.65,.49),(123.8,.0)])
  if i:
   shift=-32
   vec(o,'location',[(start,(0,shift/unit,0)),(t,(0,0,0)),(123.9,(0,0,0))],mode='BEZIER')
   for role in ('Text','Shade'):
    ob=by[role+' | Family '+w];rest=ob.location.copy()
    vec(ob,'location',[(start,rest+V((0,shift/40,0))),(t,rest),(t+.32,rest+V((0,-.09,0))),(t+.66,rest)],mode='BEZIER')
    alpha(ob,[(start,0),(t-.3,.88),(t+.05,1),(122,.94),(123.9,0)])
   # In the recap each collected name and its physical catches light up in narration order.
   trig=[0,111.34,111.72,112.17][i]
   for sign in (-1,1):
    post(w+' latch '+str(sign),sign*w0,y,3.3,gold,[(t-.3,0),(t+.04,1),(t+.65,.3),(trig-.14,.3),(trig+.03,1),(trig+.26,.32),(121.5,.35),(123.88,0)])
 # Keep the travelling suffix in its own lane when an incoming tip crosses it.
 for sh in ('Shade','Text'):
  ob=by[sh+' | Suffix']
  zw=by['Tag | Suffix']['pixel_size']
  yoff=ob.location.y
  series(ob,'location',[(35,yoff),(62,yoff),(70,.28),(74,.45),(79,yoff),(89,yoff),(95,.52),(98,yoff),(104,yoff),(108,.56),(111,yoff)],1,'BEZIER',True)
 # Small fixed reference bands on the actual shaft resolve parallax and travel speed.
 # Avoid a close pass through the lens by fading each group once well behind the viewer.
 for n in range(0,33):
  paths=[];markers=[];pips=[]
  for j in range(GEAR['bandsPerUnit']):
   z=n+(j+.5)/GEAR['bandsPerUnit']
   if z>32.33:continue
   r=(.014 if j!=0 else .022)*(2.78 if n<=3 else 1.3)
   paths.append(circle(r,center=Z*z,n=16))
   if j==0:
    paths.append(circle(r,center=Z*(z+.018),n=16))
    markers.append([Z*z+.024*Y,Z*z+.043*Y])
   else:pips.append([Z*z+.012*Y,Z*z+.022*Y])
  if not paths:continue
  def passed(z):
   return next((j/30 for j in range(34*30,124*30) if track.get(j,frames[j][1:2])[0]<=z),124.)
  a=max(31.7,passed(n+9)-3);b=min(123.82,passed(n-1.7)+.9)
  env=fade(a,min(a+1.4,b-.8),max(a+1.42,b-.72),b,.74 if n>3 else .94)
  line('Rail • Band %02d'%n,road,paths,.0019 if n>3 else .0032,brass,env)
  line('Rail • Inlay %02d'%n,road,markers+pips,.00148,glass,env)
 # Perspective fibres sprout from the five actual junctions; never a receding star field.
 for k,(w,z,t) in enumerate(plan['pins'][:-1]):
  stop=plan['pins'][k+1][1];endtime=plan['pins'][k+1][2]
  for i in range(3):
   paths=[]
   for j in range((3,5,7,9)[k]):
    q=2*pi*(j+i/3)/((3,5,7,9)[k]);u=[]
    for h in range(43):
     f=h/42;v=q+.22*sin(f*pi)
     mag=(.015+.005*i+.004*k)*sin(pi*f)**.5
     u.append((mag*cos(v),mag*sin(v),z+(stop-z)*f,.34+.65*sin(pi*f)))
    paths.append(u)
   line('Rail • '+w+' filament '+str(i),road,paths,.00123,[brass,white,glass][i],fade(t-3,t, endtime+.1,endtime+1.15,.38 if k<3 else .43))
def spaces():
 # Receding linked grid silhouettes, visible while approaching a named family.
 # Three dark levels reduce line weight away from the current origin.
 for word,begin,t in [('invention',53,73),('idea',73.45,96),('noun',96.1,110),('common',109.9,124)]:
  ob=by['Local map | '+word]
  start=begin+.3
  for prop in ('hide_render','hide_viewport'):series(ob,prop,[(-14,1),(start,0),(t+2.1 if t<124 else 139,1)],mode='CONSTANT')
  series(ob,'["grid_reveal"]',[(start,0),(start+3,1)],mode='BEZIER')
  seq=fade(start,start+3,t-.15,t+1.8,.67) if word!='common' else [(start,0),(113,.31),(116,.29),(119,.23),(123,.49),(126,.62),(132,.43),(138.9,0)]
  series(ob,'["grid_alpha"]',seq,mode='BEZIER')
  # paired concentric, receding latitude marks on each local map.
  hub=by['Landmark | '+word];r=ob.rotation_quaternion.to_matrix()
  for ring in range(2):
   a,b=r@X,r@Y;rad=(.148,.325)[ring] if word!='common' else (.27,.54)[ring]
   paths=[circle(rad,a,b,zero,j*pi/4+.043,(j+1)*pi/4-.043,12) for j in range(8)]
   hue=color('71c3d5') if ring else gold
   env=fade(start+ring*.65,start+2.5+ring*.66,t-.18,t+1.25,.36 if ring else .58) if word!='common' else [(112,0),(114,.24),(118,.07),(122,.07),(124,.41),(130,.23),(134,0)]
   line('Map arc • '+word+' '+str(ring),hub,paths,.00145,hue,env)
 # Sight lines for peripheral bearings are positioned by the named junctions.
 for i,(word,z,t) in enumerate(plan['pins'][1:-1]):
  ps=[]
  for side in (-1,1):
   for j in range(4):
    ps.append([(-.69-.16*j-.45*u*u,side*(.58+.084*j+.34*u),z+(1.18-.21*j)*(1-u),.68-.59*u) for u in [k/16 for k in range(17)]])
  line('Depth • '+word,road,ps,.00325,[gold,sea,verb][i],fade(t-15,t-10,t-.5,t+1.45,.16))
 # Place a living highlight on each of the three names during the approach.
 for i,(word,z,p,begin,end,*_) in enumerate(plan['details'][:6]):
  ob=by['Meeting | '+word+' · shaft']
  path=[V(k.co[:3]) for k in ob.data.splines[0].points]
  travel('Spoke • '+word,ob.parent,None,begin-.68,begin+.12,path[::3]+[V(p)],fade(begin-.68,begin-.41,begin+.11,begin+.45),.008,white)
def grammar():
 # Exchange the illustrative local lens only. The physical class origins do not move.
 hub=by['Adjective family'];a=V(plan['adj']);v=V(plan['details'][-1][2])
 for part in ('Meeting | verbs','Meeting | adjectives','Build','Sail','Adjectives | new','Adjectives | useful','Adjectives | clever'):
  for role in ('shaft','head'):
   o=by[part+' · '+role];clear(o,'hide_render');clear(o,'hide_viewport');o.hide_render=o.hide_viewport=True
 # Saturated directions sweep into separate planes, with geometrically anchored nouns.
 adjpath=pathobj('Family • adjectives',front,a,sea,fade(112.95,113.57,122.6,124.18,.94),112.95,114.43,.0062,bend=(-.01,.08,-.25))[-1]
 vh=by['Meeting label | verbs']
 vpath=pathobj('Family • verbs',front,v,verb,[(116.08,0),(116.44,.98),(117.47,1),(117.94,.52),(120.65,.43),(122.4,.34),(124.05,0)],116.08,116.56,.0065,bend=(-.12,-.16,-.13))[-1]
 textfix('Meet adjectives',41,-94,-68,sea,fade(113.76,114.35,121.27,122.12))
 textfix('Meet verbs',42,-113,1,verb,fade(116.79,116.99,117.63,118.14))
 # The base and the derived forms keep a full original 0.178 vertical step.
 tips=[V(x[1:]) for x in GRAM['adjectives']]
 for i,word in enumerate([x[0] for x in GRAM['adjectives']]):
  pt=tips[i];ref=by['Source word | '+word];ref.location=pt-a
  foot=by['Source | '+word]
  arrive=[114.78,115.1,115.42][i];start=arrive-.51
  ink0=[color('77e0be'),color('9fe6d5'),color('76d8b4')][i]
  env=[(start,0),(arrive-.11,.94),(116,.98),(116.55,.57),(117.42,.58),(117.75,1),(121.31,.95),(122.6,.54),(123.6,0)]
  shaft,head,points=pathobj('Describe • '+word,hub,pt-a,ink0,env,start,arrive+.05,.0052,bend=((-0.1,.088,-.17),(-.023,.12,-.062),(.15,.071,-.092))[i])
  travel('Reading • '+word,hub,None,115.91+i*.04,116.34,points[::-1],fade(115.92,116.03,116.27,116.39),.0115,white)
  # Sweep the step back to its own local junction before moving to the common origin.
  steps=[118,118.72,119.44];t=steps[i];b=[121.12,121.19,121.26][i]
  shift=[(112,pt-a),(b,pt-a)]
  for j in range(1,22):
   u=j/21;idx=(1-smooth(u))*(len(points)-1);k=int(idx)
   p=points[k].lerp(points[min(len(points)-1,k+1)],idx-k)
   shift.append((b+.85*u,p))
  shift.append((122.21+i*.07,zero))
  # Five equal arrows line up side by side for the read, then meet once.
  place=V((-.605+GRAM['stepSpacing']*i,.021,0))
  route=[(122.15+i*.07,zero),(122.65+i*.06,place-a),(123.15,place-a),(124,-a),(125,-a)]
  shift=shift[:-1]+route
  vec(foot,'location',shift,mode='BEZIER')
  textfix('Name '+word,41,[-23,-63,45][i],[-37,7,-35][i],white,[(arrive-.16,0),(arrive+.11,1),(116.11,1),(116.48,.62),(117.38,.62),(117.74,1),(120.18,1),(120.55,0)])
  textfix('Form '+word,41,[0,-2,0][i],29,sea,fade(t-.03,t+.20,120.18,120.55))
  for part in ('shaft','head'):
   ob=by['Ending | '+word+' · '+part]
   alpha(ob,fade(t-.255,t-.015,124.1,124.42))
   long=ob.scale.z;location=ob.location.copy()
   vec(ob,'scale',[(t-.27,(.00001,)*3),(t-.04,(.005,.005,long) if part=='shaft' else (.015,.015,long)),(123.87,(.005,.005,long) if part=='shaft' else (.015,.015,long))],mode='BEZIER')
   if part=='head':vec(ob,'location',[(t-.27,zero),(t-.04,location)],mode='BEZIER')
  # A glint runs up each discussed step in order as the noun arrives.
  point=dot('Result • '+word,foot,zero,.0093,white,fade(t-.24,t-.15,t,t+.21))
  vec(point,'location',[(t-.24,zero),(t,GRAM['suffixHeight']*Y)])
 # A local space for verbs. Two separately voiced, named tips settle before their common stem lights.
 ob=by['Adjective grid'];series(ob,'["grid_alpha"]',[(113.38,0),(114.58,.59),(116.18,.59),(116.6,.23),(117.55,.3),(118.1,.47),(121,.47),(122.36,0)],mode='BEZIER')
 for i,(name,pt,appear) in enumerate([(x[0],x[1:4],x[4]) for x in GRAM['verbs']]):
  vlocal=V(pt)-v;start=appear-.19
  z=pathobj('Do • '+name,vh,vlocal,verb,[(start,0),(appear,.95),(117.51,1),(118.09,.34),(120.5,.26),(121.24,0)],start,appear,.0054,bend=([-.106,-.14,.014],[.094,-.132,.07])[i])[-1]
  tip=new('Action | '+name,None,vh,vlocal)
  label('Do '+name,tip,name,42,(-7,-35),white,fade(appear-.057,appear+.055,117.57,117.89))
  travel('Read • '+name,vh,None,117.25+i*.072,117.54,z[::-1],fade(117.26,117.37,117.51,117.61),.012,white)
 for i,(name,hub0,col0,interval) in enumerate([('Describing',hub,sea,(113.38,114.4,121.33,122.66)),('Doing',vh,verb,(116.18,116.43,117.78,118.47))]):
  env=fade(*interval,.55)
  for j in range(2):
   r=[.074,.146][j]
   paths=[circle(r,X,Y*.34+Z*.95,zero,h*pi/3+.047,(h+1)*pi/3-.047,16) for h in range(6)]
   line('Local orbit • '+name+str(j),hub0,paths,.0025,col0,env)
  if i==1:
   dot('Verbs • local origin',vh,zero,.014,verb,fade(*interval))
   paths=[]
   for j in range(-3,4):
    v0=Y*.2+Z*.9
    paths.extend([[.088*j*X-.25*v0,.088*j*X+.25*v0],[.074*j*v0-X*.28,.074*j*v0+X*.28]])
   line('Local map • verbs',vh,paths,.0019,verb,fade(*interval,.225))
 # This lamp solves the occasional vanishing point during the handoff from map to bundle.
 dot('Family • common spark',front,zero,.0125,white,fade(111.55,112.43,126.7,130))
 for w,base in [('adjectives',adjpath),('verbs',vpath)]:
  t0,t1=(116.12,116.45) if w=='adjectives' else (117.35,117.62)
  travel('Shared • '+w,front,None,t0,t1,base[::-1],fade(t0,t0+.07,t1-.045,t1+.06),.0125,white)
def meet():
 # The house displacement returns next to boat. At contact the three adjective displacements join it.
 holder=new('Recall • house',None,front)
 vec(holder,'location',[(120.36,(.545,.006,.13)),(120.91,(.31,.018,.01)),(121.42,(.134,.022,0)),(122.63,(.017,.021,0)),(123.17,(.017,.021,0)),(124,zero)],mode='BEZIER')
 env=fade(120.39,120.82,124.16,124.44)
 pathobj('Recall • step',holder,GRAM['suffixHeight']*Y,sea,env,120.4,120.8,.005,bend=(0,.085,0))
 label('Recall house',holder,'house',39,(-8,-80),white,fade(120.45,120.78,121.33,121.74))
 cap=new('Recall • houseness',None,holder,GRAM['suffixHeight']*Y)
 label('Recall houseness',cap,'houseness',38,(7,33),sea,fade(120.72,120.94,121.52,122.1))
 for w1 in ['new','useful','clever']:
  q=by['Source | '+w1]
  dot('Join • '+w1,q,zero,.0093,sea,fade(121.2,121.42,123.55,124.1))
 for j,s in enumerate([.043,.073,.13]):
  q=line('Convergence • '+str(j),front,[circle(1,X,Z,n=52)],.034,sea,fade(123.87+.15*j,124.14+.15*j,124.28+.15*j,124.82+.15*j,.85-.16*j))
  sized(q,[(123.84+j*.15,.007),(124.75+.15*j,s*1.74)])
def finish():
 # Within the shared center the directions are visibly laid as bundles even before the full reveal.
 # Every filament is derived from a word record. Spread follows sqrt(count), preserving density.
 sphere=by['Word Sphere | Common origin']
 graph=json.loads(sphere['reference'].as_string())
 roles=['nouns','adjectives','verbs','adverbs','pronouns','prepositions','determiners','conjunctions','interjections']
 cols=[gold,sea,verb,color('bc8ee9'),color('f28097'),color('699de7'),color('8ccfa2'),color('f69565'),color('fbe594')]
 for i,(role,col0) in enumerate(zip(roles,cols)):
  entry=graph['nodes']['grammar:'+role];num=entry['word_count'];d=V(entry['xyz'])
  axis=V((-d.z,d.y,d.x)).normalized() if i else Z
  a=axis.cross(Y).normalized();b=axis.cross(a)
  first=[111,113.17,116.12,122.7,122.92,123.16,123.8,124.12,124.4][i]
  for k in range(3):
   paths=[]
   for j in range(k,num,3):
    phi=j*2.399963+i*.31;rad=sqrt((j+.5)/num)*sqrt(num)*.0061
    p=[]
    for l in range(16):
     u=l/15;f=1-(1-u)**6;v=phi+.37*sin(u*pi)
     pt=axis*u*(4.68 if i==0 else 3.9)+rad*f*(a*cos(v)+b*sin(v))
     p.append((*pt,.43+.7*sin(.5*pi*u)))
    paths.append(p)
   if not paths:continue
   levels=(.14,.093,.074,.044,.043,.043,.042,.045,.045)
   amount=levels[i]*(.75+(.3*k))
   env=[(first,0),(first+(.61 if i<3 else 1.7),amount*(.58 if i<3 else .85))]
   if i<3:env+=[(121.54,amount*.52),(123.96,amount)]
   env+=[(126,amount*1.13),(132,amount*.81),(139.1,amount*.69),(141.67,0)]
   o=line('Core • '+role+' '+str(k),front,paths,.00167 if i!=0 else .00125,tuple(x*(.4+k*.44) for x in col0),env)
   o['filament_count']=len(paths);o['class']=role
   # Start from the hub, never from the opposite side.
   vec(o,'scale',[(first,(.04,)*3),(first+(.92 if i<3 else 2.6),(1,)*3)],mode='BEZIER')
 for n,start in [('word pieces',127.7),('endings',129.5),('noun-forming endings',132.3)]:
  tag=by['On the same suffix | '+n]
  o=line('Ending • '+n,tag,[circle(.045,X,Z,n=32)],.0024,sea,fade(start-.24,start+.29,138.1,139.55,.75))
  sized(o,[(start-.34,.18),(start+.1,1.31),(start+.63,1),(138.3,1)])
 # The suffix stem leads out of the common hub, with a transferred flash at each junction.
 for i,t in enumerate([125.95,129.35,132.15,135.85]):
  o=dot('Suffix • forward '+str(i),front,zero,.016,white,fade(t,t+.34,t+1.33,t+1.8,.96))
  vec(o,'location',[(t,zero),(t+1.8,Y*[.35,.62,.95,1.64][i])],mode='BEZIER')
