from pathlib import Path
import sys,subprocess as sp,json
from hashlib import sha256
import numpy as np
from render import N
D=Path(__file__).resolve().parent
master=Path(sys.argv[1]).resolve()
full=D/'Section-Zero-through-Beat-65-concept-directions.mp4'
def packet_rows(p,stream):
 raw=sp.check_output(['ffprobe','-v','error','-select_streams',stream,'-show_packets','-show_data_hash','sha256','-show_entries','packet=pts,dts,data_hash','-of','json',str(p)])
 return [(q['pts'],q['dts'],q['data_hash']) for q in json.loads(raw)['packets']]
def samples(p,t,d):
 raw=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(p),'-t',str(d),'-ar','48000','-ac','1','-f','f32le','-'])
 return np.frombuffer(raw,'<f4')
for typ,n in [('v',9069),('a',14172)]:
 old=packet_rows(master,typ);new=packet_rows(full,typ)
 assert old[:n]==new[:n] and len(new)>n
 if typ=='v':
  assert len(new)==(9137+N) and all(q[0]==i*512 for i,q in enumerate(new))
review=D/'Direction-from-boat-to-house.mp4'
def stream_sizes(path):
 info=sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,duration,nb_frames','-of','json',str(path)])
 return json.loads(info)['streams']
for path,frames in [(review,(210+N)),(full,(9137+N))]:
 video,audio=stream_sizes(path)
 assert int(video['nb_frames'])==frames and abs(float(audio['duration'])-frames/30)<.04
# Compare the HQ review to its PCM source, and verify every cumulative AAC
# access unit against a fresh independent encoding at that copy's bitrate.
a=samples(review,142/30,((68+N)/30-.3));b=samples(D/'mix.wav',0,((68+N)/30-.3))
corr=np.corrcoef(a,b)[0,1];assert corr>.99,corr
ref=sp.check_output(['ffmpeg','-v','error','-i',str(D/'mix.wav'),'-af','atrim=start_sample=704','-c:a','aac','-b:a','54k','-f','adts','-'])
hashes=[];start=0
while start<len(ref):
 header=ref[start:start+7];size=((header[3]&3)<<11)+(header[4]<<3)+(header[5]>>5)
 assert size>=7
 hashes.append('SHA256:'+sha256(ref[start+7:start+size]).hexdigest());start+=size
suffix=[row[2] for row in packet_rows(full,'a')[14172:]]
assert suffix==hashes[1:],(len(suffix),len(hashes))
print('Verified original 9069 video and 14172 audio packets, frame timing, all new cumulative audio packets and HQ review PCM correlation',corr)
