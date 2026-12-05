"""Film overlays and camera blocking for the two successive semantic additions."""
import math
from pathlib import Path
from functools import lru_cache
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).parent
fontfile='/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf'
@lru_cache(None)
def textasset(word,sz,col):
 f=ImageFont.truetype(fontfile,sz);w=int(f.getlength(word))+8
 im=Image.new('RGBA',(w,sz+14));draw=ImageDraw.Draw(im)
 draw.text((4,3),word,font=f,fill=(*col,255),anchor='lt',stroke_width=1,stroke_fill=(12,21,25,220))
 return np.asarray(im)[:,:,[2,1,0,3]].copy()
def paste(im,p,x,y,opacity=1):
 if opacity<=0:return
 h,w=p.shape[:2];x,y=round(x),round(y);l,r=max(0,x),min(1280,x+w);u,d=max(0,y),min(720,y+h)
 if r<=l or d<=u:return
 v=p[u-y:d-y,l-x:r-x];a=v[:,:,3:4].astype('float32')*(opacity/255);roi=im[u:d,l:r];roi[:]=roi*(1-a)+v[:,:,:3]*a
def label(im,word,p,opacity=1,col=(206,220,216),sz=23,center=False):
 v=textasset(word,sz,col);paste(im,v,p[0]-(v.shape[1]/2 if center else 0),p[1],opacity)
def e(x,a,b):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
fleet=['canoe','kayak','coracle','catamaran','houseboat','cutter','galleon','trireme','yacht','runabout','longship','ferry','racing shell','tugboat','hovercraft']
images=[cv.imread(str(D/'fleet'/(n+'.png')),-1) for n in fleet]
title=textasset('boatness',40,(229,169,227));cv.imwrite(str(D/'boatness.png'),title)
def overlays(im,t):
 # Top margin alone is used; the current hull passes through a fixed reading position.
 if 12.3<t<22.6:
  opacity=e(t,12.3,14.5)*(1-e(t,20.8,22.6))
  for idx,x in ((4,501),(5,775)):
   paste(im,images[idx],x-105,8,opacity)
   label(im,fleet[idx],(x,100),opacity,sz=18,center=True)
 if 25<t<52.65:
  strength=e(t,25,26.7)*(1-e(t,50.5,52.65))
  for index,(name,sprite) in enumerate(zip(fleet,images)):
   x=510+index*210-(t-26)*112
   if -115<x<1395:
    fade=min(1,max(0,(x+95)/180),max(0,(1380-x)/180))*strength
    paste(im,sprite,x-105,17,fade*.94);label(im,name,(x,109),fade*.95,sz=18,center=True)
 if 48.7<t<54.2:paste(im,title,640-title.shape[1]/2,142,e(t,48.7,50.2)*(1-e(t,52.7,54.2)))
