"""Unit 9 camera and projection mathematics. Also used in the isolated rail test."""
from bisect import bisect_right
from mathutils import Matrix, Vector as V

def clamp(v):return max(0.,min(1.,v))
def ease(t):t=clamp(t);return t*t*(3-2*t)
def ramp(t,a,b):return ease((t-a)/(b-a))
def rot(axis,ang):return Matrix.Rotation(ang,3,axis)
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
def kf(o,k,f,v):
 setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)

F=1280*35/36.

def bind_camera(cam,E,rail,reference=None):
 """Key the inherited camera and return its local optical pose function."""
 if not all(a[0]<b[0] for a,b in zip(rail,rail[1:])):raise ValueError('Camera times must increase')
 O=V(E['distant_origin'])
 R0=Matrix(E['camera']['optical_world']).to_quaternion().to_matrix()
 en=R0.transposed()@(V(E['english_mean'])-O)
 prior=R0.transposed()@(V(E['camera']['position'])-O)
 cam.rotation_mode='QUATERNION'
 cam.data.type='PERSP';cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL'
 cam.data.clip_start=.0008;cam.data.clip_end=260.;cam.data.lens=35
 cam.data.shift_x,cam.data.shift_y=E['camera']['shift']
 rail[0]=[0,640-F*prior.x/prior.z,360+F*prior.y/prior.z,prior.z,0,0]
 import clock09
 import math
 clock=clock09.curve(clock09.points())
 route=clock09.read('orbit')['camera']
 def pose(t):
  values=pchip(rail,t)
  if reference and 10.2<=t<86.7:
   weight=max(ramp(t,15.73,19.3)*(1-ramp(t,56.2,58.03)),ramp(t,73.37,77.18)*(1-ramp(t,82.85,84.60)))
   base=pchip(reference,t)
   values=[v+(u-v)*weight for u,v in zip(values,base)]
  if 30.35<t<58.70:
   sec=(clock(1+30*t)-1)/30
   w=ramp(t,30.35,32.14)*(1-ramp(t,56.80,58.70))
   x,y,z,a,b=pchip(route,sec)
   orbit=[x,y,z,math.radians(a),math.radians(b)+(math.tau if t>53 else 0.)]
   values=[j+(k-j)*w for j,k in zip(values,orbit)]
  x,y,z,a,b=values;q=rot('Y',b)@rot('X',a)
  return q@V(((640-x)*z/F,(y-360)*z/F,z)),q
 # Compensate the final move for the changing distance to the English mean.
 for r in rail:
  if r[0]>=86.7:
   t,x,y,z,a,b=r; u,v,w=(rot('Y',b)@rot('X',a)).transposed()@en
   tx,ty={86.7:(812,386),88.9:(776,399),90.8:(758,420),93:(731,438)}[t]
   r[1]=640+((tx-640)*(z-w)-F*u)/z;r[2]=360+((ty-360)*(z-w)+F*v)/z
 if reference:reference[-4:]=rail[-4:]
 # Sample the swift transfer to the calculator on every frame.
 # Preserve the original cadence at both camera handoffs.
 priorq=None
 for f in sorted(set(range(1,2704,2)).union(range(900,1762))):
  p,q=pose((f-1)/30);kf(cam,'location',f,O+R0@p);q0=(R0@q).to_quaternion()
  if priorq and priorq.dot(q0)<0:q0.negate()
  kf(cam,'rotation_quaternion',f,q0);priorq=q0.copy()
 for curve in cam.animation_data.action.fcurves:
  for k in curve.keyframe_points:k.interpolation='LINEAR'
 cam['source']='R7 • frame 3294'
 cam['rail']='camera.json'
 cam['handoff']='Continue through B087 without a second landing'
 return pose
