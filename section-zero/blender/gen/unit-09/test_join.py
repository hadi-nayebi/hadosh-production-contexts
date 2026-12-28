"""Check decoded pictures at 30 fps, including the actual join to Unit 8."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import sys,hashlib,subprocess as sp,json,argparse
import numpy as np
from assemble09 import movie,count
FF=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-filter_threads','1']
def md5s(file):
 raw=sp.check_output([*FF,'-i',str(file),'-an','-pix_fmt','yuv420p','-threads','2','-f','framemd5','-'])
 return [r.split(b',')[-1].strip().decode() for r in raw.splitlines() if not r.startswith(b'#')]
def test(old,film,joined,bridge,stage,reference):
 stage.mkdir(exist_ok=True,parents=True)
 for file,n in [(old,22106),(film,count),(joined,22106+count),(bridge,360+count)]:movie(file,n)
 # Compare against the lossless picture lineage, never a smaller review transcode.
 with reference.open('rb') as src:
  assert hashlib.file_digest(src,'sha256').hexdigest()=='13bd54b275ef4a6bb2aba2013398ecbd585bc7e749948d7eac87f65f29fd3fad'
 movie(reference,22106)
 original=md5s(reference)
 a=md5s(old);b=md5s(film);c=md5s(joined);d=md5s(bridge)
 u6=15652-2346
 u8=22106-3294
 assert original[:u6]==a[:u6] and original[u8:]==a[u8:], 'Protected picture changed'
 assert original[u6:15652]!=a[u6:15652] and original[15652:u8]!=a[15652:u8], 'Stale Unit 6 or 7'
 assert len(a)==22106 and len(b)==count and a+b==c and d[360:]==b
 # Decode small luminance fields one at a time. No keyframe skipping.
 changes=[];distinct=0;bright=[];streak=0;longest=0
 proc=sp.Popen([*FF,'-i',str(film),'-map','0:v','-vf','scale=412:232:flags=area,format=gray','-f','rawvideo','-'],stdout=sp.PIPE)
 last=None;N=412*232
 for f in range(1,count+1):
  frame=np.frombuffer(proc.stdout.read(N),dtype=np.uint8).astype('int16')
  assert len(frame)==N and frame.max()>100,(f,len(frame),frame.max())
  if last is not None:
   diff=np.abs(frame-last)
   changes.append(float(diff.mean()))
   streak=streak+1 if diff.max()<3 else 0;longest=max(streak,longest)
  last=frame
 assert not proc.stdout.read(1) and proc.wait()==0
 def joint(file,start):
  data=sp.check_output([*FF,'-ss',str((start-3)/30),'-i',str(file),'-frames:v','5','-pix_fmt','rgb24','-f','rawvideo','-'])
  frames=np.frombuffer(data,np.uint8).reshape(5,720,1280,3)
  u,v=frames[2],frames[3]
  mae=float(np.abs(v.astype('int16')-u).mean())
  assert mae<5,mae
  sp.run([*FF,'-y','-ss',str((start-3)/30),'-i',str(file),'-vf','scale=412:232:flags=lanczos,tile=5x1','-frames:v','1','-threads','1',str(stage/(file.stem+'-join.png'))],check=True)
  return mae
 result={'locked_prefix_frames':u6,'locked_unit8_frames':len(a)-u8,'prior_frames_verified':len(a),'unit_frames_verified':len(b),'joined_frames_verified':len(c),'bridge_identical_suffix':d[360:]==b,
 'longest_static_frames_at_phone_size':longest,'mean_delta_8_to_9_rgb_255':joint(joined,len(a)),'bridge_delta_rgb_255':joint(bridge,360),
 'largest_luma_changes':[(int(i)+2,round(changes[i],4)) for i in np.argsort(changes)[-8:][::-1]],
 'unit_pixel_manifest':hashlib.sha256(''.join(b).encode()).hexdigest()}
 (stage/'pictures.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ['previous','film','joined','bridge','evidence']:p.add_argument(k,type=Path)
 p.add_argument('--reference',type=Path,required=True,help='Verified original through-8 picture before the two targeted repairs')
 test(*vars(p.parse_args()).values())
