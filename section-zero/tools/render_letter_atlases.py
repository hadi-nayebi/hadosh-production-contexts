from pathlib import Path
import json
F=Path('.')
def read(p):return json.loads(Path(p).read_text())
cues=read('qa/word-cues.json')
import numpy as np,ctypes
from scipy.spatial.transform import Rotation
from PIL import Image,ImageFilter
P=ctypes.c_void_p
render=ctypes.CDLL('mesh/raster.so').render;render.argtypes=[ctypes.c_int,ctypes.c_int,P,P,P,P,P,ctypes.c_int]
for z in cues:
 w=z['width'];m=read('mesh/'+z['word']+'.json');v=np.array(m['v']);v[:,:2]-=(v[:,:2].max(0)+v[:,:2].min(0))/2;t=np.ascontiguousarray(m['t'],np.int32);sc=w*.92/np.ptp(v[:,0]);h=int(np.ceil(sc*(np.ptp(v[:,1])+0.23)+6))
 W=w*2;H=h*2;atlas=Image.new('RGBA',(W*5,H*4))
 for i in range(20):
  # 0..9 rock into reading position, 10..19 pivot away around the lower edge.
  a=(9-i)/9 if i<10 else (i-9)/10
  rx=(36 if z['entry']=='turn' else 18)*a if i<10 else -82*a
  ry=-9-12*a if i<10 else -9+7*a
  rot=Rotation.from_euler('xyz',[rx,ry,0],degrees=True)
  g=rot.apply(v);n=np.cross(g[t[:,1]]-g[t[:,0]],g[t[:,2]]-g[t[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
  lam=np.maximum(0,n@np.array([-.45,.54,.64]));gloss=np.maximum(0,n@np.array([-.24,.31,.92]))**32
  col=np.ascontiguousarray(np.clip(np.array([48,100,89])*(.56+.94*lam[:,None])+np.array([128,119,87])*gloss[:,None]+[8,8,6],1,255),np.float32)
  pts=np.ascontiguousarray(np.column_stack([W/2+g[:,0]*sc*2,H*.86-(g[:,1]-g[:,1].min())*sc*2,g[:,2]]),np.float32)
  im=np.zeros((H,W,3),np.uint8);dep=np.full((H,W),-1e6,np.float32)
  render(W,H,im.ctypes.data,dep.ctypes.data,pts.ctypes.data,t.ctypes.data,col.ctypes.data,len(t))
  mask=Image.fromarray(((dep>-1e5)*255).astype('uint8'));yy,xx=np.indices((H,W));grain=(np.sin(xx*.79+yy*.83)*np.cos(yy*.47-xx*.63)*3.1+np.sin(xx*.041+yy*.022)*2)[:,:,None]
  tile=Image.fromarray(np.uint8(np.clip(im.astype(float)+grain,0,255))).convert('RGBA');tile.putalpha(mask)
  sh=Image.new('RGBA',tile.size,(49,37,26));sh.putalpha(mask.filter(ImageFilter.GaussianBlur(1.6)).point(lambda p:int(p*.26)))
  pane=Image.new('RGBA',tile.size);pane.alpha_composite(sh,(3,4));pane.alpha_composite(tile);atlas.paste(pane,((i%5)*W,(i//5)*H))
 id=z['asset'];file='ceramic-'+id[5:]+'.webp';atlas.save(F/'assets'/file,lossless=True,method=4)
