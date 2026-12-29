"""Conform the partial Cycles renders to 1280 by 720, on the original frame grid.

Only the affected silhouettes, with overscan, are invalidated. Keep the old
decoded luma and chroma verbatim for the rest of the frame until encoding.
"""
import sys,os,json,math,subprocess as sp,time
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
W,H=1280,720
S=W*H
FF=['ffmpeg','-nostdin','-hide_banner','-y','-xerror','-v','error','-filter_threads','1','-threads','1']
def resize(src,xs,ys):
 # Separable bicubic sample reconstruction. Keep source texel centres aligned.
 def step(x):
  k=np.floor(x).astype('i4')
  d=(x-k).astype('f')
  return [(k-1,-.5*d*(1-d)**2),(k,1-2.5*d**2+1.5*d**3),(k+1,.5*d+2*d**2-1.5*d**3),(k+2,-.5*(1-d)*d*d)]
 rows=sum(src[np.clip(k,0,len(src)-1)]*a[:,None,None] for k,a in step(ys))
 return sum(rows[:,np.clip(k,0,src.shape[1]-1)]*a[None,:,None] for k,a in step(xs))
def area(tile,raw,ox,oy,rect,rad,ratio):
 y,u,v=tile
 left,top,right,bottom=rect
 x0=max(0,2*int((left*ratio-3)//2));x1=min(W,2*math.ceil((right*ratio+3)/2))
 y0=max(0,2*int((top*ratio-3)//2));y1=min(H,2*math.ceil((bottom*ratio+3)/2))
 if x0>=x1 or y0>=y1:return
 xx=(np.arange(x0,x1,dtype='f')+.5)/ratio
 yy=(np.arange(y0,y1,dtype='f')+.5)/ratio
 if rad:
  distance=np.hypot(xx[None,:]-.5*(left+right),yy[:,None]-.5*(top+bottom))
  weight=np.clip((rad+1.6-distance)/2.8,0,1)
 else:
  b=np.minimum(xx-left,right-xx);a=np.minimum(yy-top,bottom-yy)
  weight=np.clip((np.minimum(a[:,None],b[None,:])+1.0)/2.0,0,1)
 weight=weight*weight*(3-2*weight)
 if ratio!=1:
  p=resize(raw,xx-.5-ox,yy-.5-oy)
 else:
  p=raw[y0-oy:y1-oy,x0-ox:x1-ox].astype('f')
 assert p.shape[:2]==weight.shape,(p.shape,weight.shape,ox,oy,rect)
 luma=.2126*p[:,:,0]+.7152*p[:,:,1]+.0722*p[:,:,2]
 def blend(dst,src,w):dst[:]=np.clip(np.rint(dst*(1-w)+src*w),0,255)
 blend(y[y0:y1,x0:x1],16+(219/255)*luma,weight)
 def half(a):return .25*(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])
 m=half(weight)
 for plane,color in [(u,128+(.5*224/255/.9278)*(p[:,:,2]-luma)),(v,128+(.5*224/255/.7874)*(p[:,:,0]-luma))]:
  blend(plane[y0//2:y1//2,x0//2:x1//2],half(color),m)
def apply(buf,unit,k):
 if not k:return
 base=Path('u9/render' if unit==9 else 'open/render%d'%unit)/('%04d'%k)
 row=json.loads(base.with_suffix('.json').read_text())
 planes=(buf[:S].reshape(H,W),buf[S:5*S//4].reshape(H//2,W//2),buf[5*S//4:].reshape(H//2,W//2))
 ox,oy=row['x'],row['y']
 if unit==9:pak=np.load(base.with_suffix('.npz'))
 else:raw=np.asarray(Image.open(base.with_suffix('.png')))
 for j,(x,y,z) in enumerate(row['points']):
  a,b=ox,oy
  if unit==9:
   r=z*1.27+3
   span=math.ceil(z*1.6+9)
   a=max(ox,round(x)-span);b=max(oy,round(y)-span)
   raw=pak['arr_%d'%j]
  else:r=1.24*z+3.7
  area(planes,raw,a,b,(x-r,y-r,x+r,y+r),r,1 if unit==9 else 4/3)
 if row.get('paper'):
  x,y,l,d=row['paper']
  area(planes,raw,ox,oy,(x-2,y-2,l+2,d+2),0,4/3)
 if unit==9:pak.close()
def references(unit):
 if unit==9:return {int(p.stem):int(p.stem) for p in Path('u9/render').glob('*.npz')}
 poses=json.load(open('open/jobs%d.json'%unit))['ref']
 hold=json.load(open(f'open/Chapter-1/inputs/cadence/unit-0{unit}-R5.json'))
 return {i+1:poses[str(f)] for i,f in enumerate(hold) if str(f) in poses}
def decode(unit,a,b):
 start={3:4104,4:8188,9:0}[unit]+a-1
 film='u9/Original.mp4' if unit==9 else 'audio/Original.mp4'
 return sp.Popen(FF+['-ss','%.8f'%(start/30),'-i',film,'-map','0:v:0','-frames:v',str(b-a+1),'-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=sp.PIPE)
def stream(unit,a,b,out):
 ref=references(unit)
 p=decode(unit,a,b)
 for f in range(a,b+1):
  r=p.stdout.read(S*3//2)
  assert len(r)==S*3//2,(unit,f)
  if f in ref:
   v=np.frombuffer(r,'u1').copy();apply(v,unit,ref[f]);out.write(v.tobytes())
  else:out.write(r)
 assert not p.stdout.read(1) and p.wait()==0
def test(u,f):
 p=decode(u,f,f)
 r=p.stdout.read(S*3//2);assert p.wait()==0
 key=references(u)[f]
 b=np.frombuffer(r,'u1').copy()
 apply(b,u,key)
 sp.run(FF+['-pix_fmt','yuv420p','-colorspace','bt709','-f','rawvideo','-video_size','1280x720','-i','-','-vf','scale=in_color_matrix=bt709','-frames:v','1',f'check{u}-{f}.png'],input=b.tobytes(),check=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  u,f=map(int,arg.split(':'));test(u,f)
