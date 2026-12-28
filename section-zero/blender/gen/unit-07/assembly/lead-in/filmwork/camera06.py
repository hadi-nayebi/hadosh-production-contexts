"""Film the measured fleet, follow its house offset to the common hub, then sight along it."""
from fleet import *
C=B.spec(str(S),'camera')
E=B.spec(str(S),'entrance')
D=d4;H=V(spec['house_direction']).normalized();Z=spec['distance']
K=1280*35/36;D0=C['map_distance']
A=orbit(C['comparison_azimuth'],C['comparison_elevation'],1)
from functools import lru_cache
orig=V(C['map_center']);common=V(C['comparison_origin'])
def ease(x):
 x=min(1,max(0,x))
 return x*x*x*(10+x*(-15+x*6))
def basis(n):
 right=V((0,0,1)).cross(n).normalized()
 return right,n.cross(right)
def uv(n,v):
 a,b=basis(n)
 return V((a.dot(v),b.dot(v)))
def path(f):
 a,b=spec['map_transfer'];q=smooth((f-a)/(b-a))
 return .025*math.expm1(math.log1p(Z/.025)*q)
def tail(f):return O-D*path(f)
def qcam(n):return n.to_track_quat('Z','Y')
launch,land=spec['copy'][0][0],spec['copy'][-1][0]
def step(f):return smooth((f-launch)/(land-launch))
# Keep the approved map basis and the original final push along the house direction.
a0,e0,r0,w0=C['landing_reference']
B0=orbit(a0,e0,1)
landing=B0.rotation_difference(H)@qcam(B0)
arrive=A.rotation_difference(H)@qcam(A)
turn=arrive.inverted()@landing
if turn.w<0:turn.negate()
def closing(t,roll=None):
 # Parallel transport, eased to the locked map basis as the grids trade places.
 if t>=1:return landing.copy()
 return Quaternion().slerp(A.rotation_difference(H),t)@qcam(A)@Quaternion().slerp(turn,smooth(t if roll is None else roll))
def framing(n,d,w):
 return w*(d-Z*n.dot(D))/(Z*uv(n,D).length)
# Carry the projection of boatness along one screen direction. Solve the
# yaw and focal length together for the requested separation and copy size.
# The camera remains level and the actual tips do not move with the camera.
ray=uv(A,D).normalized()
dend=C['comparison_lens_distance']
zend=framing(A,dend,C['comparison_width'])
end_step=zend*Z*uv(A,H).length/(dend-Z*A.dot(H))
def separation(f):
 t=max(0.,min(1.,(f-C['reveal_start'])/(land-C['reveal_start'])))
 return C['comparison_width']*(smooth(t)+C['early_share']*(t*(1-t))**2)
def orbit_level(delta):
 r=D.xy.length
 p=r*math.cos(delta)
 elev=math.atan2(D.z,p)-math.asin((ray.y/ray.x)*r*math.sin(delta)/math.hypot(D.z,p))
 az=math.atan2(D.x,-D.y)-delta
 return orbit(math.degrees(az),math.degrees(elev),1)
group=C['fleet_read']
def grouping(f):
 a,b,c,d=[group[i] for i in ('enter','settle','hold','reset')]
 if f<=a or f>=d:return 0
 return ease((f-a)/(b-a))*ease((d-f)/(d-c))
