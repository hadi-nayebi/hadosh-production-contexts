"""Rebuild the review using the approved MP4 and rendered Blender foreground frames."""
from pathlib import Path
import subprocess as sp,sys,hashlib,json,math
import numpy as np
from PIL import Image
from scipy.io import wavfile
D=Path(__file__).resolve().parent
master=Path(sys.argv[1]).resolve()
assert hashlib.md5(master.read_bytes()).hexdigest()=='254356ea5b1c7d638f3928c2df88569d'
def ff(*args):
 sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)
def data(*args):
 return sp.check_output(['ffmpeg','-nostdin','-v','error',*map(str,args)])
def audio(source,t,dur,filters='anull'):
 return np.frombuffer(data('-ss',t,'-i',source,'-t',dur,'-af',filters,'-ac',2,'-ar',48000,'-f','f32le','-'),'<f4').reshape(-1,2)
def level(x):
 return np.sqrt(np.mean(x[np.max(abs(x),axis=1)>.12*abs(x).max()]**2))
N=162
bg=Image.open(D/'Computer-void-start.png').convert('RGBA')
if not (D/'picture.mp4').exists():
 encoder=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-threads','4','-crf','15','-preset','fast','-pix_fmt','yuv420p','-bf','0','-video_track_timescale','15360',str(D/'picture.mp4')],stdin=sp.PIPE)
 for i in range(1,N+1):
  fg=Image.open(D/'frames'/f'{min(i,122):04}.png').convert('RGBA')
  frame=Image.alpha_composite(bg,fg).convert('RGB')
  if i in [1,23,47,83,130]:frame.save(D/f'pose-{i}.jpg',quality=94)
  encoder.stdin.write(frame.tobytes())
 encoder.stdin.close();assert encoder.wait()==0
bed=audio(D/'score.mp3',77+1312/30,5.4,'highpass=f=48,equalizer=f=1600:t=o:w=1.5:g=-2,volume=-19dB,volume=0.25').copy()
bed[:14400]*=np.linspace(0,1,14400)[:,None]
voice=audio(D/'narration.wav',0,5);ref=audio(master,297.9,3)
bed[:len(voice)]+=voice*min(level(ref)/level(voice),.87/np.max(abs(voice)))
assert abs(bed).max()<.95
wavfile.write(D/'mix.wav',48000,bed)
ff('-i',D/'picture.mp4','-i',D/'mix.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',D/'Beat-45-first-void-beat.mp4')
# Independent video concatenation avoids the AAC priming offset in a two-track concat.
ff('-i',master,'-map','0:v:0','-c','copy',D/'prefix-picture.mp4')
(D/'video-list.txt').write_text("file 'prefix-picture.mp4'\nduration 304.566666667\nfile 'picture.mp4'\n")
ff('-f','concat','-safe',0,'-i',D/'video-list.txt','-c:v','copy',D/'joined-picture.mp4')
# Reuse every original AAC access unit. Its last packet contains 448 padded,
# near-silent samples after the join. Start new encoded audio on the next AAC grid point.
ff('-i',master,'-map','0:a:0','-c:a','copy','-f','adts',D/'prefix.aac')
ff('-i',D/'mix.wav','-af','atrim=start_sample=448','-c:a','aac','-b:a','192k','-f','adts',D/'tail.aac')
def packets(p):
 buf=p.read_bytes();off=0
 while off<len(buf):
  n=((buf[off+3]&3)<<11)+(buf[off+4]<<3)+(buf[off+5]>>5);assert n>=7
  yield buf[off:off+n];off+=n
pre=list(packets(D/'prefix.aac'));assert len(pre)==14278
suffix=list(packets(D/'tail.aac'))[1:]
(D/'all.aac').write_bytes(b''.join(pre+suffix))
total=(9137+N)*1600
flt=f"setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{total}-(N-1)*1024)"
ff('-i',D/'joined-picture.mp4','-f','aac','-i',D/'all.aac','-map','0:v:0','-map','1:a:0','-c','copy','-bsf:a','aac_adtstoasc,'+flt,'-movflags','+faststart',D/'Section-Zero-through-Beat-45.mp4')
