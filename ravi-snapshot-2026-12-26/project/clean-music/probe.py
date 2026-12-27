import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
P='/home/hatch/workspace/projects/section-zero-blender/'
SR=48000
def rd(p):
    sr,x=wavfile.read(p); x=x.astype('float64')/(2**31 if x.dtype==np.int32 else (2**15 if x.dtype==np.int16 else 1))
    return x if x.ndim==2 else np.stack([x,x],1)
srcs={'score':rd(P+'clean-music/src/workshop-score.f32.wav').mean(1),'under':rd(P+'clean-music/src/workshop-underscore.f32.wav').mean(1)}
u3=rd(P+'unit1-final/work/snd/03/u3-score.wav').mean(1)
for t in [104,108,112,116,120,124]:
    q=u3[t*SR:(t+1)*SR]
    for k,v in srcs.items():
        c=fftconvolve(v,q[::-1],mode='valid'); le=fftconvolve(v**2,np.ones(len(q)),mode='valid')
        n=np.where(le>0.02*(q**2).sum(),c/np.sqrt(le.clip(1e-15)*(q**2).sum()),0); i=int(np.argmax(n))
        print(t,k,round(float(n[i]),4),'src_t',round(i/SR,4),'off',round(i/SR-t,4))
