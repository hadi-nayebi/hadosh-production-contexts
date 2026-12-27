"""Exact sample alignment of each unit score to workshop-score (mp3 decode), piecewise, with gain fit and windowed residual."""
import numpy as np, sys, json
from scipy.io import wavfile
from scipy.signal import fftconvolve
P='/home/hatch/workspace/projects/section-zero-blender/'
SR=48000
def rd(p):
    sr,x=wavfile.read(p); assert sr==SR
    if x.dtype==np.int32: x=x.astype('float64')/2**31
    elif x.dtype==np.int16: x=x.astype('float64')/2**15
    else: x=x.astype('float64')
    return x if x.ndim==2 else np.stack([x,x],1)
SRC=rd(P+'clean-music/src/workshop-score.f32.wav')
SC={u:P+f'unit1-final/work/snd/0{u}/'+('score.wav' if u==1 else f'u{u}-score.wav') for u in range(1,7)}
def locate(seg, approx=None, rng=None):
    q=seg.mean(1); v=SRC.mean(1)
    if approx is not None:
        a=max(0,approx-rng); b=min(len(v),approx+rng+len(q)); v=v[a:b]
    else: a=0
    c=fftconvolve(v,q[::-1],mode='valid')
    le=fftconvolve(v**2,np.ones(len(q)),mode='valid')
    n=np.where(le>0.05*(q**2).sum(),c/np.sqrt(le.clip(1e-15)*(q**2).sum()),0)
    i=int(np.argmax(n)); return a+i, float(n[i])
def db(x): return 20*np.log10(max(x,1e-12))
out={}
APPROX={1:0.0,2:43.0,3:135.7333,4:118.5915,5:53.22,6:68.22}
for u in [int(a) for a in sys.argv[1:]] or range(1,7):
    s=rd(SC[u]); N=len(s); W=SR//2; rows=[]
    for k in range(0,N-W+1,W):
        seg=s[k:k+W]
        r=np.sqrt((seg**2).mean())
        if r<1e-5: rows.append((k/SR,None,None,db(r),None,None)); continue
        ap=k+int(APPROX[u]*SR)
        if ap+W>len(SRC) or ap<0: off,cc=locate(seg)
        else: off,cc=locate(seg, approx=ap, rng=SR)
        ref=SRC[off:off+W]
        g=float((seg*ref).sum()/max((ref**2).sum(),1e-18))
        res=np.sqrt(((seg-g*ref)**2).mean())
        rows.append((k/SR,(off-k)/SR,round(cc,5),round(db(r),1),round(g,5),round(db(res),1)))
    out[u]=rows
    print('UNIT',u,'len',N/SR)
    prev=None
    for t,o,cc,lv,g,rs in rows:
        key=(None if o is None else round(o,4))
        if key!=prev or (rs is not None and rs-lv>-40):
            print(f'  t={t:7.2f} srcoff={o} cc={cc} lvl={lv} gain={g} resid={rs} (rel {None if rs is None else round(rs-lv,1)})')
        prev=key
json.dump(out,open(P+'clean-music/align_windows.json','w'))
