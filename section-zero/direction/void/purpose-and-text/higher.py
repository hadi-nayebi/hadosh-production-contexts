"""Projections of a teaching map onto its coarse classification coordinates."""
import numpy as np,math
from purpose_scene import label,e,COL
# Each example has three within-family coordinates and two category coordinates.
# Each view projects these same five-number points onto a different 3D subspace.
families=[
 ('Human-made',(-.98,.55),[('boats',(.25,-.20,.3)),('houses',(-.72,.58,.8)),('bridges',(.88,.62,-.45))],(145,187,222)),
 ('Natural',(.96,.59),[('driftwood',(-.42,.80,.72)),('cliffs',(.87,-.12,-.68)),('reeds',(-.65,-.57,.28))],(141,190,130)),
 ('Actions',(.02,-.94),[('racing',(.95,.30,.78)),('patrolling',(-1.03,.14,-.55)),('carrying',(.02,-.55,.12))],(204,155,201))]
def show(im,t,boat_tip,arrow,line,circle,strength):
 if strength<=0:return
 expand=e(t,60.75,64.9)
 rotate=e(t,71.35,75.4)
 ret=1-e(t,99.4,102.8)
 view=rotate*ret
 # Move the camera in an arc. A fifth independent coordinate now contributes
 # directly to horizontal separation and then to depth as the view turns.
 def project(v):
  x,y,z,u,w=v
  X=u*300+x*68;Y=w*156+y*60
  Z=200*w+135*u+65*z
  a=.77*view
  px=X*np.cos(a)+Z*np.sin(a)
  pz=Z*np.cos(a)-X*np.sin(a)
  py=Y*np.cos(.33*view)-pz*np.sin(.33*view)
  k=1/(1-.00033*pz*view)
  return np.array([640+px*k,355-py*k])
 zero=np.array([640.,360.])+view*np.array([-65.,52.])
 chart_boat=project([*families[0][2][0][1],*families[0][1]])
 anchor=(boat_tip-chart_boat)*(1-expand)*ret
 # The map unfolds around the existing boat tip instead of replacing it.
 def point_raw(x):return chart_boat+anchor+(x-chart_boat)*(.10+.90*expand)
 zoom_house=e(t,77.10,78.65)*(1-e(t,85.2,86.3))
 zoom_bridge=e(t,85.65,87.55)*(1-e(t,93.3,95.9))
 house_point=point_raw(project([*families[0][2][1][1],*families[0][1]]))
 bridge_point=point_raw(project([*families[0][2][2][1],*families[0][1]]))
 zsum=zoom_house+zoom_bridge
 focus=np.array([640.,360.])*(1-zsum)+house_point*zoom_house+bridge_point*zoom_bridge
 def screen(x):return np.array([640.,360.])+(point_raw(x)-focus)*(1+3.7*zsum)
 m=im.copy()
 if expand<1 or ret<1 or view<1:
  for i in range(-2,3):
   for a,b in [([0,0,0,i*.78,-1.28],[0,0,0,i*.78,1.28]),([0,0,0,-1.70,i*.62],[0,0,0,1.7,i*.62])]:
    line(m,screen(project(a)),screen(project(b)),np.array([36,47,45])*(1-.86*view),1)
 for j,(category,uv,items,col) in enumerate(families):
  amt=e(t,60.8+j*2.6,63.1+j*2.6)
  if not amt:continue
  center=screen(project([0,0,0,*uv]));origin=(1-view)*center+view*screen(zero)
  c=np.array(col)
  # Collection means appear only after the viewer has seen the labeled regions.
  for ix,(word,xyz) in enumerate(items):
   p=screen(project([*xyz,*uv]));p=center+amt*(p-center)
   for k in range(6):
    q=k*2.4;off=np.array([math.cos(q)*6,math.sin(q)*5])
    arrow(m,origin,p+off*expand,c*.73,2.3)
   circle(m,p,2.3,c)
   offsets={
    'boats':(8,2),'houses':(-55,-30),'bridges':(4,-27),
    'driftwood':(-54,-32),'reeds':(-45,6),'cliffs':(9,4),
    'patrolling':(-86,5),'racing':(5,-22),'carrying':(0,8)}
   label(m,word,p+offsets[word],amt*expand*(1-view)*(1-zsum),sz=20)
  if view>.01:
   arrow(m,origin,center,c,5.2)
  titlepos=center+np.array([0.,-127 if j<2 else 76])*(1-view)+np.array([0.,-31 if j<2 else 22])*view
  label(m,category,titlepos,amt*expand*(1-zsum),tuple(col[::-1]),25,center=True)
 if zsum>.001:
  # The remote family fills the frame, revealing the interior of its cluster.
  cvmix(m,np.full_like(m,[14,18,16]),.96*zsum)
  from tour import local
  local(m,0,screen(project([*families[0][2][1][1],*families[0][1]])),t,zoom_house,line,arrow,circle)
  local(m,1,screen(project([*families[0][2][2][1],*families[0][1]])),t,zoom_bridge,line,arrow,circle)
 cvmix(im,m,strength)
def cvmix(im,m,k):
 import cv2
 cv2.addWeighted(m,float(k),im,1-float(k),0,im)
