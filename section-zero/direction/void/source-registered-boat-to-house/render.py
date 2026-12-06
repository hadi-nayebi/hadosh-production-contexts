from pathlib import Path
from workshop_geometry import origin2,origin3,offsets
from purpose_return import scene as purpose_scene
from identities import color,tint_flat_nameplates,popped_sticker,cleaned_speed_photo
from reveal import pose,stream,glow
import json,math,subprocess as sp
from functools import lru_cache

import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent

cv.setNumThreads(1)
W,H=1280,720
C=np.array([640.,360.])
base=cv.imread(str(D/'Computer-void-start.png'))
mask=np.zeros((H,W),np.uint8);cv.circle(mask,(640,360),23,255,-1)
void=cv.inpaint(base,mask,4,cv.INPAINT_TELEA)
def ease(t,a,b):
 u=float(np.clip((t-a)/(b-a),0,1));return u*u*(3-2*u)
def blend(a,b,k):return (1-k)*a+k*b
def ink(col):return tuple(int(v) for v in np.clip(col,0,255))
def pt(p):return tuple(np.rint(p*16).astype('int32'))
def line(im,a,b,col,w=1):cv.line(im,pt(a),pt(b),ink(col),w,cv.LINE_AA,4)
def circle(im,p,r,col):cv.circle(im,pt(p),round(r*16),ink(col),-1,cv.LINE_AA,4)
def arrow(im,a,b,col,w):
 v=b-a;l=np.linalg.norm(v)
 if l<1:return
 d=v/l;n=np.array([-d[1],d[0]])
 neck=b-d*min(max(8,w*2.7),l*.28);col=np.asarray(col)
 def face(points,c):cv.fillConvexPoly(im,np.rint(np.array(points)*16).astype('int32'),ink(c),cv.LINE_AA,4)
 face([a+n*w*.27,neck+n*w*.45,neck-n*w*.45,a-n*w*.27],col*.82)
 face([a,neck,neck-n*w*.45,a-n*w*.27],col*1.11)
 face([b,neck+n*w,neck-n*w],col*1.05);face([b,neck,neck+n*w],col*.76)
MEAN_INK=(248,218,255)
def boat_origin(im,at,radius=5.5):
 if radius>0:circle(im,at,radius,MEAN_INK)

def rotate(deg):
 a=math.radians(deg);return np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
