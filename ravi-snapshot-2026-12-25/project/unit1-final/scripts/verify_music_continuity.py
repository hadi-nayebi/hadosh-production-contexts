"""Prove the music bed is one continuous unedited run of the source: windowed alignment of a mix against the source score.
Reports the best source offset (lag) for every 1 s window; a single constant lag = zero joins."""
import soundfile as sf, numpy as np, sys, json
from scipy.signal import correlate
src, mix, out = sys.argv[1:4]
s,_=sf.read(src); s=s.mean(1); x,_=sf.read(mix); x=x.mean(1) if x.ndim>1 else x
R=48000; W=R; rows=[]
for t0 in range(0, min(len(x), len(s)+3*R)-W, W//2):
    w=x[t0:t0+W]
    if np.sqrt((w**2).mean())<1e-5: continue
    lo=max(0,t0-3*R); hi=min(len(s),t0+W+3*R)
    if hi-lo<W: continue
    c=correlate(s[lo:hi],w,mode='valid'); j=int(np.argmax(np.abs(c)))
    seg=s[lo+j:lo+j+W]; k=(seg*w).sum()/max((seg*seg).sum(),1e-12)
    rows.append(dict(t=round(t0/R,2), lag_s=round((lo+j-t0)/R,4), corr=round(float(np.abs(c[j])/np.sqrt((seg*seg).sum()*(w*w).sum()+1e-20)),3)))
lags=sorted(set(r['lag_s'] for r in rows if r['corr']>0.5))
json.dump(dict(rows=rows,distinct_lags=lags),open(out,'w'),indent=1)
print('windows',len(rows),'distinct music offsets (corr>0.5):',lags)
