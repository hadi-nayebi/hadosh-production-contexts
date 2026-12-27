"""Locate unit scores inside candidate source tracks by cross-correlation (mono, decimated then refined)."""
import numpy as np, sys, json
from scipy.io import wavfile
from scipy.signal import fftconvolve, decimate
P='/home/hatch/workspace/projects/section-zero-blender/'
SC={u:P+f'unit1-final/work/snd/0{u}/'+('score.wav' if u==1 else f'u{u}-score.wav') for u in range(1,7)}
SRC={k:P+'clean-music/src/'+k for k in ['workshop-score.f32.wav','workshop-underscore.f32.wav','score.f32.wav']}
for k in ['claude-3d-v2-score-mix.wav','music-r3.wav','U4-score-ending-t01-mix.wav']: SRC[k]=P+'work/music-src/'+k
def mono(p):
    sr,x=wavfile.read(p)
    if x.dtype.kind=='i': x=x.astype('float32')/ (2**31 if x.dtype==np.int32 else 2**15)
    x=np.asarray(x,dtype='float32')
    if x.ndim>1: x=x.mean(1)
    if sr!=48000:
        from scipy.signal import resample_poly; x=resample_poly(x,48000,sr).astype('float32')
    return x
srcs={k:mono(v) for k,v in SRC.items()}
D=8
sd={k:decimate(v,D,ftype='fir').astype('float32') for k,v in srcs.items()}
out={}
units=[int(a) for a in sys.argv[1:]] or [3,4]
for u in units:
    s=mono(SC[u]); res=[]
    for t0 in [5,20,40,60,80,100,120]:
        if (t0+4)*48000>len(s): continue
        seg=s[t0*48000:(t0+4)*48000]
        if np.sqrt((seg**2).mean())<1e-4: continue
        q=decimate(seg,D,ftype='fir').astype('float32')
        for k,v in sd.items():
            if len(v)<len(q): continue
            c=fftconvolve(v,q[::-1],mode='valid')
            # normalised
            e=np.sqrt(fftconvolve(v**2,np.ones(len(q),'float32'),mode='valid').clip(1e-12)*(q**2).sum())
            le=fftconvolve(v**2,np.ones(len(q),'float32'),mode='valid')
            n=np.where(le>0.05*(q**2).sum(),c/e,0); i=int(np.argmax(n))
            res.append((t0,k,round(float(n[i]),4),round(i*D/48000 - t0,4)))
    out[u]=res
    for r in sorted(res,key=lambda r:-r[2])[:12]: print(u,r)
