from space08 import *
rail=B.spec(str(S),'camera')
G='01 • Camera paths'
cam=obj('Camera • One journey',bpy.data.cameras.new('08 • 35 mm'),G,root);sc.camera=cam
cam.data.type='PERSP';cam.data.sensor_width=E['camera']['sensor_width'];cam.data.sensor_fit='HORIZONTAL'
cam.data.clip_start=.0008;cam.data.clip_end=145.
cam.data.shift_x,cam.data.shift_y=E['camera']['shift']
target=obj('Aim • focus rail',None,G,root)
target.empty_display_type='SPHERE'
path=[]
for t,a,r,s in rail['approach_sec_angle_distance_shift']:
 Q=A@rot('Y',a)
 pos=Q@(Z*r+X*s)
 if t==0:
  m=Matrix(E['camera']['world']);Q=m.to_quaternion().to_matrix();pos=(m.translation-O)/R
 if t==1.4:
  # Ease from the previous stopped orbit. Keep its field of view through
  # the final labels. Couple focal length and distance during the widening.
  m=Matrix(E['camera']['world']);Q=m.to_quaternion().to_matrix()@rot('Y',.018)
  pos=Q@Z*6.414
  path.append((.18,(m.translation-O)/R,m.to_quaternion().to_matrix(),6.18,E['camera']['lens']))
  path.append((1.63,pos,Q,6.414,E['camera']['lens']))
  Q=A@rot('Y',.103)
  path.append((3.74,Q@Z*5.68,Q,5.68,40.8))
 else:path.append((t,pos,Q,r,35 if t else E['camera']['lens']))
# Flight takes place at a controlled optical tilt above one persistent sphere.
# Interpolate the parameters before projecting the eye into the world. An
# independent track constraint creates an unintended rotation during dollies.
from bisect import bisect_right
def pchip(rows,t):
 if t<=rows[0][0]:return rows[0][1:]
 if t>=rows[-1][0]:return rows[-1][1:]
 i=bisect_right([r[0] for r in rows],t)-1
 def tangent(k,j):
  if k in (0,len(rows)-1):return 0.
  a,b,c=rows[k-1:k+2];l=b[0]-a[0];r=c[0]-b[0]
  s=(b[j]-a[j])/l;w=(c[j]-b[j])/r
  if s*w<=0:return 0.
  return 3*(l+r)/((2*r+l)/s+(2*l+r)/w)
 a,b=rows[i:i+2];dt=b[0]-a[0];f=(t-a[0])/dt
 return [a[j]+(b[j]-a[j])*ease(f)+dt*f*(1-f)*((1-f)*tangent(i,j)-f*tangent(i+1,j)) for j in range(1,len(a))]
flight=[[frame(t),*p] for t,*p in rail['flight_sec_longitude_latitude_altitude_pitch_bank_lens']]
depth_rail=rail['reveal']
def ff(s):return r5ff(s)
reveal=[[ff(t)]for k in ('hold','orbit','side','return')for t in depth_rail[k]]+[[sc.frame_end]]
def lift(t,a,b,part=.216):
 # Integral of a cosine acceleration, constant speed, cosine braking path.
 v=clamp((t-a)/(b-a))
 def lo(x):return (x-part/pi*sin(x*pi/part))*.5/(1.-part)
 if v<part:return lo(v)
 if v>1.-part:return 1.-lo(1-v)
 return (v-.5*part)/(1-part)
def depth(t):
 # Grow the visible origin in proportion to camera distance. The old
 # independent ramp overshot the final position and slid back on screen.
 a,b=depth_rail['orbit'];v=ramp(t,a+.25,b)
 d0=depth_rail['local_depth'];d1=depth_rail['side_depth']
 d=math.exp(interp(math.log(d0),math.log(d1),ramp(t,a,b)))
 return (d/d1)*v/(.30+.70*v)
def land(fo):
 u,v,h,p,b,l=pchip(flight,fo)
 Q=W@rot('Y',u)@rot('X',-v);pos=Q@(Z*(1+h))
 return pos,Q@rot('X',radians(90-p))@rot('Z',radians(b)),l
def pose(t):
 k=depth_rail
 a=lift(t,*k['orbit']);b=ramp(t,*k['return'])
 d0=k['local_depth'];d1=k['side_depth'];d2=k['finish_depth']
 # Constant-rate changes in visual size, with soft acceleration. This
 # avoids a collapse in the middle or a second pullback at the end.
 d=math.exp(interp(interp(math.log(d0),math.log(d1),ramp(t,*k['orbit'])),math.log(d2),b))
 az=interp(-90.*a,k['finish_azimuth'],b)
 Q=A@rot('Z',radians(k['finish_cone']*b))@rot('Y',radians(az))@rot('Z',radians(k['finish_roll']*b))
 f=1280*35/cam.data.sensor_width
 L=spec['reach']*depth(t)
 # Frame actual end points symmetrically instead of guessing a clearance curve.
 v=Q.transposed()@(-L*(A@Z))
 x=640-f*v.x/(2*d-v.z)
 y=360+f*v.y/(2*d-v.z)
 if b>0:
  # Solve depth from each prescribed horizontal endpoint. The origin and
  # the mean approach their final placements without reversing on screen.
  side=f*spec['reach']/(2.*d1)
  x=interp(640+side,k['finish_centroid'][0],b)
  target_tail_x=interp(640-side,k['finish_origin_x'],b)
  d=(f*v.x+(target_tail_x-640)*v.z)/(target_tail_x-x)
  y=360+f*v.y/(2*d-v.z)
  y=interp(y,k['finish_centroid'][1],b)
 return Q@V(((640-x)*d/f,(y-360)*d/f,d)),Q,35.