# Purpose groups describe the depicted examples. The racing shell is a race example.
COL=np.array([[128,191,229],[173,158,89],[117,187,112],[188,123,177]],dtype=float)
B=np.array([0.,0.,10.]);HOUSE=np.array([-2.5,3.7,1.1]);PATROL=np.array([-2.,-3.3,2.8])
RECREATION=np.array([3.9,2.,1.4]);TRANSPORT=np.array([3.1,-2.8,2.2]);PUR=[HOUSE,PATROL,RECREATION,TRANSPORT]
# Close purpose plot uses a limited set whose roles can be identified from their designs.
groups=[('houseboat',0,(0,0,0)),('cutter',1,(0,0,0)),('racing shell',2,(.13,.24,0)),('sport kayak',2,(-.16,-.14,.15)),('racing dinghy',2,(.26,-.21,-.10)),('ferry',3,(.15,.15,.1)),('cargo barge',3,(-.22,-.20,.16)),('water taxi',3,(.27,-.15,-.14))]
s=.48
def scene(im,t,flat,old_origin,old_pts,arrow,line,circle):
 if t<55:return
 real_t=t
 # Revisit the boat frame only after the fifth-dimension comparison.
 if t>=60.6:
  if t<115.5:t=60.6+1.3*e(t,60.6,63)
  elif t<117.8:t=61.9+.55*e(t,115.5,117.8)
  elif t<125:t=62.45+(t-117.8)*.80
  else:t=min(74.0,68.65+(t-125)*.91)
 visible=e(t,55,57.75)
 close=e(t,56,59.25)*(1-e(t,59.65,62.35))
 turn=e(t,57.2,59.8)
 wide=e(t,58.7,62.35)
 gal=0.
 yaw=.07+.32*turn+.87*wide+.11*gal
 pitch=.16*turn+.11*wide+.10*gal
 right=np.array([np.cos(yaw),0,np.sin(yaw)])
 look=np.array([-np.sin(yaw)*np.cos(pitch),np.sin(pitch),np.cos(yaw)*np.cos(pitch)])
 up=np.cross(look,right)
 # Dolly away from the tip plane and finally from the family of concept vectors.
 target=(1-wide)*B+wide*np.array([0,.05,5.8])+gal*np.array([.5,.3,1.5])
 distance=7.5+8.7*wide+14*gal
 def proj(v):
  v=np.asarray(v)-target
  return np.array([640.,358.])+np.stack((v@right,-(v@up)),axis=-1)*np.expand_dims(980/(distance-v@look),-1)+gal*np.array([-80.,9.])
 local=proj(B);origin=proj(np.zeros(3))
 def ang(a,b,col,w,alpha=1):
  if alpha<.005:return
  arrow(im,np.asarray(a),np.asarray(b),np.asarray(col)*alpha,w)
 def word(n,p,alpha=1,col=(206,220,216),sz=21):
  label(im,n,p,alpha,col,sz)
 def cluster(v,col,seed,amount=1,scale=.48,tail=None):
  if amount<.005:return
  tail=np.zeros(3) if tail is None else tail
  for ix in range(9):
   q=ix*2.4+seed;delta=scale*np.array([np.cos(q),np.sin(q),np.cos(2*q+.6)])*(.4+.07*ix)
   a=proj(tail);b=proj(v+delta)
   ang(a,a+(b-a)*amount,col*.68,2.3,amount)
  ang(proj(tail),proj(tail+(v-tail)*amount),col,4,amount)
 # The broad reference is coplanar with the tip grid. It enters gradually as
 # the camera widens, making the change in scale readable through the same shot.
 far_grid=e(wide,.80,1.)*(.36+.64*gal)
 if far_grid>.001:
  for q in range(-16,22,4):
   for a,b in [([q,-4,-6],[q,-4,22]),([-16,-4,q],[20,-4,q])]:
    aa,bb=proj(a),proj(b)
    if np.all(np.isfinite([aa,bb])):line(im,aa,bb,np.array([40,49,45])*far_grid,1)
 # Subtle local reference square follows the rotating tip-plane then scales away.
 grid_strength=visible*(1-e(t,60,62))
 if grid_strength>.01:
  for n in range(-3,4):
   for a,b in [([n,-3,0],[n,3,0]),([-3,n,0],[3,n,0])]:
    line(im,proj(B+a),proj(B+b),np.array([45,55,51])*grid_strength,1)
 # The old tips briefly register before being re-sorted; ghost spokes yield to color.
 radial_origin=(1-visible)*old_origin+visible*local
 colors=[]
 for j,(name,k,off) in enumerate(groups):
  end=B+s*PUR[k]+np.array(off)
  tip=(1-visible)*old_pts[[10,12,1,1,3,6,2,4][j]]+visible*proj(end)
  color=COL[k];colors.append(tip)
  ang(radial_origin,tip,color,3.8,visible*(1-.55*wide))
 if close>.02:
  for j,hint,off in [(0,'Home',(-89,-45)),(1,'Patrol',(-76,-17)),(2,'Sport',(6,-48)),(5,'Transport',(9,-8))]:
   pos=colors[j]+off
   opacity=close*(1-e(t,58.9,60.35))
   rgb=tuple(int(v) for v in COL[groups[j][1]][::-1])
   word(hint,pos,opacity,rgb,23)
   word(groups[j][0],pos+[0,27],opacity,sz=18)
 if wide>.001:
  ang(origin,local,[193,121,211],5.8,wide)
  word('boatness',local+[0,15],wide*(1-gal),(228,169,222),23)
 def addition(v,k,source,name,start,copy_start,done,sourceoff,endoff):
  appear=e(t,start,start+1.0);move=e(t,copy_start,done)
  if appear<=0:return
  cluster(v,COL[k],k,appear*(1-.94*gal if k==1 else 1),.34)
  word(source,proj(v)+sourceoff,appear*(1-e(t,74.4,76.5)),sz=23)
  if move>0:
   tail=B*move;delta=v*(1-(1-s)*move)
   ang(proj(tail),proj(tail+delta),COL[k],5.3,1-.86*gal)
   if move>.93:
    word(name,proj(B+s*v)+endoff,e(move,.93,1)*(1-e(t,74.5,76)),sz=20)
 if real_t>=114.4:addition(HOUSE,0,'house','houseboat',59.95,62.45,65.4,(-50,-32),(8,-28))
 if real_t>=125:addition(PATROL,1,'patrol','cutter',68.65,69.75,72.95,(-48,9),(8,0))
 if 60.6<real_t<102.8:
  from higher import show
  amount=e(real_t,60.6,64.4)*(1-e(real_t,101.4,102.8))
  # Preserve the familiar boat tip while the family map expands from it.
  quiet=im.copy()
  quiet[:]=np.array([14,17,15],dtype=np.uint8)
  cv.addWeighted(quiet,amount*.98,im,1-amount*.98,0,im)
  show(im,real_t,local,arrow,line,circle,amount)
 if 101.4<real_t<117.8:
  from tour import tokens
  amount=e(real_t,101.4,102.8)*(1-e(real_t,114.6,117.5))
  cv.addWeighted(np.full_like(im,[14,18,16]),amount*.94,im,1-amount*.94,0,im)
  tokens(im,real_t,amount,line,arrow,circle)
 if real_t>=132.9:
  enter=e(real_t,132.9,134.6)
  # Use free space above the completed three-arrow construction.
  parts=[('boat',333,(228,169,222)),('+',429,(210,221,216)),('a little house',573,(229,191,128)),('≈',731,(210,221,216)),('houseboat',873,(230,202,157))]
  for word0,x,color in parts:
   label(im,word0,(x,75),enter,color,30,center=True)
   if word0 not in ('+','≈'):
    a=np.array([x-12.,128.]);d=np.array([26.,-5.]) if word0=='boat' else np.array([7.,-22.]) if word0=='a little house' else np.array([22.,-11.])
    circle(im,a,3.2,np.array(color[::-1])*enter)
    ang(a,a+d,color[::-1],3.2,enter)
  label(im,'text calculator',(640,16),e(real_t,135.6,138.7),(219,231,221),33,center=True)
