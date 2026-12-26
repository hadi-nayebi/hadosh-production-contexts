# Lag-agnostic duplicate search across the six unit scores (one film-long bed as Cut 13 plays them).
import soundfile as sf, numpy as np, librosa, json, sys
from scipy.signal import fftconvolve
P=['work/snd/01/score.wav','work/snd/02/u2-score.wav','work/snd/03/u3-score.wav','work/snd/04/u4-score.wav','work/snd/05/u5-score.wav','work/snd/06/u6-score.wav']
if len(sys.argv)>1: P=sys.argv[1:]
SR=4000; segs=[]; starts=[]; t=0
for p in P:
    y,sr=sf.read(p); m=y.mean(1) if y.ndim>1 else y
    r=librosa.resample(m.astype(np.float32),orig_sr=sr,target_sr=SR); segs.append(r); starts.append(t); t+=len(r)/SR
x=np.concatenate(segs).astype(np.float64); N=len(x)
c2=np.concatenate([[0],np.cumsum(x*x)])
BL=int(1.0*SR); HOP=int(1.0*SR); hits=[]
for s in range(0,N-BL,HOP):
    b=x[s:s+BL]; nb=np.linalg.norm(b)
    if nb<1e-3*np.sqrt(BL): continue
    cc=fftconvolve(x,b[::-1],mode='valid')
    e=np.sqrt(np.maximum(c2[BL:]-c2[:-BL],1e-12)); r=cc/(e*nb)
    lo,hi=max(0,s-SR),min(len(r),s+SR); r[lo:hi]=0
    j=int(np.argmax(r))
    if r[j]>0.9: hits.append((round(s/SR,2),round(j/SR,2),round(float(r[j]),4)))
print('unit starts (s, Cut 13 film time):',[round(v,2) for v in starts])
print('blocks with a near-identical copy elsewhere (corr>0.9):',len(hits))
for h in hits: print('  ',h)
