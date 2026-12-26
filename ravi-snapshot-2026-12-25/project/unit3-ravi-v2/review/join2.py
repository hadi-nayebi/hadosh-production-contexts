import numpy as np, json
from scipy.io import wavfile
R='/home/hatch/workspace/projects/section-zero-blender/'
def L(p):
    s,x=wavfile.read(p,mmap=False); x=np.asarray(x); x=(x/2147483648.0) if x.dtype==np.int32 else x.astype(np.float64)
    return s,(x.mean(1) if x.ndim==2 else x)
sr,fb=L(R+'cut16-build/work/film-bed.wav'); _,rec=L(R+'clean-music/src/workshop-score.f32.wav'); _,b3=L(R+'clean-music/units/u3-clean-bed.wav')
J=int(round(136.8*sr)); RO=int(round(137.8*sr))
# find lag of film-bed tail against recording
y=fb[J-4800:J]; best=None
for lag in range(RO-4800-200,RO-4800+201):
    r=rec[lag:lag+4800]; g=np.dot(y,r)/np.dot(r,r); e=np.abs(y-g*r).max()
    if best is None or e<best[2]: best=(lag,g,e)
o={'u2_tail_rec_offset_s':best[0]/sr+0.1,'u2_tail_gain':best[1],'u2_tail_fit_err':best[2]}
# predicted next sample vs U3 bed first sample (outgoing part)
pred=best[1]*rec[best[0]+4800]; o['u2_next_pred']=float(pred); o['u3_first']=float(b3[0]); o['step']=float(abs(pred-b3[0]))
o['typical_step']=float(np.median(np.abs(np.diff(fb[J-4800:J]))))
json.dump(o,open('join2.json','w'),indent=1); print(o)
