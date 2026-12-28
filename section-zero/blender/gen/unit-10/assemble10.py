"""Assemble the consecutive picture intervals and mux matching sound without retiming."""
import subprocess as sp,sys,os,hashlib,json,argparse
from pathlib import Path
P=Path(__file__).resolve().parent
spec=P/'filmwork/unit10-build/spec'
plan=json.loads((spec/'timing.json').read_text())
count=plan['frames'];fps=plan['fps']
assert count*1600==plan['samples'] and fps==30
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
def mux(v,a,out,copy=False):
 ac=['-c:a','copy'] if copy else ['-c:a','aac','-ar','48000','-ac','2','-b:a','320k']
 encode('-i',v,'-i',a,'-map','0:v','-map','1:a','-c:v','copy',*ac,'-movie_timescale','48000','-avoid_negative_ts','disabled','-movflags','+faststart',out)
def join(directory,stage,previous=None,joined_sound=None,prior_frames=2700):
 directory=directory.resolve();stage=stage.resolve();stage.mkdir(exist_ok=True,parents=True)
 files=sorted(directory.glob('[0-9][0-9][0-9][0-9][0-9].mp4'))
 here=1
 for p in files:
  assert int(p.stem)==here,(p,here)
  n=int(probe(p,'v:0')['nb_frames']);movie(p,n,False);here+=n
 assert here==count+1
 v=stage/'Unit10.picture.mp4'
 if not v.exists():picture(files,stage/'intervals.txt',v)
 movie(v,count,False)
 review=stage/'Direction-Unit-10-R1.mp4'
 if not review.exists():mux(v,P/'filmwork/audio/Unit-10.wav',review)
 movie(review,count)
 if previous:
  assert prior_frames in (360,2700,24806)
  assert joined_sound
  stem={360:'09-into-10',2700:'Units-09-10',24806:'Units-01-10'}[prior_frames]
  out=stage/('Direction-'+stem+'-R1.mp4')
  if prior_frames==360:
   movie(previous,2700)
   prefix=stage/'lead.mp4'
   if not prefix.exists():
    encode('-ss','78','-i',previous,'-t','12','-map','0:v:0','-map','0:a:0','-c:v','libx264','-threads','3','-preset','fast','-crf','14','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','90000','-movie_timescale','48000','-c:a','aac','-b:a','256k',prefix)
  else:prefix=previous
  movie(prefix,prior_frames)
  # Set the first duration explicitly. Never materialize or re-encode
  # a duplicate of the long prefix in the working directory.
  listing=stage/(stem+'.txt')
  def line(f):return "file '"+str(f.resolve()).replace("'","'\\''")+"'\n"
  listing.write_text(line(prefix)+'duration '+str(prior_frames/30.)+'\n'+line(review))
  ac=['-c:a','copy'] if prior_frames==24806 else ['-c:a','aac','-ar','48000','-ac','2','-b:a','320k']
  encode('-f','concat','-safe','0','-i',listing,'-i',joined_sound,'-map','0:v:0','-map','1:a:0','-c:v','copy',*ac,'-video_track_timescale','90000','-movie_timescale','48000','-avoid_negative_ts','disabled','-movflags','+faststart',out)
  movie(out,prior_frames+count)
  print('Joined',out.name,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['directory','stage','--previous','--joined-sound']:p.add_argument(k,type=Path)
 p.add_argument('--prior-frames',type=int,default=2700)
 join(**vars(p.parse_args()))