# Separate physical film cells. Sprockets are transparency cut through the stock.
def film(name):
 pic=cv.imread(str(D/name));h,w=pic.shape[:2];rail=55;edge=28
 stock=np.full((h+2*rail,w+2*edge,4),255,np.uint8)
 stock[:,:,:3]=[38,46,58]
 cv.rectangle(stock,(0,0),(w+2*edge-1,h+2*rail-1),(76,84,95,255),3)
 cv.rectangle(stock,(edge-2,rail-2),(w+edge+1,h+rail+1),(109,122,128,255),2)
 stock[rail:rail+h,edge:edge+w,:3]=pic
 count=round((w+2*edge)/67)
 for x in np.linspace(30,w+2*edge-30,count):
  for y in (rail//2,h+rail+rail//2):
   x0=int(x)-12;y0=y-10
   cv.rectangle(stock,(x0-1,y0-1),(x0+25,y0+21),(88,91,89,255),1)
   stock[y0:y0+21,x0:x0+25]=0
 return stock
cell2=film('Radial-map-snapshot.png');cell3=cleaned_speed_photo(film('Radial-3D-snapshot.png'))
# Source pivot coordinates measured in each actual exposure.
p2=origin2;p3=origin3
s2=.84;s3=.64
tinted_flat=tint_flat_nameplates(cell2,p2,s2)
def layer(im,cell,pivot,origin,matrix,opacity):
 if opacity<.0001:return im
 M=np.column_stack((matrix,origin-matrix@(pivot+[28,55])))
 # Warp only the cell footprint, including the punched-out transparency.
 h,w=cell.shape[:2]
 corners=np.array([[0,0],[w,0],[0,h],[w,h]])@matrix.T+M[:,2]
 lo=np.maximum([0,0],np.floor(corners.min(0)-2).astype(int));hi=np.minimum([W,H],np.ceil(corners.max(0)+2).astype(int))
 if np.any(hi<=lo):return im
 M[:,2]-=lo
 v=cv.warpAffine(cell,M,tuple(hi-lo),flags=cv.INTER_LINEAR)
 roi=im[lo[1]:hi[1],lo[0]:hi[0]]
 alpha=v[:,:,3:4].astype('float32')*(opacity/255)
 roi[:]=roi*(1-alpha)+v[:,:,:3]*alpha
 return im
names=['canoe','kayak','galleon','yacht','runabout','coracle','longship','carrack','trireme','speedboat','houseboat','hovercraft','cutter']
flat,side=offsets(names,s2,s3)
world=json.loads((D/'world.json').read_text());coords=np.array([world['points'][n] for n in names]);depth=(coords[:,:2]-world['origin'][:2])@np.array(world['view'][:2])
FONT=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf',24)
@lru_cache(None)
def plate(word):
 w=int(FONT.getlength(word))+20;i=Image.new('RGB',(w,35),(205,211,191));ImageDraw.Draw(i).text((w/2,17),word,font=FONT,anchor='mm',fill=(37,55,48));return np.array(i)[:,:,::-1]
def nameplate(im,name,end,offset,level):
 from identities import sticker
 pix=popped_sticker(name,level);h,w=pix.shape[:2];at=end+offset;x,y=np.rint(at-[w/2,h/2]).astype(int)
 line(im,end,at,(111,138,125));im[y:y+h,x:x+w]=pix
legacy_durations=[9.7,9.8,9.0,7.0,7.5,9.8,8.0,8.0,8.6,6.2,6.6,9.8,9.6,8.3,9.0,8.7,7.8,8.4,7.7,8.6,8.1,9.5,8.0]
beat_ids=[*range(45,54),"53a",54,"54a",*range(55,66)]
clock=json.loads((D/'review-clock.json').read_text())
beat_ids=[int(n) if n.isdigit() else n for n,_ in clock]
durations=[d for _,d in clock]
starts=np.r_[0,np.cumsum(durations)]
legacy_starts=np.r_[0,np.cumsum(legacy_durations)]
N=round(sum(durations)*30)
O3=C
def turning_offsets(progress):
 # Recover a height for each ray under the oblique end view. The saved
 # artwork supplies both screen projections, including its small perspective offsets.
 x, y = flat.T
 yaw = math.atan2(world['right'][1], world['right'][0])
 tilt = math.radians(85)
 def camera_plane(k):
  return np.column_stack((x*np.cos(k*yaw)-y*np.sin(k*yaw),
       (x*np.sin(k*yaw)+y*np.cos(k*yaw))*np.cos(k*tilt)))
 residual=side-camera_plane(1)
 return camera_plane(progress)+residual*np.sin(progress*tilt)/np.sin(tilt)

def local_offsets(progress):
 # The returning map uses the visible vessels as its local coordinate frame.
 offsets=turning_offsets(progress)
 offsets[-1]=blend(offsets[:-1].mean(axis=0),offsets[-1],progress)
 return offsets-offsets.mean(axis=0)

def plot(progress,local=False,halo=False):
 im=void.copy()
 if halo:glow(im,C,124,1)
 offsets=local_offsets(progress) if local else turning_offsets(progress)
 for idx,n in enumerate(names):
  if n=='cutter' and progress==0:continue
  tip=offsets[idx]
  if n=='cutter' and not local:
   # First seen in the speed photograph. Reveal it beside its close neighbor.
   tip=blend(offsets[names.index('houseboat')],tip,progress)
  arrow(im,C,C+tip,color[n],3.6+1.4*progress)
 circle(im,C,3.6,(171,189,177))
 return im
im2=plot(0)
im3=plot(1)
def labels(im,origin,offsets,pair,level):
 if level<=0:return im
 overlay=im.copy()
 for n,shift in pair:nameplate(overlay,n,origin+offsets[names.index(n)],shift,level)
 return cv.addWeighted(overlay,level,im,1-level,0)
WORD_FONT=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf',48)
# Beat 52 take: measured word onsets including the opening fricatives.
AXIS_CUES=[('size',3.76,(270,28)),('age',4.32,(-217,42)),('speed',4.83,(0,-194))]
def measurement_axes(im,t):
 elapsed=t-sum(durations[:7])-.14
 for name,onset,shift in AXIS_CUES:
  alpha=ease(elapsed,onset-.067,onset+.10)*(1-ease(t,77.5,78.45))
  if alpha<=0:continue
  overlay=im.copy()
  end=C+shift
  line(overlay,C,end,(113,128,121),1)
  font=cv.FONT_HERSHEY_DUPLEX
  (w,h),_=cv.getTextSize(name,font,.65,1)
  xy=tuple(np.rint(end+[-w/2,h/2-13]).astype(int))
  pulse=1+.27*np.sin(np.pi*ease(elapsed,onset-.05,onset+.75))
  (w,h),_=cv.getTextSize(name,font,.65*pulse,1)
  xy=tuple(np.rint(end+[-w/2,h/2-13]).astype(int))
  cv.putText(overlay,name,xy,font,.65*pulse,(203,215,207),1,cv.LINE_AA)
  im=cv.addWeighted(overlay,alpha,im,1-alpha,0)
 return im

def frame(i):
 real=i/30
 index=min(len(durations)-1,max(0,np.searchsorted(starts,real,side="right")-1))
 beat=beat_ids[index]
 fraction=(real-starts[index])/durations[index]
 t=legacy_starts[min(index,19)]+fraction*legacy_durations[min(index,19)]
 
 if t>=68.8:
  from identities import sticker
  t-=min(6.2,max(0.,t-77.4))
  spoken=t-84.0
  # Hold the settled diagram while the voice names its categories.
  if 0<spoken<7.85:visual_time=84.
  elif 7.85<=spoken<9.8:visual_time=84.+(spoken-7.85)*1.8/1.95
  else:visual_time=t-8.0 if spoken>=9.8 else t
  map_phase=None
  if isinstance(beat,int) and beat>=63:
   if beat<66:
    bounds={63:(32.5,38.8),64:(38.8,40.8),65:(40.8,55.4)}
    low,high=bounds[beat];visual_time=121.4+low+(high-low)*fraction
   else:
    visual_time=121.4+55.4;map_phase=beat-66+fraction
  return purpose_scene(visual_time,(C,local_offsets(1),names,void,arrow,circle,labels,ease,blend,glow,line,sticker,color,boat_origin,MEAN_INK,measurement_axes),spoken,map_phase)
 if t<9.7:
  scale=min(1,.008+(i+68)*.992/215)
  extraction=ease(t,5.65,8.75)
  im=plot(0,halo=True) if extraction else void.copy()
  cell=cv.addWeighted(cell2,1-ease(t,4.95,5.6),tinted_flat,ease(t,4.95,5.6),0) if 4.95<t<5.6 else (tinted_flat if t>=5.6 else cell2)
  layer(im,cell,p2,C,np.eye(2)*s2*scale,1-extraction)
  if i==-68:circle(im,C,2.6,(166,178,173))
  return im
 if t<19.5:
  u=t-9.7
  progress=ease(u,.3,3.5)
  im=plot(progress,halo=True)
  opacity=ease(u,3.7,4.95)*(1-ease(u,7.1,9.4))
  layer(im,cell3,p3,C,np.eye(2)*s3,opacity)
  if opacity:
   glow(im,C,124,opacity)
   for j,tip in enumerate(side):arrow(im,C,C+tip,color[names[j]],5)
   circle(im,C,3.6,(171,189,177))
  return im
 if t<28.5:
  progress=1-ease(t,19.85,22.95)
  return plot(progress,halo=True)
 u=t-28.5
 if u>=32.3:
  p=ease(u,32.6,35.2)
  im=plot(p,local=True,halo=True)
  im=measurement_axes(im,t)
  boat_origin(im,C)
  alpha=ease(u,35.3,36.25)
  return labels(im,C,local_offsets(p),[('houseboat',(-82,36)),('cutter',(81,38))],alpha)
 origin,tips,retreat=pose(u,flat[:-1],ease)
 landing=ease(u,24.7,28.10)
 # Reframe all endpoints together so the projected mean stays among them.
 tips=tips+landing*(C-tips.mean(axis=0))
 im=void.copy()
 glow(im,origin,124*(1-.8*retreat),1)
 focus=ease(u,14.15,15.45)*(1-ease(u,24.7,28.1))
 shaft_opacity=1-.40*focus
 shaft_layer=im.copy() if focus else im
 for n,tip in zip(names,tips):arrow(shaft_layer,origin,tip,color[n],3.6)
 if focus:im=cv.addWeighted(shaft_layer,shaft_opacity,im,1-shaft_opacity,0)
 circle(im,origin,3.6-1.25*retreat,(171,189,177))
 stream(im,u)
 mean_growth=ease(u,14.55,16.65)
 mid=tips.mean(axis=0)
 if mean_growth:
  # Aim down the mean and register its end-on tip at the workshop pivot.
  head=blend(origin,mid,mean_growth)
  arrow(im,origin,head,MEAN_INK,11.0)
  circle(im,origin,2.4,(192,189,190))
  boat_origin(im,head,5.5*landing)
 word=ease(u,20.35,21.15)*(1-ease(u,23.7,24.65))
 if word:
  label_layer=Image.fromarray(im[:,:,::-1])
  draw=ImageDraw.Draw(label_layer)
  draw.text((640,316),'boatness',anchor='mm',font=WORD_FONT,fill=(230,186,230))
  overlay=np.array(label_layer)[:,:,::-1].copy()
  line(overlay,np.array([640.,345.]),(origin+mid)/2,(130,97,134),1)
  im=cv.addWeighted(overlay,word,im,1-word,0)
 return im
if __name__=='__main__':
 enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-bf','0','-g','60','-pix_fmt','yuv420p',str(D/'picture.mp4')],stdin=sp.PIPE)
 for i in range(-68,N):enc.stdin.write(frame(i).tobytes())
 enc.stdin.close();assert enc.wait()==0
