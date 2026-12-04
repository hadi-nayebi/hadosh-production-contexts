from pathlib import Path
import subprocess as sp,sys,json,hashlib
import numpy as np
from scipy.io import wavfile
D=Path(__file__).resolve().parent;master=Path(sys.argv[1]);full=D/'Section-Zero-through-Beat-45.mp4';beat=D/'Beat-45-first-void-beat.mp4'
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
def ff(*cmd):return sp.check_output(['ffmpeg','-v','error',*map(str,cmd)])
def dig(p,kind):
 if kind=='v':
  raw=ff('-i',p,'-map','0:v:0','-threads','3','-f','framemd5','-')
 else:
  raw=ff('-i',p,'-map','0:a:0','-c','copy','-f','framehash','-hash','sha256','-')
 return [l.split(',')[:6] for l in raw.decode().splitlines() if not l.startswith('#')]
def audio(p,start,length):
 return np.frombuffer(ff('-ss',start,'-i',p,'-t',length,'-ac','1','-ar','48000','-f','f32le','-'),'<f4')
assert int(probe(beat)[0]['nb_frames'])==162
streams=probe(full);assert int(streams[0]['nb_frames'])==9299
assert abs(float(streams[0]['duration'])-float(streams[1]['duration']))<.002,(streams[0]['duration'],streams[1]['duration'])
a=dig(master,'a');b=dig(full,'a')
assert all((i[1:3],i[4:])==(j[1:3],j[4:]) for i,j in zip(a,b)) and len(b)>len(a)
a1=dig(master,'v');b1=dig(full,'v');assert a1==b1[:9137] and len(a1)==9137
x=audio(full,9137/30,5.39);y=audio(beat,0,5.39);rho=np.corrcoef(x,y)[0,1];assert rho>.998,rho
clock=[float(i) for i in sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','frame=best_effort_timestamp_time','-of','compact=p=0:nk=1',str(full)]).decode().replace('|','').splitlines() if i.strip()];dev=max(abs(np.array(clock)-np.arange(len(clock))/30));assert dev<.00001,dev
r=dict(frames=162,fps=30,beat_duration=5.4,cumulative_frames=9299,cumulative_duration=9299/30,first_new_frame=9137,last_displayed_frame=9298,all_prefix_decoded_pictures_identical=len(a1),all_prefix_audio_access_units_identical=len(a),peak_frame_clock_error_seconds=dev,beat_audio_comparison_correlation=rho)
(D/'verification.json').write_text(json.dumps(r,indent=2));print(r)
