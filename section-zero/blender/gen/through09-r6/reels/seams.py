"""Check successive displayed frames through each physical splice in the 30 fps cut."""
from reelplan import *
import numpy as np
def decode(q,a,n):
 cmd=FF+['-ss',t(a),'-i',q,'-map','0:v:0','-frames:v',str(n),'-threads','1','-pix_fmt','yuv420p','-f','rawvideo','-']
 size=1280*720*3//2
 data=sp.check_output(cmd)
 assert len(data)==n*size,(q,a,n,len(data))
 return np.frombuffer(data,dtype=np.uint8).reshape(n,size)
def source(x):
 k,a,b=x
 return (MASTER,a,b)if k=='old'else(target(k),0,b-a)
def detail(x,y):
 p,a,b=source(x);q,c,d=source(y)
 m=min(3,b-a);n=min(3,d-c)
 f=decode(p,b-m,m);g=decode(q,c,n)
 pairs=list(zip(f[:-1],f[1:]))+[(f[-1],g[0])]+list(zip(g[:-1],g[1:]))
 size=1280*720
 def stats(a,b):
  diff=np.abs(a.astype('i2')-b)
  return (round(float(np.mean(diff[:size])),4),round(float(np.mean(diff[size:])),4),int(np.count_nonzero(diff[:size]>24)))
 context=[stats(*pair)for pair in pairs]
 return dict(left=x,right=y,luma_mad=context[m-1][0],chroma_mad=context[m-1][1],luma_over24=context[m-1][2],luma_series=[a[0]for a in context])
def check_all():
 out=P/'seams.json'
 from patch04 import final_segments
 segments=final_segments()if '--available'not in sys.argv else SEGMENTS
 proof={}
 if out.exists():proof=json.loads(out.read_text())
 off=0
 for x,y in zip(segments,segments[1:]):
  off+=x[-1]-x[-2]
  if not all(source(s)[0].is_file()for s in (x,y)):continue
  if str(off) in proof and proof[str(off)]['left']==list(x) and proof[str(off)]['right']==list(y):continue
  note=detail(x,y);proof[str(off)]=note
  print(off,x[0],y[0],note['luma_series'],flush=True)
  out.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 if '--available'not in sys.argv:assert len(proof)==len(SEGMENTS)-1
 print('SEAMS',len(proof),'maximum',max((v['luma_mad'],k)for k,v in proof.items()))
if __name__=='__main__':check_all()
