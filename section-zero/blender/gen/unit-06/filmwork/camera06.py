"""Film the measured fleet, follow its house offset to the common hub, then sight along it."""
from fleet import *
C=B.spec(str(S),'camera')
E=B.spec(str(S),'entrance')
D=d4;H=V(spec['house_direction']).normalized();Z=spec['distance']
K=1280*35/36;D0=C['map_distance']
A=orbit(C['comparison_azimuth'],C['comparison_elevation'],1)
N=orbit(C['close_azimuth'],C['close_elevation'],1)
orig=V(C['map_center']);close=V(C['close_origin']);common=V(C['comparison_origin'])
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
def step(f):return smooth((f-1630)/262)
def closing(t):
 # Parallel transport prevents an unintended roll as the camera passes near the pole.
 return Quaternion().slerp(A.rotation_difference(H),t)@qcam(A)
def shot(f):
 if f<=1338:
  t=smooth((f-1)/73);d=(Matrix(E['camera']).translation-O).length
  return D,d+(D0-d)*t,K,V((640,360)).lerp(orig,t),O
 if f<=1630:
  u=ease((f-1338)/132)
  n=D.slerp(N,u)
  return n,D0+(C['close_distance']-D0)*u,K,orig.lerp(close,u),O
 if f<=2065:
  q=step(f);a=C['close_azimuth']*(1-q)+C['comparison_azimuth']*q
  e=C['close_elevation']*(1-q)+C['comparison_elevation']*q
  n=orbit(a,e,1)
  # The moving camera target and the base of the growing copy travel together.
  z=q*Z;v=D.dot(n)
  d=C['close_distance']*(C['comparison_lens_distance']/C['close_distance'])**q
  old=uv(N,D)*K*Z/(C['close_distance']+N.dot(D)*Z)
  desired=old.length*(1-q)+C['comparison_width']*q
  k=desired*(d-z*v)*(d+(Z-z)*v)/(uv(n,D).length*d*Z)
  first=close+V((-old.x,old.y))
  F=first.lerp(common,q);disp=uv(n,D)*k*(Z-z)/(d+(Z-z)*v)
  return n,d,k,F+V((disp.x,-disp.y)),O-D*z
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
 if f>=2252:
  scale=scale0*math.sin(theta)/theta*(1+21*q)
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
 frames=sorted(set([1,74,1338,1470,1630,1892,2065,2252,2346]+list(range(1,75,3))+list(range(1338,1471,2))+list(range(1630,1892,2))+list(range(2065,2347,2))))
 solid(cam,(1,1,1,1));sc.camera=cam;cam.data.clip_start=.0001;cam.data.clip_end=65;cam.data.dof.use_dof=False
 pts=[];rot=[];lens=[];dx=[];dy=[]
 for f in frames:
  n,r,k,p,t=shot(f);a,q=camera_pose(f)
  if rot and q.dot(rot[-1][1])<0:q.negate()
  pts.append((f,a));rot.append((f,q));lens.append((f,k*36/1280));dx.append((f,(640-p.x)/1280));dy.append((f,(p.y-360)/1280))
 vec(cam,'location',pts);vec(cam,'rotation_quaternion',rot)
 for prop,seq in [('lens',lens),('shift_x',dx),('shift_y',dy)]:keys(cam.data,prop,0,seq)
 return frames
