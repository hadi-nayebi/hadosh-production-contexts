import subprocess as sp,numpy as np
from pathlib import Path
import json,hashlib
def run(*a):return sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','2',*a])
R={}
for k in 'AB':
 p=Path(f'delivery/From-Cabin-to-Concept-Space-{k}.mp4')
 v=run('-i',p,'-vf','scale=480:270','-an','-pix_fmt','gray','-f','rawvideo','-')
 assert len(v)==480*270*2790
 pic=hashlib.sha256(v).hexdigest()
 def data(path):return np.frombuffer(run('-i',path,'-vn','-f','s16le','-'),dtype='<i2').reshape(-1,2)
 a=data(p)[:4464000]
 base=data(f'r3/sound/Chapter-{k}.flac')[8848000:13312000]
 corr=float(np.corrcoef(a[10000:-10000,0],base[10000:-10000,0])[0,1])
 R[k]=dict(frame_count=2790,digest=pic,samples=len(a),correlation=corr,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 assert corr>.999
assert R['A']['digest']==R['B']['digest']
print(R);Path('shorts.json').write_text(json.dumps(R,indent=2))
