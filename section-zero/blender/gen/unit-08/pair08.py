"""Join the owner's two review movies with their exact stereo PCM mixes.

Run python3 pair08.py Unit07.mp4 Unit07.wav Unit08.mp4 Unit08.wav Pair.mp4
Existing destinations are preserved. Source pictures pass through unchanged.
Requires Python 3.11, FFmpeg and ffprobe. No music or recordings are provided.
"""
from pathlib import Path
import hashlib, subprocess as sp, json, wave, tempfile, sys, argparse, fractions
F=fractions.Fraction
def sha(p):
 with open(p,'rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def check(ok,msg):
 if not ok:raise ValueError(msg)
def probe(path,frames):
 data=sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)])
 v,a=json.loads(data)['streams']
 check(v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['color_space']=='bt709','Incompatible video')
 check((v['width'],v['height'],int(v['nb_frames']),F(v['avg_frame_rate']))==(1280,720,frames,30),'Unexpected dimensions or video timing')
 check(a['channels']==2 and int(a['sample_rate'])==48000,'Stereo clock')
 for x in [a,v]:
  check(x['start_pts']==0 and int(x['duration_ts'])*F(x['time_base'])==F(frames,30),'Unexpected stream duration')
def pics(path):
 out=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','4','-i',str(path),'-map','0:v:0','-an','-fps_mode','passthrough','-c:v','rawvideo','-threads','2','-f','framemd5','-'])
 rows=[r.split(',') for r in out.decode().splitlines() if r and r[0]!='#']
 check([int(r[2]) for r in rows]==list(range(len(rows))),'Frame timestamps')
 return [r[-1].strip() for r in rows]
def build(a,b,c,d,e,n8=2805):
 with wave.open(str(b),"rb") as head:
  n7,remainder=divmod(head.getnframes(),1600)
  check(not remainder and n7 in (2560,2620),"Expected Unit 7 R3, R2 or R1 with an exact 30 Hz clock")
 for path,n,mix in [(a,n7,b),(c,n8,d)]:
  probe(path,n)
  with wave.open(str(mix),'rb') as wav:
   check(wav.getnframes()==n*1600 and wav.getframerate()==48000 and wav.getnchannels()==2,'Unexpected WAV format')
 check(not e.exists(),'Destination already exists')
 with tempfile.TemporaryDirectory() as f:
  tmp=Path(f)
  for path,name in [(a,'seven.mp4'),(c,'eight.mp4')]:
   sp.run(['ffmpeg','-v','error','-nostdin','-n','-i',str(path),'-map','0:v:0','-c:v','copy','-movie_timescale','48000',str(tmp/name)],check=True)
  # Concatenate only H.264 pictures. The individual AAC lead-ins must never
  # move the join. Route PCM through one encoder with sample-accurate cuts.
  playlist=tmp/'sources.ffconcat'
  playlist.write_text(f'ffconcat version 1.0\nfile seven.mp4\nduration {n7/30:.9f}\nfile eight.mp4\n')
  mix='[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS[left];[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS[right];[left][right]concat=n=2:v=0:a=1[out]'
  sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-n','-f','concat','-safe','0','-i',str(playlist),'-i',str(b),'-i',str(d),'-filter_complex',mix,'-map','0:v:0','-map','[out]','-c:v','copy','-c:a','aac','-ar','48000','-ac','2','-b:a','192k','-movie_timescale','48000','-movflags','+faststart','-metadata','title=Direction · Units 7 and 8',str(e)],check=True)
 probe(e,n7+n8)
 expected=pics(a)+pics(c);actual=pics(e)
 check(len(actual)==len(expected)==n7+n8 and actual==expected,'Picture match failed')
 return dict(movie=e.name,sha256=sha(e),source_sha256=[sha(p) for p in [a,b,c,d]],fps=30,frames=len(actual),decoded_pictures_verified=len(actual),first_unit8_frame=n7+1,unit8_sample_offset=n7*1600,stereo_sample_frames=len(actual)*1600)
if __name__=='__main__':
 cli=argparse.ArgumentParser()
 for k in ['unit7','wav7','unit8','wav8','output']:cli.add_argument(k,type=Path)
 v=cli.parse_args()
 print(json.dumps(build(v.unit7,v.wav7,v.unit8,v.wav8,v.output),indent=2))


