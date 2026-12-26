"""Separate the local display scale from the global angular separation."""
from fleet import *
C=B.spec(str(S),'camera')
E=B.spec(str(S),'entrance')
D=d4
H=V(spec['house_direction']).normalized()
A=V(C['comparison_axis']).normalized()
D0=C['map_distance']
Z=spec['distance']
K=1280*35/36
orig=V(C['map_center']);close=V(C['close_origin']);common=V(C['comparison_origin'])
def path(f):
 t=smooth((f-1630)/262)
 return t*Z,spec['step']+(Z-spec['step'])*t
def basis(n):
 right=V((0,0,1)).cross(n).normalized()
 return right,n.cross(right)
def shot(f):
 if f<=1317:
  t=smooth((f-1)/73);d=(Matrix(E['camera']).translation-O).length
  return D,d+(D0-d)*t,K,V((640,360)).lerp(orig,t),O
 if f<=1470:
  n,d,k,p,v=shot(1630);t=smooth((f-1317)/153)
  return D.lerp(n,t).normalized(),D0+(d-D0)*t,K+(k-K)*t,orig.lerp(p,t),O
 if f<=2065:
  x,r=path(f);t=x/Z
  d=C['close_distance']*(1-t)+C['comparison_lens_distance']*t
  pix=C['close_width']*(1-t)+C['comparison_width']*t
  k=pix*(d-H.dot(A)*r)/(H.cross(A).length*r)
  # Keep the destination inside the frame as soon as the marker enters.
  center=close.lerp(common,t)
  center.y=close.y+(common.y-close.y)*smooth((f-1685)/207)
  return A,d,k,center,O-D*x
 # Approach the house fan without rolling. The mean reaches a point by alignment.
 _,d0,k0,p0,F=shot(2065)
 t=smooth((f-2065)/187);t2=smooth((f-2065)/281)
 n=A.lerp(H,t).normalized()
 z=C['landing_distance']
 dep=(d0-Z)*(z/(d0-Z))**t2
 scale=(k0/(d0-Z))*(1-t2)+K/z*t2
 return n,dep+Z,dep*scale,common.lerp(V((640,360)),t),F
def resolve(f):
 # Keep projected motion smooth as the magnified local difference returns to global scale.
 n,d,k,p,v=shot(f)
 x=V(spec['chosen_tips']['houseboat'])-O
 t=smooth((f-1317)/153);right,up=basis(n);r0,u0=basis(D)
 def on_plane(v,a,b,k,z):
  return V((a.dot(v),b.dot(v)))*k/z
 start=on_plane(x,r0,u0,K,D0-D.dot(x))
 dest=H*spec['step'];a,b=basis(A)
 finish=on_plane(dest,a,b,shot(1470)[2],C['close_distance']-A.dot(dest))
 xy=start.lerp(finish,t);depth=D.dot(x)*(1-t)+A.dot(dest)*t
 return O+n*depth+(right*xy.x+up*xy.y)*((d-depth)/k)
def install(cam):
 frames=[1]+list(range(4,74,3))+[74]+list(range(1317,1471,3))+[1470,1629]+list(range(1630,1892,2))+[1892]+list(range(2065,2346,3))+[2346]
 frames=sorted(set(frames));m=[(f,*shot(f)) for f in frames]
 camera(cam,[(f,p+n*d,p) for f,n,d,k,z,p in m])
 cam.data.clip_start=.0001
 keys(cam.data,'lens',0,[(f,k*36/1280) for f,n,d,k,z,p in m])
 keys(cam.data,'shift_x',0,[(f,(640-z.x)/1280)for f,n,d,k,z,p in m])
 keys(cam.data,'shift_y',0,[(f,(z.y-360)/1280)for f,n,d,k,z,p in m])
 return frames
