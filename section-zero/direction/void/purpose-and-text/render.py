from pathlib import Path
import json,math,subprocess as sp
from functools import lru_cache
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
from purpose_scene import overlays,scene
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
s2=.84;s3=.70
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
ends3=np.array([(225,173),(211,138),(425,162),(344,111),(150,49),(216,193),(326,97),(407,138),(397,86),(239,32),(242,222),(280,49),(248,219)],float)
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
def geometry(t):
 first_turn=ease(t,4.8,7.35)*(1-ease(t,8.2,9.6))
 m2=rotate(6*first_turn)@np.diag([1.,1-.13*first_turn])
 to3=ease(t,8,9.8)*(1-ease(t,26.25,29.7))
 orbit=ease(t,11.55,15.25)*(1-ease(t,26.25,29.7))
 pflat=flat@m2.T
 pside=side@rotate(-3.5*orbit).T;pside[:,0]+=depth*35*orbit
 o=blend(C,np.array([548.,285.]),to3)+np.array([32.,22.])*orbit
 pts=o+blend(pflat,pside,to3)
 return o,pts,to3,orbit,m2
def frame(i, depth_factor=3.):
 t=i/30
 if i==-68:return base.copy()
 o,pts,k,orbit,m2=geometry(t)
 cell1=1-ease(t,4.65,7.6);cell_3=ease(t,8.1,9.82)*(1-ease(t,11.45,15.35))
 grow=np.clip(.005+(t+68/30)/5.85, .005, 1.)
 im=blend(base.astype(float),void,ease(t,-68/30,-67/30)).astype('uint8') if t<1 else void.copy()
 if cell1:layer(im,cell2,p2,C,m2*s2*grow,cell1)
 if cell_3:layer(im,cell3,p3,o,rotate(-3.5*orbit)@np.diag([s3,s3]),cell_3)
 live=ease(t,4.45,6.3)*(1-.99*cell_3)
 if live<=.0001:return im
 grid_vis=ease(t,6,7.6)*(1-ease(t,28.4,30.8))*(1-cell_3)
 axes_vis=ease(t,6,7.4)*(1-cell_3) if t<30.4 else 0
 axes_im=im.copy()
 def gridp(x,y,z=0):
  a=m2@np.array([x,-y]);sidep=np.array([.65*x+.76*y,.065*x-.057*y-z])
  return o+blend(a,sidep,k)
 if grid_vis:
  g=im.copy()
  for v in np.arange(-330.,331.,55):
   line(g,gridp(v,-220),gridp(v,220),(37,48,43));line(g,gridp(-380,v*.66),gridp(380,v*.66),(37,48,43))
  im=cv.addWeighted(g,grid_vis,im,1-grid_vis,0)
 if axes_vis:
  axes_im=im.copy()
  near_offset=np.array([-12.,6.])*orbit
  for label,vec in [('X',gridp(370,0)),('Y',gridp(0,235)),('Z',gridp(0,0,170))]:
   if label=='Z' and k<.55:continue
   vec=vec+near_offset
   line(axes_im,o+near_offset,vec,(79,94,87),1);cv.putText(axes_im,label,tuple((vec+[5,-5]).astype(int)),cv.FONT_HERSHEY_SIMPLEX,.55,(126,139,133),1,cv.LINE_AA)
  im=cv.addWeighted(axes_im,axes_vis,im,1-axes_vis,0)
 # Once depth is introduced, all projections come from one fixed set of 3D vectors.
 # Normalized residual coordinates lie on the tip plane. A receding tail adds
 # a common orthogonal component. Looking down the true mean uses its unit vector.
 avg=None
 if t>=30.4:
  travel=ease(t,32.35,36.85)
  back=1540*depth_factor*travel
  # Fixed tip plane, moving origin. Swing off-axis before widening the shot.
  # Perspective diminishes the XYZ reference attached to the tail.
  yaw=math.radians(10*ease(t,32.55,36.75)+58*ease(t,37,41.7))
  pitch=math.radians(6*ease(t,32.6,36.75)+9*ease(t,37,41.7))
  home_view=ease(t,52.6,57.65)
  points=np.column_stack((flat[:,0],-flat[:,1],np.zeros(len(names))))
  tail=np.array([0.,0.,-back]);mean=points.mean(0)
  look=np.array([-math.sin(yaw)*math.cos(pitch),math.sin(pitch),math.cos(yaw)*math.cos(pitch)])
  if home_view:
   look=blend(look,(mean-tail)/np.linalg.norm(mean-tail),home_view)
   look/=np.linalg.norm(look)
  right=np.cross([0.,1.,0.],look);right/=np.linalg.norm(right);up=np.cross(look,right)
  # The first move is seen from the tips. Only the second move pulls the eye
  # back to show the complete span and the old map's scale within it.
  wide=ease(t,36.8,41.9)*(1-home_view)
  target=blend(tail*.50*wide,mean,home_view)
  focal=1100.
  distance=focal+wide*back*.92
  def proj(p):
   v=p-target
   factor=focal/(distance-v@look)
   xy=np.stack((v@right,-(v@up)),axis=-1)
   return C+home_view*np.array([mean[0],-mean[1]])+xy*np.expand_dims(factor,-1)
  o=proj(tail);pts=proj(points);avg=proj(mean)
  if back<80:avg=None
  axes_im=im.copy()
  for letter,delta in [('X',[370,0,0]),('Y',[0,235,0]),('Z',[0,0,235])]:
   edge=proj(tail+delta)
   if np.linalg.norm(edge-o)<8:continue
   # Two-sided reference lines make the retreating origin legible even at phone size.
   negative=proj(tail-np.array(delta)*.38*travel)
   line(axes_im,negative,edge,blend(np.array([79,94,87]),np.array([144,162,151]),travel),1)
   if travel>.04:
    circle(axes_im,edge,1.45*travel,(128,146,136))
   label_strength=(1-.14*travel)*(1-home_view)
   if label_strength>.05:
    cv.putText(axes_im,letter,tuple((edge+[5,-5]).astype(int)),cv.FONT_HERSHEY_SIMPLEX,.55-.12*travel,ink(np.array([126,139,133])*label_strength),1,cv.LINE_AA)
  axis_opacity=(1-.10*travel)*(1-ease(t,52.75,56.5))
  im=cv.addWeighted(axes_im,axis_opacity,im,1-axis_opacity,0)
 graph=im.copy();pair=ease(t,16,17.3)*(1-ease(t,23,24.2))
 for idx,n in enumerate(names):
  col=np.array([159,132,70]) if n not in ('speedboat','houseboat','cutter') else np.array([71,151,215]) if n=='speedboat' else np.array([97,176,122])
  if n not in ('houseboat','cutter'):col=col*(1-.45*pair)
  if n=='houseboat':col=col*(1+.28*ease(t,19.4,20.7)*(1-ease(t,22.7,23.6)))
  arrow(graph,o,pts[idx],col,blend(3.7,6,k) if avg is None else 3.6)
 if avg is not None:
  middle=ease(t,44.5,46.6)
  if middle:
   arrow(graph,o,blend(o,avg,middle),(197,109,216),6.0)
 circle(graph,o,3.8 if t<32.4 else 3.,(157,179,164))
 im=cv.addWeighted(graph,live,im,1-live,0)
 label=ease(t,14,15.6)*(1-ease(t,25.9,27))
 if label:
  mark=im.copy()
  for n,off in [('houseboat',(-76,45)),('cutter',(68,47))]:nameplate(mark,n,pts[names.index(n)],off)
  im=cv.addWeighted(mark,label,im,1-label,0)
 # The end-on projection becomes a locally rotating purpose plot.
 grouping=ease(t,55,57.75)
 if grouping:im=cv.addWeighted(void,grouping,im,1-grouping,0)
 scene(im,t,flat,o,pts,arrow,line,circle)
 overlays(im,t)
 return im
durations=[8,8,6.6,7.8,6.6,7.5,8.1,8,8.1,8.4,8.1,8.1,8.1,8.2,8.2,7.2,8,7.7]
N=round(sum(durations)*30)
if __name__=='__main__':
 enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','14','-bf','0','-g','60','-pix_fmt','yuv420p','-video_track_timescale','15360',str(D/'picture-render.mp4')],stdin=sp.PIPE)
 for i in range(-68,N):enc.stdin.write(frame(i).tobytes())
 enc.stdin.close();assert enc.wait()==0

 (D/'picture-render.mp4').replace(D/'picture.mp4')
