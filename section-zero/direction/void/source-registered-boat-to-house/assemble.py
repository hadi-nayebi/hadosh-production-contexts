from pathlib import Path
import subprocess as sp,sys
import numpy as np
from scipy.io import wavfile
from render import D,N,durations,beat_ids
master=Path(sys.argv[1]).resolve()
def ff(*args):sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True,cwd=D)
def audio(p,start,seconds,af='anull'):
 b=sp.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(p),'-t',str(seconds),'-ac','2','-ar','48000','-af',af,'-f','f32le','-'])
 return np.frombuffer(b,'<f4').reshape(-1,2)
def level(a):return np.sqrt(np.mean(a[np.max(abs(a),axis=1)>.12*abs(a).max()]**2))
ref=level(audio(master,297.9,3))
# Fit the original stereo underscore to the quiet part immediately before its old fade.
from scipy.signal import correlate
entry_frame=9069
entry_time=entry_frame/30
rate=48000
seconds=(N+68)/30
score_filter='highpass=f=48,equalizer=f=1600:t=o:w=1.5:g=-2'
ref_start=301.5
recording=audio(master,ref_start,.6)
source_start=117.
source=audio(D/'score.mp3',source_start,seconds+4,score_filter)
if len(source)<round((seconds+4)*rate):
 # Continue the same instrumental near the end of its track.
 extra=audio(D/'score.mp3',42,seconds+8-len(source)/rate,score_filter)
 overlap=2*rate
 fade=np.linspace(0,1,overlap)[:,None]
 source=np.concatenate([source[:-overlap],source[-overlap:]*(1-fade)+extra[:overlap]*fade,extra[overlap:]])
def stereo_side(a):return a[:,0]-a[:,1]
r=stereo_side(recording)
match=correlate(stereo_side(source[:rate*3]),r,mode='valid',method='fft')
lag=int(np.argmax(match))
excerpt=stereo_side(source[lag:lag+len(r)])
gain=(r@excerpt)/(excerpt@excerpt)
start=lag+round((entry_time-ref_start)*rate)
bed=source[start:start+round(seconds*rate)].copy()*gain
original=audio(master,entry_time,1.)
fade=np.linspace(0,1,len(original))[:,None]
bed[:len(original)]=original*(1-fade)+bed[:len(original)]*fade
print('Underscore aligned at',source_start+lag/rate,'gain',gain,'side correlation',np.corrcoef(r,excerpt)[0,1])
starts=np.r_[0,np.cumsum(durations)[:-1]]
for n,start,dur in zip(beat_ids,starts,durations):
 v=audio(D/f'voice{n}.wav',0,10)
 if n in (49,50):
  # Both takes end with room tone. Keep a short release within their existing beats.
  v=v[:round((dur-.16)*48000)]
 assert len(v)/48000+.14<dur
 k=68*1600+round((start+.14)*48000);bed[k:k+len(v)]+=v*min(.87/abs(v).max(),ref/level(v))
assert abs(bed).max()<.96
wavfile.write(D/'mix.wav',48000,bed)
lead=9137/30-7
ff('-ss',lead,'-t',7,'-i',master,'-i','picture.mp4','-i','mix.wav','-filter_complex','[0:v]trim=end_frame=142,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,fps=30[v];[0:a]atrim=end_sample=227200,asetpts=PTS-STARTPTS[lead];[lead][2:a]concat=n=2:v=0:a=1[sound]','-map','[v]','-map','[sound]','-t',7+N/30,'-c:v','libx264','-threads','4','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','Direction-from-boat-to-house.mp4')

if '--full-film' in sys.argv[2:]:
 ff('-i',master,'-map','0:v','-frames:v',9069,'-c','copy','prefix.mp4')
 # Keep the locked packets intact in the full-length copy. The separate review
 # retains the high-bitrate picture. Two-pass encoding distributes remaining bytes.
 compact=['-i','picture.mp4','-an','-c:v','libx264','-threads','4','-preset','medium','-b:v','71k','-bf','0','-g','240','-pix_fmt','yuv420p','-video_track_timescale','15360']
 ff(*compact,'-pass','1','-f','mp4','/dev/null')
 ff(*compact,'-pass','2','compact.mp4')
 (D/'video-list.txt').write_text("file 'prefix.mp4'\nduration 302.300000000\nfile 'compact.mp4'\n")
 ff('-f','concat','-safe',0,'-i','video-list.txt','-c:v','copy','joined.mp4')
 ff('-i',master,'-map','0:a','-frames:a',14172,'-c','copy','-f','adts','prefix.aac')
 ff('-i','mix.wav','-af','atrim=start_sample=704','-c:a','aac','-b:a','54k','-f','adts','new.aac')
 b=(D/'new.aac').read_bytes();n=((b[3]&3)<<11)+(b[4]<<3)+(b[5]>>5)
 (D/'joined.aac').write_bytes((D/'prefix.aac').read_bytes()+b[n:])
 samples=(9137+N)*1600
 rule=f'setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{samples}-(N-1)*1024)'
 full='Section-Zero-through-Beat-65-concept-directions.mp4'
 ff('-i','joined.mp4','-f','aac','-i','joined.aac','-map','0:v','-map','1:a','-c','copy','-bsf:a','aac_adtstoasc,'+rule,'-movflags','+faststart',full)

