"""Check encoded clocks, prefix picture/audio identity, native mix and visual joins."""
from pathlib import Path
import hashlib,subprocess as sp,json,sys
import numpy as np
from scipy.io import wavfile
D=Path(__file__).resolve().parent
master=Path(sys.argv[1]).resolve()
def cmd(*a):return sp.check_output(list(map(str,a)))
def probe(p):return json.loads(cmd('ffprobe','-v','error','-show_streams','-of','json',p))['streams']
def frames(p):
 return [l.split(',')[:6] for l in cmd('ffmpeg','-v','error','-i',p,'-map','0:v:0','-threads','4','-f','framemd5','-').decode().splitlines() if not l.startswith('#')]
def packets(p):
 rows=json.loads(cmd('ffprobe','-v','error','-select_streams','a','-show_packets','-show_entries','packet=dts,pts,data_hash','-show_data_hash','sha256','-of','json',p))['packets']
 return [(i['pts'],i['dts'],i['data_hash']) for i in rows]
def mono(p,start,n):
 return np.frombuffer(cmd('ffmpeg','-v','error','-ss',start,'-i',p,'-t',n,'-ar','48000','-ac','1','-f','f32le','-'),'<f4')
def scene_identity(p):
 return {'name':p.name,'md5':hashlib.md5(p.read_bytes()).hexdigest()}
oldimages=frames(master);oldaudio=packets(master);count=9299
result={}
for number,n in [(46,237),(47,258)]:
 full=D/f'Section-Zero-through-Beat-{number}.mp4';short=D/f'Beat-{number}-preview.mp4'
 current=frames(full);aac=packets(full);stream=probe(full);preview=probe(short)
 assert current[:count]==oldimages and len(current)==count+n
 assert aac[:len(oldaudio)]==oldaudio
 assert int(preview[0]['nb_frames'])==n and int(stream[0]['nb_frames'])==count+n
 assert abs(float(stream[0]['duration'])-float(stream[1]['duration']))<.002
 x=mono(full,count/30,n/30-.02);y=mono(short,0,n/30-.02);rho=float(np.corrcoef(x,y)[0,1]);assert rho>.998
 _,raw=wavfile.read(D/f'mix{number}.wav');peak=float(np.abs(raw).max());assert peak<.96
 pts=np.array([float(l.rstrip('|')) for l in cmd('ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','compact=p=0:nk=1',full).decode().splitlines() if l.strip()]);diff=float(abs(np.sort(pts)-np.arange(len(pts))/30).max());assert diff<.00001
 result[str(number)]={'new_frames':n,'duration_seconds':n/30,'first_frame':count,'next_frame':count+n,'old_decoded_frames_identical':count,'old_audio_packets_and_timestamps_identical':len(oldaudio),'new_audio_correlation':rho,'mix_peak':peak,'max_clock_error':diff,'master':scene_identity(full),'preview':scene_identity(short)}
 oldimages=current;oldaudio=aac;count+=n
assert int(probe(D/'Beats-45-46-47-review.mp4')[0]['nb_frames'])==657
(D/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
