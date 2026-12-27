# For each unit: mix (Cut 15 FLACs concatenated per unit) vs its score at offset 0: least-squares gain and residual.
import numpy as np, soundfile as sf, json
R=48000; SPF=1600
A='work/cut15/Audio/'; mixf=[f'{A}Mix-{i:02}.flac' for i in range(1,14)]
groups={1:[0],2:[1,2],3:[3,4,5],4:[6,7],5:[8,9,10],6:[11,12]}
S={1:'unit1-final/work/snd/01/score.wav'}
for u in range(2,7): S[u]=f'unit1-final/work/snd/0{u}/u{u}-score.wav'
info=sf.info(mixf[0]); print('mix subtype',info.subtype)
out={}
for u,g in groups.items():
    m=np.concatenate([sf.read(mixf[i],dtype='float64')[0] for i in g])
    s,_=sf.read(S[u],dtype='float64'); s=s if s.ndim==2 else s[:,None].repeat(2,1)
    n=min(len(m),len(s))
    # gain from samples where mix ~ score (lowest residual), use global LS then report
    x=s[:n].ravel(); y=m[:n].ravel()
    gl=float(x@y/(x@x))
    res=m[:n]-gl*s[:n]
    # residual where voice absent: compute per 0.5s rms of residual vs score
    w=R//2; r_db=[20*np.log10(np.sqrt(np.mean(res[i:i+w]**2))+1e-12) for i in range(0,n-w,w)]
    out[u]=dict(mix_s=len(m)/R,score_s=len(s)/R,gain=gl,min_resid_db=float(min(r_db)))
    print(u,out[u])
json.dump(out,open('cut16-build/logs/decompose.json','w'),indent=1)
