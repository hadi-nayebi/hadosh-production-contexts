import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
P='/home/hatch/workspace/projects/section-zero-blender/'
SR=48000
def rd(p):
    sr,x=wavfile.read(p); assert sr==SR,p
    if x.dtype==np.int32: x=x/2**31
    elif x.dtype==np.int16: x=x/2**15
    x=np.asarray(x,'float64')
    return x if x.ndim==2 else np.stack([x,x],1)
def rd24(p):
    import wave
    w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); b=w.readframes(n)
    a=np.frombuffer(b,np.uint8).reshape(-1,3).astype(np.int32)
    v=(a[:,0]|(a[:,1]<<8)|(a[:,2]<<16)); v=np.where(v>=2**23,v-2**24,v)/2**23
    return v.reshape(-1,ch)
src=rd(P+'clean-music/src/workshop-score.f32.wav')
S={'sfx(0.87s,st,24b)':rd24(P+'clean-music/src/camera-shutter-sfx.wav'),'small(0.22s,mono)':rd(P+'clean-music/src/camera-shutter-small.wav')}
for u,sc,off,ts in [(3,'03/u3-score.wav',135.7333333333,2975.7/30),(4,'04/u4-score.wav',118.5914375,704/30)]:
    s=rd(P+'unit1-final/work/snd/'+sc)
    a=int((ts-0.6)*SR); b=int((ts+1.2)*SR); o=int(round(off*SR))
    seg=s[a:b]; ref=src[a+o:b+o]
    # local gain from pre-shutter 0.3 s
    pre=slice(0,int(0.35*SR)); g=(seg[pre]*ref[pre]).sum()/(ref[pre]**2).sum()
    r=seg-g*ref
    print('UNIT',u,'gain',round(g,5),'pre-resid dB',round(20*np.log10(np.sqrt((r[pre]**2).mean())+1e-15),1),'resid peak',round(np.abs(r).max(),4))
    for k,x in S.items():
        for ch in range(2):
            c=fftconvolve(r[:,ch],x[::-1,min(ch,x.shape[1]-1)],mode='full')
            i=int(np.argmax(np.abs(c))); lag=i-(len(x)-1)
            xs=x[:,min(ch,x.shape[1]-1)]
            seg2=r[max(lag,0):max(lag,0)+len(xs),ch]; xs2=xs[:len(seg2)]
            gg=(seg2*xs2).sum()/(xs2**2).sum(); e=seg2-gg*xs2
            print(f'  {k} ch{ch} onset {round((a+lag)/SR,5)}s gain {gg:.4f} fit-resid {20*np.log10(np.sqrt((e**2).mean())+1e-15):.1f} dB vs resid {20*np.log10(np.sqrt((seg2**2).mean())+1e-15):.1f} dB')
