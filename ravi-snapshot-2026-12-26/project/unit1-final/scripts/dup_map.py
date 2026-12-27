# Map every repeated passage in the film-long music bed: runs of 1 s blocks that recur at a constant offset.
import soundfile as sf, numpy as np, librosa, json, sys
from scipy.signal import fftconvolve, find_peaks
P=sys.argv[2:] ; OUT=sys.argv[1]
SR=4000; segs=[]; starts=[]; t=0
for p in P:
    y,sr=sf.read(p); m=y.mean(1) if y.ndim>1 else y
    r=librosa.resample(m.astype(np.float32),orig_sr=sr,target_sr=SR); segs.append(r); starts.append(t); t+=len(r)/SR
x=np.concatenate(segs).astype(np.float64); N=len(x)
c2=np.concatenate([[0],np.cumsum(x*x)])
BL=SR; pairs=[]
for s in range(0,N-BL,SR):
    b=x[s:s+BL]; nb=np.linalg.norm(b)
    if nb<1e-3*np.sqrt(BL): continue
    cc=fftconvolve(x,b[::-1],mode='valid'); e=np.sqrt(np.maximum(c2[BL:]-c2[:-BL],1e-12)); r=cc/(e*nb)
    r[max(0,s-SR):s+SR]=0
    pk,_=find_peaks(r,height=0.98,distance=SR//2)
    for j in pk:
        if j>s: pairs.append((s/SR,j/SR))
# group by offset (rounded 0.05 s), then contiguous runs
from collections import defaultdict
g=defaultdict(list)
for a,b in pairs: g[round((b-a)*20)/20].append(a)
runs=[]
for off,al in g.items():
    al=sorted(al); st=al[0]; pv=al[0]
    for a in al[1:]+[None]:
        if a is None or a-pv>1.5:
            runs.append(dict(first_at=round(st,2),copy_at=round(st+off,2),seconds=round(pv-st+1,1),offset=off)); 
            if a is not None: st=a
        if a is not None: pv=a
runs=[r for r in runs if r['seconds']>=3]
runs.sort(key=lambda r:r['first_at'])
def unit(t):
    k=max(i for i,s in enumerate(starts) if s<=t+1e-6); return k+1, round(t-starts[k],2)
for r in runs: r['first_unit_local']=unit(r['first_at']); r['copy_unit_local']=unit(r['copy_at'])
json.dump(dict(unit_starts=starts,runs=runs),open(OUT,'w'),indent=1)
print('unit starts',[round(s,2) for s in starts]); print(len(runs),'repeated passages >=3 s')
for r in runs: print(r)
