"""Check decoded pictures at 30 fps, including the actual join to Unit 8."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import hashlib,subprocess as sp,json,argparse
import numpy as np
from assemble09 import movie,frames09,verify_lead
from cumulative_audio import digest
from prepare_through08 import (SIX, SEVEN, EIGHT, END, verify_picture,
                               frames as md5s, pickup, bounds, verify_sound)
FF=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-filter_threads','1']
def audit(previous,film,joined,bridge,evidence,reference,six,seven,original,revised,lead):
 verify_lead(lead)
 count=frames09()
 old,stage=previous,evidence
 if not __debug__:raise RuntimeError('Run without -O')
 stage.mkdir(exist_ok=True,parents=True)
 for file,n in [(film,count),(joined,END+count),(bridge,360+count),(lead,END-EIGHT)]:movie(file,n)
 a=verify_picture(reference,six,seven,old)
 x,y,first,last=pickup(original,revised)
 sound=verify_sound(reference,old,x,y,*bounds(first,last))
 b,c,d=map(md5s,(film,joined,bridge))
 assert len(b)==count and a+b==c and d==md5s(lead)[-360:]+b, 'Joined pictures differ'
 # Decode small luminance fields one at a time. No keyframe skipping.
 changes=[];streak=0;longest=0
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
  data=sp.check_output([*FF,'-ss',str((start-3.25)/30),'-i',str(file),'-frames:v','5','-pix_fmt','rgb24','-f','rawvideo','-'])
  frames=np.frombuffer(data,np.uint8).reshape(5,720,1280,3)
  u,v=frames[2],frames[3]
  mae=float(np.abs(v.astype('int16')-u).mean())
  assert mae<5,mae
  sp.run([*FF,'-y','-ss',str((start-3.25)/30),'-i',str(file),'-vf','scale=412:232:flags=lanczos,tile=5x1','-frames:v','1','-threads','1',str(stage/(file.stem+f'-join-{start}.png'))],check=True)
  return mae
 result={'master_sha256':digest(joined),'unit_sha256':digest(film),'bridge_sha256':digest(bridge),'locked_prefix_frames':SIX,'locked_unit8_frames':END-EIGHT,'pickup_check':sound,
 'mean_delta_5_to_6_rgb_255':joint(joined,SIX),'mean_delta_6_to_7_rgb_255':joint(joined,SEVEN),
 'mean_delta_7_to_8_rgb_255':joint(joined,EIGHT),'prior_frames_verified':len(a),'unit_frames_verified':len(b),'joined_frames_verified':len(c),'bridge_identical_suffix':d[360:]==b,
 'longest_static_frames_at_phone_size':longest,'mean_delta_8_to_9_rgb_255':joint(joined,len(a)),'bridge_delta_rgb_255':joint(bridge,360),
 'largest_luma_changes':[(int(i)+2,round(changes[i],4)) for i in np.argsort(changes)[-8:][::-1]],
 'unit_pixel_manifest':hashlib.sha256(''.join(b).encode()).hexdigest()}
 (stage/'pictures.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ['previous','film','joined','bridge','evidence']:p.add_argument(k,type=Path)
 p.add_argument('--reference',type=Path,required=True,help='Verified original through-8 picture before the two targeted repairs')
 for key in ['six','seven','original','revised','lead']:p.add_argument('--'+key,type=Path,required=True)
 audit(**vars(p.parse_args()))