@lru_cache(None)
def shot(f):
 if f<=1338:
  g=grouping(f)
  if g:
   # Present the measured groups from a lower angle only after reading the selectors.
   # Return along the same path for the handoff of the tails. Never rotate the data.
   yaw=math.degrees(math.atan2(D.x,-D.y))
   pitch=math.degrees(math.asin(D.z))
   n=orbit(yaw+(group['azimuth']-yaw)*g,pitch+(group['elevation']-pitch)*g,1)
   return n,D0+(group['distance']-D0)*g,K,orig.lerp(V(group['center']),g),O
  t=smooth((f-1)/73);d=(Matrix(E['camera']).translation-O).length
  return D,d+(D0-d)*t,K,V((640,360)).lerp(orig,t),O
 if f<land:
  start,rest=C['local_focus']
  focus=smooth((f-start)/(rest-start))
  d=(D0+Z)*(dend/(D0+Z))**focus
  initial=K*uv(D,H).length*spec['step']/(D0-spec['step']*D.dot(H))
  q=spec['copy'][max(0,f-launch)][1]/Z
  base=D*(Z*(1-q))
  tip=base+H*(spec['step']+(Z-spec['step'])*q)
  length=initial+(C['local_step_pixels']-initial)*focus+(end_step-C['local_step_pixels'])*step(f)
  gap=separation(f)
  lo,hi=0.,math.radians(90)
  for i in range(25):
   delta=(lo+hi)*.5
   n=orbit_level(delta) if gap else D
   def project(pt):return uv(n,pt)/(d-n.dot(pt))
   k=length/(project(tip)-project(base)).length
   if not gap:break
   if k*project(D*Z).length<gap:lo=delta
   else:hi=delta
  s=min(1.,gap/separation(launch))
  screen=V((ray.x,-ray.y))
  center=orig.lerp(common+screen*C['comparison_width'],s+s*s*(1-s))
  return n,d,k,center-screen*gap,FAR
 if f<=2065:
  d=C['comparison_lens_distance']
  return A,d,framing(A,d,C['comparison_width']),common,FAR
 _,d0,k0,p0,_=shot(2065)
 u=smooth((f-2065)/187)
 t,g,roll=arrival(f)
 q=closing(t,roll)
 n=q@V((0,0,1))
 theta=A.angle(H)
 scale0=k0/(d0-Z*A.dot(H))
 # The two projected points must converge at an eased rate even while
 # the camera turns. Their distance is Z*scale*sin(theta*(1-t)).
 scale=scale0*sinc(theta)*g/sinc(theta*(1-t))
 k=k0*(1-u)+K*u
 d=Z*n.dot(H)+k/scale
 if f>=2346:
  d=Z*n.dot(H)+K/(K/C['landing_distance'])
 # Keep the target on one path. Solve the film shift for that path using
 # the actual rotated lens plane, including the final house-map basis.
 old=qcam(A).inverted()@H
 initial=p0+V((old.x,-old.y))*(Z*scale0)
 desired=initial.lerp(V((640,360)),u)
 h=q.inverted()@H
 position=desired-V((h.x,-h.y))*(Z*scale)
 return n,d,k,(position if f<2252 else V((640,360))),FAR
def sinc(x):return math.sin(x)/x if abs(x)>1.e-7 else 1.
def arrival(f):
 u=smooth((f-2065)/187)
 w=min(1,max(0,(f-2065)/281))
 # Accelerate the approach gently, then settle on the exact exit pose.
 # A single progress variable governs the angle and the change of scale.
 w=w**2.4*(3.4-2.4*w)
 _,d0,k0,p0,_=shot(2065)
 initial=k0/(d0-Z*A.dot(H))*sinc(A.angle(H))
 g=1+(K/C['landing_distance']/initial-1)*w
 t=1-(1-u)/g
 # Roll sets the screen bearing of the common hub and the sparse title
 # keys. Keep it on its original clock so earlier title handles cannot drift.
 roll=t
 first,last,lag=C['settle_turn']
 if first<f<last:
  # Redistribute aim while roll stays on the original clock. The cubic
  # envelope leaves position, velocity and acceleration unchanged at both
  # ends. Its shoulders spread the rotation across the approach. Solve the
  # scale again so the house follows exactly the same path on screen.
  p=(f-first)/(last-first)
  shoulder=1-2*p
  t-=lag*(4*p*(1-p))**3*(1+.35*shoulder+1.125*shoulder**2)
  g=(1-u)/(1-t)
 return t,g,roll
def camera_pose(f):
 n,r,k,p,t=shot(f)
 if f<=2065:return t+n*r,qcam(n)
 aim,_,roll=arrival(f)
 return t+n*r,closing(aim,roll)
def install(cam):
 frames=sorted(set([1,74,1338,1470,1630,1892,2065,2252,2346]+list(range(1,75,3))+list(range(group['enter'],group['reset']+1))+list(range(1338,land+1))+list(range(2065,2347))))
 solid(cam,(1,1,1,1));sc.camera=cam;cam.data.clip_start=.0001;cam.data.clip_end=65;cam.data.dof.use_dof=False
 pts=[];rot=[];lens=[];dx=[];dy=[]
 for f in frames:
  n,r,k,p,t=shot(f);a,q=camera_pose(f)
  if rot and q.dot(rot[-1][1])<0:q.negate()
  pts.append((f,a));rot.append((f,q));lens.append((f,k*36/1280));dx.append((f,(640-p.x)/1280));dy.append((f,(p.y-360)/1280))
 vec(cam,'location',pts);vec(cam,'rotation_quaternion',rot)
 for prop,seq in [('lens',lens),('shift_x',dx),('shift_y',dy)]:keys(cam.data,prop,0,seq)
 return frames
