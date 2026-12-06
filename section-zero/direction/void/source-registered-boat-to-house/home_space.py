"""Illustrative homes. Values describe individual examples, not whole building types."""
import cv2 as cv
import numpy as np
from teaching_props import prop,window
from functools import lru_cache

HOMES=[
 ('timber cabin',48,75,'wood'),('wood bungalow',92,32,'wood'),
 ('frame farmhouse',185,115,'wood'),('timber lodge',260,22,'wood'),
 ('brick terrace',78,110,'brick'),('brick duplex',152,45,'brick'),
 ('brick villa',227,84,'brick'),('brick townhouse',101,12,'brick'),
 ('stone cottage',65,143,'stone'),('stone farmhouse',174,94,'stone'),
 ('stone manor',284,135,'stone'),('stone courtyard house',135,56,'stone')]
MATERIALS=['wood','brick','stone']
# Illustrative locations of these twelve particular examples. These codes
# identify nominal groups; their numeric order has no semantic meaning.
LOCATION_CODES=np.array([-1,0,1,-1,0,0,1,-1,-1,1,0,1],float)
INK={'wood':(136,197,237),'brick':(170,146,227),'stone':(204,199,148)}
area_age=np.array([(a,b) for _,a,b,_ in HOMES],float)
area_age=(area_age-area_age.mean(0))*[1.55,-1.63]
# Coordinates in the plane perpendicular to the house mean, before local zoom.
house_plane=area_age/3.2

@lru_cache(None)
def glyph(word,size):
 scale=size/32
 (w,h),base=cv.getTextSize(word,cv.FONT_HERSHEY_DUPLEX,scale,1)
 return scale,w,h,base

def callout(im,word,anchor,places,color,opacity,line,log=None,size=25):
 if opacity<=0:return
 scale,w,h,base=glyph(word,round(size,1))
 # Test the actual composited frame, including all shafts, before placing ink.
 def box(loc):
  x,y=np.rint(loc).astype(int)
  return (x-w//2-10,y-h//2-9,x+(w+1)//2+10,y+(h+1)//2+base+6)
 def score(loc):
  x,y,r,b=box(loc)
  if x<16 or y<16 or r>1264 or b>704:return 10**7
  return int((im[y:b,x:r].max(2)>43).sum())
 best=min(places,key=score)
 x,y,r,b=box(best)
 if log is not None:log(word,(x,y,r,b),score(best))
 center=np.array(best,float)
 edge=np.clip(anchor,[x-3,y-3],[r+3,b+3])
 over=im.copy()
 if np.linalg.norm(anchor-edge)>20:line(over,anchor,edge,np.array(color)*.43,1)
 cv.putText(over,word,(round(center[0]-w/2),round(center[1]+h/2)),cv.FONT_HERSHEY_DUPLEX,scale,color,1,cv.LINE_AA)
 cv.addWeighted(over,opacity,im,1-opacity,0,dst=im)

def local_geometry(q,ease):
 # First see floor area and age in the plane. Then tilt that plane and lift
 # each material into a nominal tier; the codes are not ranks.
 rotate=ease(q,7.9,10.5)*(1-ease(q,32.7,35.2))
 z=np.array([{'wood':1,'brick':0,'stone':-1}[m] for _,_,_,m in HOMES],float)
 heights=np.array([ease(q,10.7,13.9) if m=='wood' else ease(q,16.5,19.4) for _,_,_,m in HOMES])
 yaw=np.radians(17)*rotate
 pitch=np.radians(68)*rotate
 def projection(xy,height):
  x,y=np.asarray(xy).T
  horizontal=x*np.cos(yaw)-y*np.sin(yaw)
  depth=x*np.sin(yaw)+y*np.cos(yaw)
  return np.stack([horizontal,depth*np.cos(pitch)-height*np.sin(pitch)],axis=-1)
 levels=z*128*heights
 levels-=levels.mean()
 return projection,projection(area_age,levels),{m:levels[4*i] for i,m in enumerate(MATERIALS)}

def local_house(im,q,api,labels):
 C,arrow,line,ease,blend=api
 project,points,levels=local_geometry(q,ease)
 mat=ease(q,8.2,10.5)*(1-ease(q,32.6,35.2))
 planes=ease(q,10.3,11.25)*(1-ease(q,32.6,34.1))
 for k,m in enumerate(MATERIALS):
  z=levels[m]
  opacity=planes*(ease(q,10.8,13.9) if k==0 else ease(q,16.5,19.4))
  corners=np.array([[-220,-110],[220,-110],[220,110],[-220,110]])
  quad=np.rint(C+project(corners,z)).astype(np.int32)
  if opacity>.002:
   sheet=im.copy();cv.fillConvexPoly(sheet,quad,INK[m]);cv.addWeighted(sheet,.043*opacity,im,1-.043*opacity,0,dst=im)
   cv.polylines(im,[quad],True,tuple(int(c*.34*opacity) for c in INK[m]),1,cv.LINE_AA)
  onset=[11.9,16.26,16.88][k]
  label_op=ease(q,onset,onset+.28)*(1-ease(q,32.6,34.1))
  labels.append((m,quad[1],[(1015,210+k*126),(1090,205+k*127)],INK[m],label_op))
 axis=ease(q,.35,1.1)*(1-ease(q,7.0,7.7))
 if axis:
  for word,delta,place,delay in [('floor area (sq m)',[240,0],(1010,400),3.05),('age (years)',[0,-155],(525,125),3.65)]:
   op=axis*ease(q,delay,delay+.35)
   if op:
    line(im,C,C+delta,np.array([102,120,116])*op,1)
    labels.append((word,C+delta,[place],(202,214,207),op))
 for i,(_,_,_,m) in enumerate(HOMES):
  arrow(im,C,C+points[i],blend(np.array([134,185,216]),np.array(INK[m]),mat),4.0)
 # The example objects stay outside the diagram during settled comparisons.
 prop(im,'timber-cabin',(264,346),145,window(q,.58,7.62,ease,.65)*.96)
 prop(im,'stone-manor',(962,95),138,window(q,.9,7.62,ease,.65)*.96)
 prop(im,'timber-cabin',(256,289),152,window(q,11.65,15.85,ease,.62)*.93)
 prop(im,'stone-manor',(256,358),145,window(q,16.92,22.6,ease,.66)*.93)
 # Two individual examples make the plane readable without listing twelve names.
 for i,loc in [(0,(282,444)),(10,(925,174))]:
  name,area,age,_=HOMES[i]
  labels.append((f'{name}  /  {area} sq m, {age} yr',C+points[i],[loc],(196,204,209),axis*ease(q,1.15,1.8)))
 if 24<q<31.9:
  op=ease(q,24.1,25.2)*(1-ease(q,30.9,31.8))
  labels.append(('other properties: location, rooms',C+np.array([-223,168]),[(298,620),(290,650)],(155,173,172),op))