def approach(fo):return pose(undo_r5_time((fo-1)/30))
def travel():
 last=None
 def add(f,p,Q,l):
  nonlocal last
  q=Q.to_quaternion()
  if last is not None and last.dot(q)<0:q.negate()
  last=q.copy()
  for o,k,v in [(cam,'location',p),(cam,'rotation_quaternion',q),(cam.data,'lens',l),(target,'location',p-Q@Z)]:
   setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
 for t,pos,Q,d,l in path:add(frame(t),pos,Q,l)
 # Approach the horizon from the inspection point, easing out of the orbit.
 first=flight[0][0];start=frame(path[-1][0]);p0,Q0=path[-1][1:3];p1,Q1,_=land(first)
 for fo in range(start+2,first,2):
  q=ease((fo-start)/(first-start))
  add(fo,p0.lerp(p1,q),Q0.to_quaternion().slerp(Q1.to_quaternion(),q).to_matrix(),35)
 for fo in sorted(set(range(first,reveal[0][0],3))|set(range(reveal[0][0],reveal[-1][0]+1,2))|{r[0] for r in flight+reveal}):
  add(fo,*(land(fo) if fo<reveal[0][0] else approach(fo)))
 for o in (cam,cam.data,target):
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    if k.co.x>=start:
     k.handle_left_type=k.handle_right_type='AUTO'
travel()
cam['rail']='camera.json • survey flight and registered retreat'
def bill(o):
 c=o.constraints.new('COPY_ROTATION');c.target=cam;c.owner_space=c.target_space='WORLD'
tones={row['id']:row['color'] for row in E['rays']}
def lit(c,v=.27):
 return tuple(min(1.,a*(1-v)+v*b) for a,b in zip(c,(1,.96,.84)))+(1.,)
def title(n,word,par,p,begin,show,fade,stop,offset=(0,0),g='07 • Names',tint=None,px=26,window2=None):
 # Sizes and offsets are in final frame pixels so far and near type have
 # the same optical weight. Empty remains anchored to its physical endpoint.
 o=obj('Tag | '+n,None,g,par,p);bill(o)
 o['pixel_size']=float(px);o['text']=word
 # World-space distance along the camera optical axis from a transform
 # variable, measured by a child with Copy Location in the camera basis.
 probe=obj('Range | '+n,None,'01 • Camera paths',cam)
 follow=probe.constraints.new('COPY_LOCATION');follow.target=o
 # A camera-space probe must not feed back to its own parent. The size
 # compensation is placed only on a sibling beneath the constrained anchor.
 scale=obj('Optical size | '+n,None,g,o)
 for i in range(3):
  dr=scale.driver_add('scale',i).driver
  d=dr.variables.new();d.name='z';d.type='TRANSFORMS';a=d.targets[0];a.id=probe;a.transform_type='LOC_Z';a.transform_space='LOCAL_SPACE'
  for keyname,name,idtype,owner in [('lens','lens','CAMERA',cam.data),('pt','["pixel_size"]','OBJECT',o)]:
   v=dr.variables.new();v.name=keyname;v.type='SINGLE_PROP';v.targets[0].id_type=idtype;v.targets[0].id=owner;v.targets[0].data_path=name
  dr.expression='max(0.00001,-z)*pt*36/(1280*lens)'
 d=bpy.data.curves.new('Lora | '+n,'FONT');d.body=word;d.font=font;d.size=1.;d.align_x=d.align_y='CENTER';d.resolution_u=10
 d.materials.append(profiles['Origin'].materials[0])
 for sh in (True,False):
  k=obj(('Shade' if sh else 'Text')+' | '+n,d,g,scale)
  # Put the origin wording a little in front of the real XY plane.
  # Z rulers and grid ribbons may otherwise occlude individual letters.
  if n.startswith('Read coordinate') and sh:
   under=d.copy();under.offset=.046;under.resolution_u=10;k.data=under
  if n=='common origin':
   if sh:
    under=d.copy();under.offset=.034;under.resolution_u=10;k.data=under
   k.location.z=4.5
  k.location=((offset[0]+(.7 if sh else 0))/px,(offset[1]-(1.4 if sh else 0))/px,k.location.z+(-.018 if sh else 0))
  k.color=(.002,.007,.014,1.) if sh else (tuple(tint) if tint else (1,.942,.793,1))
  windows=[(begin,show,fade,stop)]+([window2] if window2 else [])
  vis(k,[(a,z) for a,b,c,z in windows])
  opacity(k,[(t,v) for a,b,c,z in windows for t,v in ((a,0),(b,.84 if sh else 1),(c,.84 if sh else 1),(z,0))])
 return o
def fit_cards():
 sc.frame_set(1);bpy.context.view_layer.update()
 for o in list(sc.objects):
  if not o.name.startswith('Text | '):continue
  n=o.name.split(' | ',1)[1];bounds=[V(q) for q in o.bound_box];xs=[b.x for b in bounds];ys=[b.y for b in bounds]
  height=max(ys)-min(ys)
  for prefix in ['Text','Shade']:
   t=bpy.data.objects[prefix+' | '+n]
   # Match x-height, preserve the face's natural descenders.
   fac=max(1.,min(1.59, .535/height))
   t.scale=(fac,)*3
   t.location.x-=(max(xs)+min(xs))*.5*fac
   t.location.y-=(max(ys)+min(ys))*.5*fac
   t['measured_em_height']=height
   parent=t.parent.parent
   if 'clear_lift' in parent:
    start,stop,dx,dy=parent['clear_lift']
    rest=t.location.copy()
    delta=V((dx,dy,0))/parent['pixel_size']
    keys(t,'location',[(start,rest+delta),(stop,rest)])

def canoe():
 import memories08
 memories08.make()
