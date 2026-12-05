from pathlib import Path
import sys,subprocess as sp,json
from hashlib import sha256
import numpy as np
D=Path(__file__).resolve().parent
master=Path(sys.argv[1]).resolve()
full=D/'Section-Zero-through-Beat-46-tile-revision.mp4'
def packet_rows(p,stream):
 raw=sp.check_output(['ffprobe','-v','error','-select_streams',stream,'-show_packets','-show_data_hash','sha256','-show_entries','packet=pts,dts,data_hash','-of','json',str(p)])
 return [(q['pts'],q['dts'],q['data_hash']) for q in json.loads(raw)['packets']]
def samples(p,t,d):
 raw=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(p),'-t',str(d),'-ar','48000','-ac','1','-f','f32le','-'])
 return np.frombuffer(raw,'<f4')
for typ,n in [('v',9137),('a',14278)]:
 old=packet_rows(master,typ);new=packet_rows(full,typ)
 assert old[:n]==new[:n] and len(new)>n
 if typ=='v':
  assert len(new)==9575 and all(q[0]==i*512 for i,q in enumerate(new))
review=D/'Workshop-to-grid-review.mp4'
a=samples(review,7,14.5);b=samples(full,9137/30,14.5)
corr=np.corrcoef(a,b)[0,1];assert corr>.99,corr
print('Verified 9137 locked video packets, 14278 audio packets, presentation timestamps, and review audio correlation',corr)
