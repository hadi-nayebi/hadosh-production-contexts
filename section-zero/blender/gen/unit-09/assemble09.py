"""Assemble the consecutive picture intervals and mux matching sound without retiming."""
import subprocess as sp,hashlib,json,argparse
from pathlib import Path
if not __debug__:raise RuntimeError('Run with assertions enabled')
P=Path(__file__).resolve().parent
spec=P/'filmwork/unit9-build/spec'
fps=30
LEAD_SHA='d0cf8b651874d3eb2c5936668abf59e0054f4c4d0962b728cd3e360f0b242adb'
def verify_lead(file):
 with file.open('rb') as src:
  if hashlib.file_digest(src,'sha256').hexdigest()!=LEAD_SHA:
   raise ValueError('Use the verified standalone Unit 8 R7 movie')
def frames09():
 plan=json.loads((spec/'timing.json').read_text())
 assert plan['frames']*1600==plan['samples'] and plan['fps']==fps
 return plan['frames']
def probe(file,stream):
 return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams',stream,'-show_streams','-of','json',str(file)]))['streams'][0]
def encode(*args):
 sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-n','-threads','2','-filter_threads','1',*map(str,args)],check=True)
def movie(file,n,check_audio=True):
 v=probe(file,'v:0')
 assert (int(v['nb_frames']),v['width'],v['height'],v['r_frame_rate'])==(n,1280,720,'30/1'),v
 assert abs(float(v['duration'])-n/fps)<.00001 and float(v['start_time'])==0
 if check_audio:
  a=probe(file,'a:0')
  assert a['sample_rate']=='48000' and a['channels']==2 and int(a['duration_ts'])==n*1600 and float(a['start_time'])==0,a
def picture(files,listing,dst):
 def name(p):return str(p.resolve()).replace("'","'\\''")
 listing.write_text(''.join("file '"+name(p)+"'\n" for p in files))
 encode('-f','concat','-safe','0','-i',listing,'-map','0:v:0','-an','-c:v','copy','-video_track_timescale','90000',dst)
def exact_picture(parts,dst):
 """Decode independent ranges onto one clock and one H.264 parameter set."""
 args=[];filters=[];labels=[]
 for i,(file,first,stop) in enumerate(parts):
  if not 0<=first<stop:raise ValueError('Empty picture range')
  stream=probe(file,'v:0')
  if stream['pix_fmt']!='yuv420p' or stream.get('color_space','bt709') not in ('bt709','unknown'):
   raise ValueError(f'Check source format or color matrix in {file}')
  args.extend(['-threads','2','-i',file])
  filters.append(f'[{i}:v:0]trim=start_frame={first}:end_frame={stop},settb=1/30,setpts=N[v{i}]')
  labels.append(f'[v{i}]')
 filters.append(''.join(labels)+f'concat=n={len(parts)}:v=1:a=0,settb=1/30,setpts=N[picture]')
 encode(*args,'-filter_complex_threads','2','-filter_complex',';'.join(filters),'-map','[picture]',
        '-fps_mode','cfr','-r:v','30','-an','-c:v','libx264','-threads','4','-preset','veryfast','-qp','0',
        '-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-video_track_timescale','90000',dst)
 movie(dst,sum(end-start for _,start,end in parts),False)

def mux(v,a,out,copy=False):
 ac=['-c:a','copy'] if copy else ['-c:a','aac','-ar','48000','-ac','2','-b:a','320k']
 encode('-i',v,'-i',a,'-map','0:v','-map','1:a','-c:v','copy',*ac,'-movie_timescale','48000','-avoid_negative_ts','disabled','-movflags','+faststart',out)
def join(directory,stage,previous=None,joined_sound=None,lead=None,lead_sound=None):
 count=frames09()
 if bool(previous)!=bool(joined_sound) or bool(lead)!=bool(lead_sound):
  raise ValueError('Each picture input needs its matched sound')
 if lead:verify_lead(lead)
 directory=directory.resolve();stage=stage.resolve();stage.mkdir(exist_ok=True,parents=True)
 if any(stage.iterdir()):raise FileExistsError('Use an empty assembly folder')
 import render_stamp09
 settings=render_stamp09.verify(directory)
 if settings['SIZE']!=100:raise ValueError('Assemble full-size frames')
 inputs=render_stamp09.sources()
 def audio_sources():
  return {key:render_stamp09.digest(path) for key,path in
          [('previous_sha256',previous),('lead_sound_sha256',lead_sound)] if path}
 sound_hashes=audio_sources()
 written=[]
 files=sorted(directory.glob('[0-9][0-9][0-9][0-9][0-9].mp4'))
 here=1
 for p in files:
  assert int(p.stem)==here,(p,here)
  n=int(probe(p,'v:0')['nb_frames']);movie(p,n,False)
  render_stamp09.interval(p,here,here+n-1)
  here+=n
 assert here==count+1
 v=stage/'Unit09.picture.mp4'
 if not v.exists():picture(files,stage/'intervals.txt',v)
 movie(v,count,False)
 review=stage/'Direction-Unit-09-R3.mp4'
 if not review.exists():mux(v,P/'filmwork/audio/Unit-09.wav',review)
 movie(review,count)
 written.append(review)
 for stem,before,size,sound,copy in [('Units-01-09',previous,22106,joined_sound,True),('08-into-09',lead,360,lead_sound,False)]:
  if not before:continue
  first=0 if copy else 3294-size
  movie(before,first+size)
  temp=stage/(stem+'.picture.mp4')
  exact_picture([(before,first,first+size),(v,0,count)],temp)
  out=stage/('Direction-'+stem+'-R3.mp4')
  if not out.exists():mux(temp,sound,out,copy)
  movie(out,size+count)
  print('Joined',out.name,flush=True)
  temp.unlink()
  written.append(out)
 if inputs!=render_stamp09.sources() or sound_hashes!=audio_sources():
  raise ValueError('Scene or mix changed during assembly')
 manifest=dict(inputs=inputs,settings=settings,frames=count,
               films={p.name:render_stamp09.digest(p) for p in written},**sound_hashes)
 with (stage/'assembly.json').open('x') as receipt:
  json.dump(manifest,receipt,sort_keys=True,indent=2)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['directory','stage','--previous','--joined-sound','--lead','--lead-sound']:p.add_argument(k,type=Path)
 join(**vars(p.parse_args()))
