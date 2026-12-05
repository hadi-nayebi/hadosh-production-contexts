from pathlib import Path
import json,math,subprocess as sp
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
D=Path(__file__).resolve().parent
cv.setNumThreads(1)
W,H=1280,720
base=cv.imread(str(D/'Computer-void-start.png'))
photo=cv.imread(str(D/'Radial-map-snapshot.png'))
state=json.loads((D/'world.json').read_text())
xy=np.array(state['origin'][:2])
tips={n:np.r_[np.array(v[:2])-xy,v[2]] for n,v in state['points'].items()}
# Pixel registrations measured on the saved 640-pixel-wide photograph.
pins={'canoe':(256,137),'kayak':(206,138),'galleon':(465,113),'yacht':(483,219),'runabout':(215,216),'coracle':(185,110),'longship':(337,104),'carrack':(430,86),'trireme':(366,103),'speedboat':(377,236),'houseboat':(381,239),'hovercraft':(472,249),'cutter':(386,239)}
anchor=np.array([339.,192.]);center=np.array([640.,360.])
def ease(t,a,b):
 u=np.clip((t-a)/(b-a),0,1);return u*u*(3-2*u)
def pt(p):return tuple(np.rint(p*16).astype(int))
def stroke(img,a,b,color,width=1):cv.line(img,pt(a),pt(b),color,width,cv.LINE_AA,4)
font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf',24)
@lru_cache(None)
def plaque(name):
 w=int(font.getlength(name))+23;im=Image.new('RGB',(w,37),(205,211,191));d=ImageDraw.Draw(im)
 d.rectangle((0,0,w-1,36),outline=(137,155,143),width=2);d.text((w/2,17),name,font=font,anchor='mm',fill=(37,55,48));return np.array(im)[:,:,::-1]
def frame(i):
 t=i/30;op=ease(t,0,.69);size=.08+.96*ease(t,0,3.9)
 # Photo and graph share exactly the same origin throughout the dissolve.
 local=t-7.7
 rem=ease(local,.81,1.65);move=ease(local,.81,3.91)
 im=base.copy()
 a=anchor*photo.shape[1]/640
 matrix=np.float32([[size,0,640-size*a[0]],[0,size,360-size*a[1]]])
 if rem<1 and op>0:
  p=cv.warpAffine(photo,matrix,(W,H),flags=cv.INTER_LINEAR)
  mask=cv.warpAffine(np.full(photo.shape[:2],255,np.uint8),matrix,(W,H))
  alpha=mask.astype('float32')[:,:,None]*(op*(1-rem)/255)
  im=np.uint8(im*(1-alpha)+p*alpha)
 if rem<=0:return im
 plot=base.copy()
 ang=math.radians(49.25)*move;elev=math.radians(90-85*move)
 def project(v):
  x,y,z=v;h=x*math.cos(ang)+y*math.sin(ang);d=-x*math.sin(ang)+y*math.cos(ang)
  return center+np.array([h,-(d*math.sin(elev)+z*math.cos(elev))])*161
 for q in np.arange(-2.8,2.81,.4):
  for a,b in [([q,-2,0],[q,2,0]),([-2.8,q,0],[2.8,q,0])]:
   stroke(plot,project(a),project(b),(56,67,58) if abs(q)<.02 else (35,46,42))
 end={}
 for n,v in sorted(tips.items(),key=lambda item:-item[1][1]):
  flat=center+(np.array(pins[n])-anchor)*(photo.shape[1]/640)*size
  # Register measured photo outlines, then orbit the 3D points into the saved side view.
  aligned=flat-project([v[0],v[1],0]) if move==0 else flat-(center+np.array([v[0],-v[1]])*161)
  b=project(v)+aligned*(1-move);end[n]=b
  col=np.array((152,128,63) if n not in ['cutter','houseboat','speedboat'] else (91,167,102) if n!='speedboat' else (64,151,210))
  diff=b-center;length=np.linalg.norm(diff)
  if length<1:continue
  d=diff/length;normal=np.array([-d[1],d[0]])
  def poly(pts,c):cv.fillConvexPoly(plot,np.int32(np.rint(np.array(pts)*16)),tuple(map(int,c)),cv.LINE_AA,4)
  width=(2.5+move*3.3);neck=b-d*min(15,length*.19)
  poly([center,neck+normal*width*.6,neck-normal*width*.6],col*.78)
  poly([center,neck,neck-normal*width*.6],col)
  poly([b,neck+normal*width,neck-normal*width],col)
  poly([b,neck,neck+normal*width],col*.69)
 cv.circle(plot,pt(center),45,(146,173,153),-1,cv.LINE_AA,4)
 lab=ease(local,2.4,3.6)
 if lab:
  layer=plot.copy()
  for n,off in [('speedboat',(-90,-29)),('houseboat',(-81,39)),('cutter',(73,46))]:
   b=end[n];p=b+np.array(off);pic=plaque(n);h,w=pic.shape[:2];x,y=(p-[w/2,h/2]).astype(int)
   stroke(layer,b,p,(109,139,125));layer[y:y+h,x:x+w]=pic
  plot=cv.addWeighted(layer,lab,plot,1-lab,0)
 return cv.addWeighted(plot,rem,im,1-rem,0)
if __name__=='__main__':
 out=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-bf','0','-g','30','-pix_fmt','yuv420p','-video_track_timescale','15360',str(D/'picture.mp4')],stdin=sp.PIPE)
 for i in range(438):
  im=frame(i)
  if i in (0,40,118,231,262,282,321,385,437):cv.imwrite(str(D/f'pose{i:03}.jpg'),im)
  out.stdin.write(im.tobytes())
 out.stdin.close();assert out.wait()==0
