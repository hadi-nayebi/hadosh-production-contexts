from pathlib import Path
import json,math,subprocess as sp
from functools import lru_cache
from perspective import geometry,halo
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
cell2=film('Radial-map-snapshot.png');cell3=film('Radial-3D-snapshot.png')
# Source pivot coordinates measured in each actual exposure.
p2=np.array([339.,192.])*1132/640;p3=np.array([498.,239.])
s2=.84;s3=.64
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
ends2=np.array([(256,137),(206,138),(465,113),(483,219),(215,216),(185,110),(337,104),(430,86),(366,103),(377,236),(381,239),(472,249),(386,239)],float)
ends3=np.array([(232,160),(215,139),(407,138),(320,101),(149,48),(226,174),(345,106),(425,162),(385,89),(239,32),(242,222),(280,49),(248,219)],float)
flat=(ends2-[339,192])*1132/640*s2
side=(ends3-[249,119.5])*2*s3
world=json.loads((D/'world.json').read_text());coords=np.array([world['points'][n] for n in names]);depth=(coords[:,:2]-world['origin'][:2])@np.array(world['view'][:2])
FONT=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf',24)
@lru_cache(None)
def plate(word):
 w=int(FONT.getlength(word))+20;i=Image.new('RGB',(w,35),(205,211,191));ImageDraw.Draw(i).text((w/2,17),word,font=FONT,anchor='mm',fill=(37,55,48));return np.array(i)[:,:,::-1]
def nameplate(im,name,end,offset):
 pix=plate(name);h,w=pix.shape[:2];at=end+offset;x,y=np.rint(at-[w/2,h/2]).astype(int)
 line(im,end,at,(111,138,125));im[y:y+h,x:x+w]=pix
durations=[9.7,9.8,7.5,7.8,6.6,7.5,8.1,8.0,8.5]
N=round(sum(durations)*30)
# Calibration uses the two actual exposures, measured before applying film borders.
# Each setup is immutable. Later shots must return to these tip and origin coordinates.
flat[0]=(np.array([238,141])-[339,192])*1132/640*s2
flat[3]=(np.array([481,217])-[339,192])*1132/640*s2
flat[10]=(np.array([393,237])-[339,192])*1132/640*s2
flat[11]=(np.array([470,251])-[339,192])*1132/640*s2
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

def plot(progress):
 im=void.copy()
 offsets=turning_offsets(progress)
 for idx,n in enumerate(names):
  if n=='cutter' and progress==0:continue
  tip=offsets[idx]
  if n=='cutter':
   # First seen in the speed photograph. Reveal it beside its close neighbor.
   tip=blend(offsets[names.index('houseboat')],tip,progress)
  final_color=(165,142,84)
  if n=='speedboat':final_color=(65,145,212)
  if n in ('cutter','houseboat'):final_color=(119,183,129)
  color=blend(np.array((147,174,164)),np.array(final_color),progress)
  arrow(im,C,C+tip,color,3.6+1.4*progress)
 circle(im,C,3.6,(171,189,177))
 return im
im2=plot(0)
im3=plot(1)
def labels(im,origin,offsets,pair,level):
 if level<=0:return im
 overlay=im.copy()
 for n,shift in pair:nameplate(overlay,n,origin+offsets[names.index(n)],shift)
 return cv.addWeighted(overlay,level,im,1-level,0)
def frame(i):
 t=i/30
 
 if t<9.7:
  scale=min(1,.008+(i+68)*.992/215)
  extraction=ease(t,5.65,8.75)
  im=im2.copy() if extraction else void.copy()
  layer(im,cell2,p2,C,np.eye(2)*s2*scale,1-extraction)
  if i==-68:circle(im,C,2.6,(166,178,173))
  return im
 if t<19.5:
  u=t-9.7
  progress=ease(u,.3,3.5)
  im=plot(progress) if 0<progress<1 else (im2 if progress==0 else im3).copy()
  opacity=ease(u,3.7,4.95)*(1-ease(u,7.1,9.4))
  layer(im,cell3,p3,C,np.eye(2)*s3,opacity)
  return im
 cat_side=side[names.index('houseboat')]+[17,-4]
 cat_flat=flat[names.index('houseboat')]+[8,-5]
 if t<34.8:
  u=t-19.5
  k=1-ease(t,30.5,33.55)
  im=plot(k)
  end=C+blend(cat_flat,cat_side,k)
  reveal=ease(u,.1,1.4)
  overlay=im.copy()
  arrow(overlay,C,end,(195,156,92),4.8)
  im=cv.addWeighted(overlay,reveal,im,1-reveal,0)
  amount=ease(u,.2,1.25)*(1-ease(u,7.1,8.6))
  if amount:
   overlay=im.copy()
   nameplate(overlay,'houseboat',C+side[names.index('houseboat')],(-80,37))
   nameplate(overlay,'catamaran',end,(82,37))
   im=cv.addWeighted(overlay,amount,im,1-amount,0)
  return im
 u=t-34.8
 local=np.vstack((flat[:-1],cat_flat))
 origin,tips,retreat=geometry(u,local,ease)
 grouping=ease(u,31.05,35.6)
 # Only regroup from the exact recorded front view, after the local origin returns.
 if grouping:
  assert retreat==0 and np.allclose(tips,C+local)
  targets=np.array([[-143,76],[-164,93],[158,-60],[-164,-65],[-139,62],[140,-38],[181,-43],[164,-29],[150,-82],[-183,-72],[-90,-128],[-148,-41],[186,-56]])
  tips=blend(tips,C+targets,grouping)
 im=void.copy()
 halo(im,origin,16-13*retreat,ease(u,0,.55))
 for j,end in enumerate(tips):
  color=np.array([147,174,164]) if j<12 else np.array([195,156,92])
  if grouping:
   key=(120,194,131) if j==10 else (203,155,77) if (end-C)[0]>0 else (183,135,179) if (end-C)[1]<0 else (122,173,198)
   color=blend(color,np.array(key),grouping)
  arrow(im,origin,end,color,3.6)
 mean=ease(u,14.4,16.6)*(1-ease(u,23.9,25.8))
 if mean:
  mid=tips.mean(0)
  arrow(im,origin,blend(origin,mid,mean),(213,142,227),5.8)
  label=im.copy();nameplate(label,'boatness',mid,(-12,-52))
  im=cv.addWeighted(label,mean,im,1-mean,0)
 circle(im,origin,3.6-1.5*retreat,(171,189,177))
 label=ease(u,29.9,30.9)
 if label:
  layer_im=im.copy()
  nameplate(layer_im,'houseboat',tips[10],(-82,32))
  nameplate(layer_im,'catamaran',tips[-1],(81,40))
  im=cv.addWeighted(layer_im,label,im,1-label,0)
 return im
if __name__=='__main__':
 enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-bf','0','-g','60','-pix_fmt','yuv420p',str(D/'picture.mp4')],stdin=sp.PIPE)
 for i in range(-68,N):enc.stdin.write(frame(i).tobytes())
 enc.stdin.close();assert enc.wait()==0
