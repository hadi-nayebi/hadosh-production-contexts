"""Check actual splices against the historical Units 1–9 R5 programme on its original clock."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from pathlib import Path
import hashlib,sys,json,subprocess
import numpy as np
segments=[(179,315),(821,914),(2396,2470),(2982,3086)]
def digest(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def picture(f):
 cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-ss','%.9f'%((18811+f)/30),'-i',str(source),'-frames:v','1','-pix_fmt','gray','-f','rawvideo','-threads','1','-']
 return np.frombuffer(subprocess.check_output(cmd),np.uint8).astype(np.int16)
def delta(p,q):
 diff=np.abs(q-p)
 return dict(mean_abs=round(float(diff.mean()),5),pixels_over_16=int((diff>16).sum()))
def probe(path):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(path)]))['streams']
def inspect(pos):
 a,b=segments[pos-1]
 name=f'{a:05d}-{b:05d}'
 path=root/(name+'.mp4')
 v,=probe(path)
 assert (v['width'],v['height'],v['avg_frame_rate'],v['color_space'],v['pix_fmt'],int(v['nb_frames']))==(1280,720,'30/1','bt709','yuv420p',b-a+1)
 cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',str(path),'-pix_fmt','gray','-f','rawvideo','-threads','1','-']
 steps=[];floors=[];last=None
 with subprocess.Popen(cmd,stdout=subprocess.PIPE) as p:
  for f in range(a,b+1):
   data=p.stdout.read(1280*720)
   assert len(data)==1280*720
   frame=np.frombuffer(data,np.uint8).astype(np.int16)
   if last is None:first=frame
   else:steps.append(delta(last,frame)['mean_abs'])
   floors.append(int((frame>130).sum()))
   last=frame
  assert not p.stdout.read(1) and p.wait()==0
 oa,ob=picture(a),picture(b)
 left,right=picture(a-1),picture(b+1)
 assert min(floors)>100
 stats=dict(start=a,end=b,frames=b-a+1,file=path.name,bytes=path.stat().st_size,sha256=digest(path),entry=dict(before=delta(left,oa),now=delta(left,first),change=delta(oa,first)),exit=dict(before=delta(ob,right),now=delta(last,right),change=delta(ob,last)),step_peak=max(steps),step_peak_frame=a+1+steps.index(max(steps)),step_median=round(float(np.median(steps)),4),bright_pixels_min=min(floors),identical_adjacent_frames=steps.count(0))
 print(name,json.dumps(stats),flush=True)
 (root/(name+'.review.json')).write_text(json.dumps(stats,indent=2)+'\n')
 return stats
if __name__=='__main__':
 d,original,*parts=sys.argv[1:]
 root=Path(d);source=Path(original)
 v=next(v for v in probe(source) if v['codec_type']=='video')
 assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==(1280,720,'30/1','24500')
 checks=[inspect(int(pos)) for pos in (parts or range(1,5))]
 if len(checks)==4:
  assert sum(row['frames'] for row in checks)==411
  (root/'intervals.json').write_text(json.dumps(dict(unit=8,clock='1-based local inclusive',fps=30,base_name=source.name,base_sha256=digest(source),old_base_first_frame=18813,intervals=checks),indent=2)+'\n')
