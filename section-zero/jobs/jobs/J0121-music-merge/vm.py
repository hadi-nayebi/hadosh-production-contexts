import wave,numpy as np
def rd(p):
    w=wave.open(p);R=w.getframerate();return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)/32768,R
v,R=rd('voice48.wav'); m,_=rd('music48.wav'); W=int(0.4*R)
n=min(len(v),len(m))//W; v=v[:n*W].reshape(n,W); m=m[:n*W].reshape(n,W)
dv=10*np.log10((v**2).mean(1)+1e-12); dm=10*np.log10((m**2).mean(1)+1e-12)
sp=dv>-40
for name,sel in (('whole',slice(None)),('0-240',slice(0,600)),('240-end',slice(600,None))):
    r=(dv-dm)[sel][sp[sel]]
    print(f'{name}: speech windows {len(r)} voice-over-music median {np.median(r):.1f} dB p10 {np.percentile(r,10):.1f} ; <12 dB {np.mean(r<12)*100:.1f}%')
