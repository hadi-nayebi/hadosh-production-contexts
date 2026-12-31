import numpy as np, json,hashlib
from pathlib import Path as P
from script3 import decode,sample
def get(d,n='Voice',c=1): return decode(P(d)/'sound'/f'{n}.flac',c)
old=get('final5')[:,0];new=get('final6')[:,0]
b=get('final6','Bed',2)
assert np.array_equal(b,get('final5','Bed',2))
assert np.array_equal(get('final6','Chapter',2),b.astype('i4')+new[:,None])
idx=np.flatnonzero(old!=new)
diff=[float(idx[0]/48000),float((idx[-1]+1)/48000)]
assert diff[0]>184.5 and diff[-1]<267.12
a,b=[json.load(open(f'final{i}/cues.json'))for i in (5,6)]
assert len([t for t in b if t in a])==76
r={}
for t in b:
 if t in a:continue
 s=new[sample(t['start']-.32):sample(t['end']+.32)].astype('f')
 z=np.r_[s,np.zeros(-len(s)%480)].reshape(-1,480)
 h=np.flatnonzero((z*z).mean(1)>(32768*10**(-44/20))**2)
 assert abs(h[0]-32)<=3 and abs(len(z)-h[-1]-33)<=3
 r[t['name']]=[int(h[0]-32),int(len(z)-h[-1]-33)]
P('final6/qa/audio.json').write_text(json.dumps(dict(stereo_music_all_samples_match=True,voice_change_seconds=diff,protected_cues=76,changed_cues=len(r),boundary_difference_in_10ms_windows=r),indent=2))
print(diff,len(r))
