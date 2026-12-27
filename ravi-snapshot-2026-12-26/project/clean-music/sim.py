"""J9: find musically best restart in-points by measured similarity (chroma + onset/beat phase) of the recording."""
import numpy as np, soundfile as sf, json
from scipy.signal import stft
from scipy.signal import resample_poly
x,R0=sf.read('src/workshop-score.f32.wav',dtype='float32'); m=resample_poly(x.mean(1),1,4).astype('float32'); del x
R=R0//4; HOP=120  # 10 ms
f,t,Z=stft(m,R,nperseg=1024,noverlap=1024-HOP,boundary=None,padded=False)
S=np.abs(Z).astype('float32'); del Z
# chroma
fr=f[1:]; midi=69+12*np.log2(fr/440.0); pc=np.mod(np.round(midi),12).astype(int)
sel=(fr>60)&(fr<5000)
C=np.zeros((12,S.shape[1]))
for k in range(12): C[k]=S[1:][sel&(pc==k)].sum(0)
C/=np.linalg.norm(C,axis=0,keepdims=True)+1e-9
# onset envelope (spectral flux)
L=np.log1p(100*S); flux=np.maximum(np.diff(L,axis=1),0).sum(0); flux=np.concatenate([[0],flux])
flux=(flux-flux.mean())/flux.std()
def tidx(s): return int(round(s*R/HOP))
W=tidx(3.0)  # +-3 s window
def score(q,p):
    a,b=tidx(q),tidx(p)
    if a-W<0 or b-W<0 or a+W>=C.shape[1] or b+W>=C.shape[1]: return None
    cs=(C[:,a-W:a+W]*C[:,b-W:b+W]).sum(0).mean()
    fo=np.corrcoef(flux[a-W:a+W],flux[b-W:b+W])[0,1]
    return cs,fo
def best(q,lo,hi,step=0.01):
    res=[]
    for p in np.arange(lo,hi,step):
        s=score(q,p)
        if s: res.append((0.5*s[0]+0.5*s[1],s[0],s[1],round(p,3)))
    res.sort(reverse=True); return res
out={}
import sys
cases=json.loads(sys.argv[1])
for name,(q,lo,hi) in cases.items():
    r=best(q,lo,hi); out[name]=dict(q=q,top=[dict(p=p,score=round(s,3),chroma=round(c,3),onset=round(o,3)) for s,c,o,p in r[:8]])
    # also report the self-score baseline: how similar music is to itself 1 bar later
    print(name,'q',q,'top',out[name]['top'][:5])
json.dump(out,open('logs/sim_'+sys.argv[2]+'.json','w'),indent=1)
