"""Deliver two dated review cuts from the Beat 45 master and the keyed Blender scene."""
from pathlib import Path
import sys,subprocess as sp,hashlib
import numpy as np
from scipy.io import wavfile
from PIL import Image
D=Path(__file__).resolve().parent
master=Path(sys.argv[1]).resolve()
assert hashlib.md5(master.read_bytes()).hexdigest()=='9c2f96282a533507fd867f56cd168f94'
def run(*a):
 sp.run(['ffmpeg','-nostdin','-loglevel','error','-y',*map(str,a)],check=True)
def sound(file,start,duration,filter='anull'):
 args=['ffmpeg','-nostdin','-loglevel','error','-ss',str(start),'-i',str(file),'-t',str(duration),'-af',filter,'-ar','48000','-ac','2','-f','f32le','-']
 return np.frombuffer(sp.check_output(args),'<f4').reshape(-1,2)
def level(x):
 return np.sqrt(np.mean(x[np.max(abs(x),axis=1)>.12*abs(x).max()]**2))
counts={46:237,47:258}
def mix():
 n=sum(counts.values())
 music=sound(D/'src/score.mp3',77+(1312+162)/30,n/30,'highpass=f=48,equalizer=f=1600:t=o:w=1.5:g=-2,volume=-19dB,volume=0.25').copy()
 target=level(sound(master,304.83,4.12))
 offset=0
 for number,frames in counts.items():
  take=sound(D/f'voice{number}.wav',0,10)
  if number==47:
   # Hold after cottage and cutter in the native take's two quiet intervals.
   def silence(seconds):return np.zeros((round(seconds*48000),2),np.float32)
   a,b=round(1.94*48000),round(3.52*48000)
   take=np.vstack((silence(.18),take[:a],silence(.37),take[a:b],silence(.30),take[b:]))
  scale=min(.88/abs(take).max(),target/level(take))
  music[offset:offset+len(take)]+=take*scale
  assert len(take)<=frames*1600
  offset+=frames*1600
 assert np.max(np.abs(music))<.96
 for number,frames in counts.items():
  start=0 if number==46 else counts[46]*1600
  wavfile.write(D/f'mix{number}.wav',48000,music[start:start+frames*1600])
def encode(number,begin,frames):
 out=D/f'picture{number}.mp4'
 cache=Image.open(D/'src/Computer-void-start.png').convert('RGBA')
 enc=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate','30','-i','-','-c:v','libx264','-threads','4','-preset','fast','-crf','15','-pix_fmt','yuv420p','-bf','0','-video_track_timescale','15360',str(out)],stdin=sp.PIPE)
 available={int(p.stem) for p in (D/'frames').glob('*.png')};assert max(available)>=444
 poses={1,45,80,154,205,237,238,284,334,395,449,495}
 last=None
 for f in range(begin,begin+frames):
  idx=max(i for i in available if i<=f)
  if idx!=last:
   im=Image.alpha_composite(cache,Image.open(D/'frames'/f'{idx:04d}.png').convert('RGBA')).convert('RGB')
   buf=im.tobytes();last=idx
  if f in poses:im.save(D/f'pose-{f}.jpg',quality=96)
  enc.stdin.write(buf)
 enc.stdin.close();assert enc.wait()==0
 run('-i',out,'-i',D/f'mix{number}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',D/f'Beat-{number}-preview.mp4')
def split_adts(path):
 b=path.read_bytes();i=0
 while i<len(b):
  n=((b[i+3]&3)<<11)+(b[i+4]<<3)+(b[i+5]>>5);assert n>=7
  yield b[i:i+n];i+=n
def attach(old,oldframes,n):
 frames=counts[n]
 run('-i',old,'-map','0:v','-c','copy',D/'prefix-video.mp4')
 (D/'join.txt').write_text(f"file 'prefix-video.mp4'\nduration {oldframes/30:.12f}\nfile 'picture{n}.mp4'\n")
 run('-f','concat','-safe',0,'-i',D/'join.txt','-map','0:v','-c','copy',D/'joined-video.mp4')
 run('-i',old,'-map','0:a','-c','copy','-f','adts',D/'prefix.aac')
 oldpk=list(split_adts(D/'prefix.aac'));skip=(len(oldpk)-1)*1024-oldframes*1600
 assert 0<=skip<1024
 run('-i',D/f'mix{n}.wav','-af',f'atrim=start_sample={skip}','-c:a','aac','-b:a','192k','-f','adts',D/'new.aac')
 (D/'joined.aac').write_bytes(b''.join(oldpk+list(split_adts(D/'new.aac'))[1:]))
 total=(oldframes+frames)*1600
 rule=f'setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{total}-(N-1)*1024)'
 out=D/f'Section-Zero-through-Beat-{n}.mp4'
 run('-i',D/'joined-video.mp4','-f','aac','-i',D/'joined.aac','-map','0:v','-map','1:a','-c','copy','-bsf:a','aac_adtstoasc,'+rule,'-movflags','+faststart',out)
 return out
if __name__=='__main__':
 mix()
 if len(sys.argv)>2 and sys.argv[2]=='audio':sys.exit(0)
 old=master;oldframes=9299;start=1
 for n,frames in counts.items():
  if len(sys.argv)<3 or sys.argv[2]!='from-encoded':
   encode(n,start,frames)
  old=attach(old,oldframes,n);oldframes+=frames;start+=frames
 run('-ss',str(9137/30),'-i',old,'-t','21.9','-c:v','libx264','-preset','fast','-crf','15','-c:a','aac','-b:a','192k','-movflags','+faststart',D/'Beats-45-46-47-review.mp4')
