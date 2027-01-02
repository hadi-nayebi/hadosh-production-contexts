from pathlib import Path
import sys,hashlib,subprocess as sp,json,numpy as np
def motion(view,dir):
 dir.mkdir(exist_ok=True)
 width,height=480,270;n=11608
 child=sp.Popen(['ffmpeg','-loglevel','error','-threads','1','-i',str(view),'-an','-vf','scale=480:270:flags=lanczos','-threads','1','-f','rawvideo','-pix_fmt','gray','-'],stdout=sp.PIPE)
 rows=[];prev=None;diff=None
 for f in range(1,n+1):
  b=child.stdout.read(width*height)
  assert len(b)==width*height
  a=np.frombuffer(b,dtype=np.uint8).reshape(height,width).astype(np.int16)
  d=np.abs(prev-a) if prev is not None else a*0
  rows.append((f,round(float(d.mean()),4),int((d>32).sum()),int(a.max()),int((a>91).sum())))
  prev=a
 assert not child.stdout.read(1) and child.wait()==0
 seq=sorted(rows,key=lambda x:x[1],reverse=True)
 stats={'size':[width,height],'pictures':len(rows),'adjacent_luma_changes':seq[:16],'transitions':{f:rows[f-3:f+2] for f in [2809,5155,8315,1711,1899,9814,10240,10558]},'bright_content_min':min(rows[50:],key=lambda x:x[3])}
 (dir/'phone.json').write_text(json.dumps(stats,indent=1))
 print(stats['pictures'],stats['adjacent_luma_changes'][:4],stats['bright_content_min'])
if __name__=='__main__':motion(Path(sys.argv[1]),Path(sys.argv[2]))
