"""Compare decoded pictures, timing and continuity at original and phone sizes."""
import os,sys,subprocess as sp,json,hashlib
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
D=Path(sys.argv[1])
F=['ffmpeg','-loglevel','error','-xerror','-nostdin','-threads','2','-filter_threads','1']
def h(f):
 with f.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def movie(f,n):
 streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
 v,a=streams
 assert v['width']==1280 and v['height']==720 and int(v['nb_frames'])==n
 assert v['r_frame_rate']=='30/1' and v['start_pts']==0 and abs(float(v['duration'])-n/30.)<1.e-5
 assert a['start_pts']==0 and a['sample_rate']=='48000' and a['duration_ts']==n*1600 and a['channels']==2
 assert f.stat().st_size<104857600
 rows=sp.check_output([*F,'-i',str(f),'-map','0:v:0','-an','-threads','2','-f','framemd5','-']).splitlines()
 frames=[r.split(b',')[-1].strip()for r in rows if not r.startswith(b'#')]
 assert len(frames)==n
 return frames,dict(frames=n,seconds=n/30.,size=f.stat().st_size,sha256=h(f),pixels=hashlib.sha256(b''.join(frames)).hexdigest())
s=D/'Direction-Unit-10-Ride-and-Sphere.mp4';c=D/'Direction-Unit-10-Word-Sphere.mp4';j=D/'Direction-09-into-10-Sphere.mp4'
r={}
a,r[s.name]=movie(s,3450);b,r[c.name]=movie(c,540);d,r[j.name]=movie(j,3810)
assert b==a[2910:] and d[360:]==a
def examine(file):
 pipe=sp.Popen([*F,'-i',file,'-map','0:v','-vf','scale=412:232:flags=area,format=gray','-threads','1','-f','rawvideo','-'],stdout=sp.PIPE)
 old=None;motion=[];worst=0;run=0;N=412*232
 for f in range(3810):
  frame=np.frombuffer(pipe.stdout.read(N),np.uint8).astype('int16')
  assert len(frame)==N and frame.max()>100,f
  if old is not None:
   diff=np.abs(frame-old)
   motion.append(float(diff.mean()))
   run=run+1 if diff.max()<3 else 0
   worst=max(worst,run)
  old=frame
 assert pipe.wait()==0
 return dict(transition_luma_9_to_10=motion[359],transition_luma_10A_to_map=motion[3269],longest_quiet_run=worst,largest_changes=[(int(i)+2,round(motion[i],4))for i in np.argsort(motion)[-5:][::-1]])
r['phone']=examine(j)
assert r['phone']['transition_luma_9_to_10']<3 and r['phone']['transition_luma_10A_to_map']<5
def corr(file,sound,start,n):
 def read(f,offset):
  return np.frombuffer(sp.check_output([*F,'-ss',str(offset),'-i',str(f),'-t',str(n),'-vn','-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4')
 x=read(file,0);y=read(sound,start)
 assert x.shape==y.shape
 val=float(np.dot(x,y)/np.sqrt(np.dot(x,x)*np.dot(y,y)))
 assert val>.985,val
 return val
r['sound']=[corr(s,P/'filmwork/audio/Study.wav',0,115),corr(c,P/'filmwork/audio/Study.wav',97,18),corr(j,D/'lead.wav',0,127)]
print(json.dumps(r,indent=1))
if '--record' in sys.argv:(P/'checks/movies.json').write_text(json.dumps(r,indent=1)+'\n')
