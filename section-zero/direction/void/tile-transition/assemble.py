from pathlib import Path
import subprocess as sp,json,sys
import numpy as np
from scipy.io import wavfile
D=Path(__file__).resolve().parent
master=Path(sys.argv[1]).resolve()
def ff(*args):sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True,cwd=D)
def audio(p,start,seconds,af='anull'):
 b=sp.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(p),'-t',str(seconds),'-ac','2','-ar','48000','-af',af,'-f','f32le','-'])
 return np.frombuffer(b,'<f4').reshape(-1,2)
def level(a):return np.sqrt(np.mean(a[np.max(abs(a),axis=1)>.12*abs(a).max()]**2))
ref=level(audio(master,297.9,3))
bed=audio(D/'score.mp3',77+1312/30,29,'highpass=f=48,equalizer=f=1600:t=o:w=1.5:g=-2,volume=-19dB,volume=0.25').copy()
bed[:14400]*=np.linspace(0,1,14400)[:,None]
for n,t in [(45,.14),(46,7.84),(47,14.74),(48,21.34)]:
 v=audio(D/f'voice{n}.wav',0,9)
 k=round(t*48000);bed[k:k+len(v)]+=v*min(.87/abs(v).max(),ref/level(v))
assert len(bed)==870*1600 and abs(bed).max()<.96
wavfile.write(D/'mix.wav',48000,bed)
ff('-i','picture.mp4','-i','mix.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','Beats-45-48-photograph.mp4')
ff('-i',master,'-map','0:v','-frames:v',9137,'-c','copy','prefix.mp4')
(D/'video-list.txt').write_text("file 'prefix.mp4'\nduration 304.566666667\nfile 'picture.mp4'\n")
# Compact only the new video stream for the cumulative Drive upload.
ff('-i','picture.mp4','-c:v','libx264','-threads','4','-preset','medium','-b:v','300k','-maxrate','650k','-bufsize','750k','-bf','0','-g','120','-pix_fmt','yuv420p','-video_track_timescale','15360','compact.mp4')
(D/'video-list.txt').write_text((D/'video-list.txt').read_text().replace('picture.mp4','compact.mp4'))
ff('-f','concat','-safe',0,'-i','video-list.txt','-c:v','copy','joined.mp4')
ff('-i',master,'-map','0:a','-frames:a',14278,'-c','copy','-f','adts','prefix.aac')
ff('-i','mix.wav','-af','atrim=start_sample=448','-c:a','aac','-b:a','192k','-f','adts','new.aac')
b=(D/'new.aac').read_bytes();n=((b[3]&3)<<11)+(b[4]<<3)+(b[5]>>5)
(D/'joined.aac').write_bytes((D/'prefix.aac').read_bytes()+b[n:])
samples=(9137+870)*1600
rule=f'setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{samples}-(N-1)*1024)'
full='Section-Zero-through-Beat-48-print.mp4'
ff('-i','joined.mp4','-f','aac','-i','joined.aac','-map','0:v','-map','1:a','-c','copy','-bsf:a','aac_adtstoasc,'+rule,'-movflags','+faststart',full)
lead_start=str(9137/30-7)
ff('-ss',lead_start,'-t',7,'-i',master,'-i','picture.mp4','-ss',lead_start,'-i',full,
   '-filter_complex','[0:v]setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]',
   '-map','[v]','-map','2:a','-t',36,'-c:v','libx264','-threads','4','-crf','16','-preset','fast',
   '-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','Workshop-through-Beat-48-review.mp4')
for name,start,dur in [('45',0,7.7),('46',7.7,6.9),('47',14.6,6.6),('48',21.2,7.8)]:
 ff('-ss',start,'-i','Beats-45-48-photograph.mp4','-t',dur,'-c:v','libx264','-threads','3','-crf','15','-c:a','aac','-movflags','+faststart','Beat-'+name+'.mp4')
