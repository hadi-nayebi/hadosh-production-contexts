import numpy as np, soundfile as sf, json, os, sys
sys.path.insert(0,'cut16-build/scripts')
from rebuild_check import voice_track, groups, mixf
R=48000; W=480
out={}
for u,g in groups.items():
    m=np.concatenate([sf.read(mixf[i],dtype='float64')[0] for i in g]); n=len(m)
    s,_=sf.read(f'unit1-final/work/snd/0{u}/u{u}-score.wav',dtype='float64'); s=s[:n] if s.ndim==2 else s[:n,None].repeat(2,1)
    v=voice_track(u,n); y=m-v[:,None]*0.9975
    nw=n//W; d=np.ones(nw)
    for i in range(nw):
        a=s[i*W:(i+1)*W].ravel(); b=y[i*W:(i+1)*W].ravel()
        if a@a>1e-9: d[i]=a@b/(a@a)
    D=np.interp(np.arange(n),np.arange(nw)*W+W/2,d)
    e=y-D[:,None]*s
    out[u]=dict(d_min=float(d.min()),d_med=float(np.median(d)),d_max=float(d.max()),resid_rms_db=float(20*np.log10(np.sqrt(np.mean(e**2))+1e-12)),maxerr=float(np.abs(e).max()))
    print(u,out[u])
