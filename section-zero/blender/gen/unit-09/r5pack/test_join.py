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

def test_r5(prefix,folder,evidence):
 """Compare every decoded master frame, then study the phone copy independently."""
 from assemble_r5 import timeline,PRIOR,LEAD
 n=timeline()
 if not __debug__ or n!=2394 or LEAD!=22106:raise ValueError("Wrong picture clock")
 record=json.loads((folder/'assembly.json').read_text())
 if digest(prefix)!=PRIOR:raise ValueError('Wrong original through-eight source')
 unit=folder/'Direction-Unit-09-R5.mp4'
 master=folder/'Direction-Units-01-09-R5.mp4'
 phone=folder/'Direction-Units-01-09-R5-Review.mp4'
 lead=folder/'Direction-Unit-09-R5-Lead.mp4'
 for path in [unit,master,phone,lead]:
  assert record['films'][path.name]['sha256']==digest(path),path.name
 evidence.mkdir(exist_ok=False,parents=True)
 def pixels(src,count):
  # Use all planes. Drop timestamps only after checking the 30 fps clock.
  data=sp.check_output([*FF,'-i',str(src),'-map','0:v:0','-an','-threads','1',
        '-fps_mode','passthrough','-pix_fmt','yuv420p','-f','framehash','-hash','sha256','-'],text=True)
  assert '#tb 0: 1/30' in data
  seq=[]
  for line in data.splitlines():
   if line.startswith('#'):continue
   i,d,p,span,size,h=map(str.strip,line.split(','))
   assert int(p)==int(d)==len(seq) and int(span)==1
   assert int(size)==1280*720*3//2 and len(h)==64
   seq.append(h)
  assert len(seq)==count,(src,len(seq),count)
  return seq
 start=pixels(prefix,LEAD)
 tail=pixels(unit,n)
 combined=pixels(master,LEAD+n)
 assert start+tail==combined and tail[-150:]==pixels(lead,150)
 assert combined[LEAD-1]!=combined[LEAD],'Duplicated first picture'
 def seam(src):
  cmd=[*FF,'-ss',str((LEAD-3.25)/30),'-i',str(src),'-map','0:v','-frames:v','5']
  raw=sp.check_output([*cmd,'-vf','scale=1280:720:flags=lanczos','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-'])
  f=np.frombuffer(raw,dtype=np.uint8).reshape(5,720,1280,3)
  mae=np.abs(np.diff(f.astype('int16'),axis=0)).mean(axis=(1,2,3))
  assert 0.<mae[2]<5.,mae
  sp.run([*cmd,'-vf','scale=420:236:flags=lanczos,tile=5x1','-frames:v','1','-threads','1',str(evidence/(src.stem+'-join.png'))],check=True)
  return list(map(float,mae))
 def survey(src,first):
  # Every image, no skipping or interpolation. Include the prior two seconds.
  cmd=[*FF,'-ss',str(first/30),'-i',str(src),'-map','0:v:0','-an','-vf','scale=420:236:flags=area,format=gray','-fps_mode','passthrough','-threads','1','-f','rawvideo','-']
  changes=[];streak=longest=0;dimmest=(256,0)
  with sp.Popen(cmd,stdout=sp.PIPE) as p:
   last=None;total=0
   while True:
    row=p.stdout.read(420*236)
    if not row:break
    assert len(row)==420*236
    frame=np.frombuffer(row,np.uint8).astype('int16')
    total+=1;dimmest=min(dimmest,(int(frame.max()),total+first))
    if last is not None:
     diff=np.abs(frame-last)
     changes.append(float(diff.mean()))
     streak=streak+1 if diff.max()<3 else 0
     longest=max(streak,longest)
    last=frame
   assert p.wait()==0
  assert total==n+(LEAD-first if first else 0) and dimmest[0]>90,(total,dimmest)
  return dict(frames=total,longest_near_static=longest,dimmest_peak=dimmest,
         largest_changes=[(int(k)+first+2,round(changes[k],5)) for k in np.argsort(changes)[-12:][::-1]])
 result=dict(prefix_frames=len(start),standalone_frames=len(tail),joined_frames=len(combined),
        lead_frames=150,first_new_picture_distinct=True,joined_sha256=digest(master),
        ordered_pixel_hash=hashlib.sha256(''.join(combined).encode()).hexdigest(),
        master_join_rgb_steps=seam(master),review_join_rgb_steps=seam(phone),
        standalone=survey(unit,0),review=survey(phone,LEAD-60))
 (evidence/'pictures.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result))

if __name__=='__main__':
 import sys
 if len(sys.argv)>1 and sys.argv[1]=='--r5':
  p=argparse.ArgumentParser(description='R5 prefix, assembly folder and fresh audit directory')
  for k in ['prefix','folder','evidence']:p.add_argument(k,type=Path)
  test_r5(**vars(p.parse_args(sys.argv[2:])))
  sys.exit(0)
 p=argparse.ArgumentParser()
 for k in ['previous','film','joined','bridge','evidence']:p.add_argument(k,type=Path)
 p.add_argument('--reference',type=Path,required=True,help='Verified original through-8 picture before the two targeted repairs')
 for key in ['six','seven','original','revised','lead']:p.add_argument('--'+key,type=Path,required=True)
 audit(**vars(p.parse_args()))
