"""Film the measured fleet, follow its house offset to the common hub, then sight along it."""
from fleet import *
C=B.spec(str(S),'camera')
E=B.spec(str(S),'entrance')
D=d4;H=V(spec['house_direction']).normalized();Z=spec['distance']
K=1280*35/36;D0=C['map_distance']
A=orbit(C['comparison_azimuth'],C['comparison_elevation'],1)
N=orbit(C['close_azimuth'],C['close_elevation'],1)
orig=V(C['map_center']);near=V(C['local_center']);common=V(C['comparison_origin'])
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
def closing(t):
 # Parallel transport, eased to the locked map basis as the grids trade places.
 if t>=1:return landing.copy()
 return Quaternion().slerp(A.rotation_difference(H),t)@qcam(A)@Quaternion().slerp(turn,smooth(t))
def framing(n,d,w):
 return w*(d-Z*n.dot(D))/(Z*uv(n,D).length)
def shot(f):
 if f<=1338:
  t=smooth((f-1)/73);d=(Matrix(E['camera']).translation-O).length
  return D,d+(D0-d)*t,K,V((640,360)).lerp(orig,t),O
 if f<=launch:
  # Look along boatness. Both origins project to one point. Ease toward the
  # houseboat without exposing the shaft behind it. Frame the true difference.
  start,rest=C['local_focus']
  u=.93*smooth((f-start)/(rest-start))+.07*smooth((f-start)/(launch-start))
  d=(D0+Z)*(C['close_distance']/(D0+Z))**u
  step3=H*spec['step']
  initial=K*uv(D,step3).length/(D0-step3.dot(D))
  wanted=initial+(C['local_step_pixels']-initial)*u
  k=wanted*(d-Z-step3.dot(D))/uv(D,step3).length
  return D,d,k,orig.lerp(near,u),FAR
 if f<land:
  # Film the travelling arrow with the same clock as the physical copy.
  # Its base rides the mean. The lens follows the real step as it grows.
  turn,apex=C['copy_arc']
  a=smooth(min(1.,(f-launch)/(turn-launch))**C['return_curve'])
  v=smooth((f-turn)/(land-turn))
  n=D.slerp(N,a) if f<turn else orbit(C['close_azimuth']*(1-v)+C['comparison_azimuth']*v,C['close_elevation']*(1-v)+C['comparison_elevation']*v,1)
  d=C['close_distance']*(C['comparison_lens_distance']/C['close_distance'])**v
  q=step(f)
  base=D*(Z*(1-q))
  apex3=base+H*(spec['step']+(Z-spec['step'])*q)
  def project(u):return uv(n,u)/(d-u.dot(n))
  final=framing(A,C['comparison_lens_distance'],C['comparison_width'])*Z*uv(A,H).length/(C['comparison_lens_distance']-Z*A.dot(H))
  pixels=C['local_step_pixels']+(final-C['local_step_pixels'])*q**C['copy_growth_power']
  k=pixels/(project(apex3)-project(base)).length
  relative=k*project(base)
  x=near.x+(common.x-near.x)*q
  y=near.y+(apex-near.y)*smooth((f-launch)/(turn-launch))+(common.y-apex)*v
  return n,d,k,V((x-relative.x,y+relative.y)),FAR
 if f<=2065:
  d=C['comparison_lens_distance']
  return A,d,framing(A,d,C['comparison_width']),common,FAR
 _,d0,k0,p0,_=shot(2065)
 u=smooth((f-2065)/187)
 theta=A.angle(H)
 t=arrival(f)
 n=closing(t)@V((0,0,1))
 scale0=k0/(d0-Z*A.dot(H))
 # Keep the approaching origin in frame. Its separation from the tip
 # decreases smoothly even as the house plane expands to fill the view.
 q=smooth((f-2140)/206)
 scale=(scale0 if u<.00001 else scale0*math.sin(theta)*(1-u)/math.sin(theta*(1-u))) if u<.999999 else scale0*math.sin(theta)/theta
 scale*=1+21*q
 # Match the exit scale and motion inherited from the previous cut.
 locked=framing(B0,r0,w0)/(r0-Z*B0.dot(H))*math.sin(B0.angle(H))/B0.angle(H)
 target=locked*(1+21*q)
 scale+=(target-scale)*smooth((f-2165)/87)
 if f>=2252:
  scale=target
  scale=scale*(1-smooth((f-2252)/94))+K/C['landing_distance']*smooth((f-2252)/94)
 k=k0*(1-u)+K*u
 d=Z*n.dot(H)+k/scale
 return n,d,k,p0.lerp(V((640,360)),u),FAR
def arrival(f):
 u=smooth((f-2065)/187)
 q=smooth((f-2140)/206)
 a=A.angle(H)
 if f<=2140:return u
 return 1-math.asin(math.sin(a*(1-u))/(1+21*q))/a
def camera_pose(f):
 n,r,k,p,t=shot(f)
 return t+n*r,(qcam(n) if f<=2065 else closing(arrival(f)))
def install(cam):
 frames=sorted(set([1,74,1338,1470,1630,1892,2065,2252,2346]+list(range(1,75,3))+list(range(1338,land+1))+list(range(2065,2347))))
 solid(cam,(1,1,1,1));sc.camera=cam;cam.data.clip_start=.0001;cam.data.clip_end=65;cam.data.dof.use_dof=False
 pts=[];rot=[];lens=[];dx=[];dy=[]
 for f in frames:
  n,r,k,p,t=shot(f);a,q=camera_pose(f)
  if rot and q.dot(rot[-1][1])<0:q.negate()
  pts.append((f,a));rot.append((f,q));lens.append((f,k*36/1280));dx.append((f,(640-p.x)/1280));dy.append((f,(p.y-360)/1280))
 vec(cam,'location',pts);vec(cam,'rotation_quaternion',rot)
 for prop,seq in [('lens',lens),('shift_x',dx),('shift_y',dy)]:keys(cam.data,prop,0,seq)
 return frames
