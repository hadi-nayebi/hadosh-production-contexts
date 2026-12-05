from pathlib import Path
import json,math,subprocess as sp
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
D=Path(__file__).resolve().parent
cv.setNumThreads(1)
W,H=1280,720
base=cv.imread(str(D/'Computer-void-start.png'))
# The original dot is part of the plate. Once a live origin is present,
# clear its baked copy so a camera move cannot leave a second point behind.
dot_mask=np.zeros(base.shape[:2],np.uint8)
cv.circle(dot_mask,(640,360),19,255,-1)
empty_void=cv.inpaint(base,dot_mask,4,cv.INPAINT_TELEA)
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
# A physical print with a wider lower margin, a hairline around the exposure,
# and a single consistent paper grain. The exposure itself remains untouched.
edge, lower = 24, 48
height,width=photo.shape[:2]
paper=np.empty((height+edge+lower,width+2*edge,3),np.uint8)
grain=np.random.default_rng(451).normal(0,.65,paper.shape[:2])
paper[:]=np.clip(np.array([224,236,241])+grain[:,:,None],0,255).astype(np.uint8)
cv.rectangle(paper,(edge-2,edge-2),(edge+width+1,edge+height+1),(163,177,180),2)
paper[edge:edge+height,edge:edge+width]=photo
paper_mask=np.full(paper.shape[:2],255,np.uint8)
tilt=-1.75
rotation=cv.getRotationMatrix2D((0,0),tilt,1)[:,:2]
def frame(i):
 t=i/30
 local=t-7.7
 size=.08+.79*ease(t,0,3.6)
 reveal=ease(t,0,.68)
 fade=ease(local,.81,4.65)
 ink=ease(local,.81,2.82)
 pair=ease(t,14.6,16.1)*(1-ease(t,21.2,22.4))
 home=ease(t,17.7,18.65)*(1-ease(t,21.2,22.15))
 speed=ease(t,21.45,21.95)*(1-ease(t,22.72,23.25))
 return_flat=ease(t,24.99,27.70)
 move=ease(local,1.68,5.27)*(1-return_flat)
 origin=center+np.array([0.,-60.])*pair
 zoom=1+.24*pair
 im=(empty_void if pair>0 else base).copy()
 if fade<1 and reveal>0:
  pivot=anchor*photo.shape[1]/640+edge
  transform=np.column_stack((rotation*size,center-(rotation*size)@pivot))
  p=cv.warpAffine(paper,transform,(W,H),flags=cv.INTER_LINEAR)
  mask=cv.warpAffine(paper_mask,transform,(W,H))
  alpha=mask.astype(np.float32)[:,:,None]*(reveal*(1-fade)/255)
  im=np.uint8(im*(1-alpha)+p*alpha)
 if ink<=0:return im
 # Render the live marks over the dissolving print. Paper and arrow opacity
 # are independent, so no whole-screen crossfade can erase the live geometry.
 plot=im.copy()
 ang=math.radians(49.25)*move;elev=math.radians(90-85*move)
 def project(v):
  x,y,z=v;h=x*math.cos(ang)+y*math.sin(ang);d=-x*math.sin(ang)+y*math.cos(ang)
  return origin+np.array([h,-(d*math.sin(elev)+z*math.cos(elev))])*161*zoom
 grid_layer=plot.copy()
 for q in np.arange(-2.8,2.81,.4):
  for a,b in [([q,-2,0],[q,2,0]),([-2.8,q,0],[2.8,q,0])]:
   stroke(grid_layer,project(a),project(b),(56,67,58) if abs(q)<.02 else (35,46,42))
 grid_opacity=fade**2*(1-.54*return_flat)
 plot=cv.addWeighted(grid_layer,grid_opacity,plot,1-grid_opacity,0)
 end={}
 for n,v in sorted(tips.items(),key=lambda item:-item[1][1]):
  flat=center+rotation@(np.array(pins[n])-anchor)*(photo.shape[1]/640)*size
  # Register measured photo outlines, then orbit the 3D points into the saved side view.
  aligned=flat-project([v[0],v[1],0]) if move==0 else flat-(center+np.array([v[0],-v[1]])*161)
  b=project(v)+aligned*(1-move);end[n]=b
  col=np.array((152,128,63) if n not in ['cutter','houseboat','speedboat'] else (91,167,102) if n!='speedboat' else (64,151,210))
  is_pair=n in ('cutter','houseboat')
  if not is_pair:col=col*(1-.48*pair)
  if n=='houseboat':col=col*(1+.41*home)
  if n=='speedboat':col=col*(1+.36*speed)
  diff=b-origin;length=np.linalg.norm(diff)
  if length<1:continue
  d=diff/length;normal=np.array([-d[1],d[0]])
  def poly(pts,c):cv.fillConvexPoly(plot,np.int32(np.rint(np.array(pts)*16)),tuple(map(int,c)),cv.LINE_AA,4)
  width=(2.5+move*3.3);neck=b-d*min(15,length*.19)
  poly([origin,neck+normal*width*.6,neck-normal*width*.6],col*.78)
  poly([origin,neck,neck-normal*width*.6],col)
  poly([b,neck+normal*width,neck-normal*width],col)
  poly([b,neck,neck+normal*width],col*.69)
 cv.circle(plot,pt(origin),45,(146,173,153),-1,cv.LINE_AA,4)
 lab=ease(local,4.15,5.55)*(1-ease(t,24.99,26.0))
 if lab:
  layer=plot.copy()
  for n,off in [('speedboat',(-90,-29)),('houseboat',(-81,39)),('cutter',(73,46))]:
   b=end[n];p=b+np.array(off);pic=plaque(n);h,w=pic.shape[:2];x,y=(p-[w/2,h/2]).astype(int)
   mark=layer.copy()
   stroke(mark,b,p,(109,139,125));mark[y:y+h,x:x+w]=pic
   if n=='houseboat' and home>0:
    cv.rectangle(mark,(x,y),(x+w-1,y+h-1),(118,174,129),2)
   amount=1-pair if n=='speedboat' else 1
   layer=cv.addWeighted(mark,amount,layer,1-amount,0)
  plot=cv.addWeighted(layer,lab,plot,1-lab,0)
 return cv.addWeighted(plot,ink,im,1-ink,0)
if __name__=='__main__':
 out=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-bf','0','-g','30','-pix_fmt','yuv420p','-video_track_timescale','15360',str(D/'picture.mp4')],stdin=sp.PIPE)
 for i in range(870):
  im=frame(i)
  if i in (0,40,118,231,262,282,321,385,437,496,555,665,777,865):cv.imwrite(str(D/f'pose{i:03}.jpg'),im)
  out.stdin.write(im.tobytes())
 out.stdin.close();assert out.wait()==0
