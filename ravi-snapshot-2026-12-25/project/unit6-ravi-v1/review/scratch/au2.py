import numpy as np
from scipy.io import wavfile
P='/home/hatch/workspace/projects/section-zero-blender/'
L=lambda f: wavfile.read(f,mmap=True)[1]
rec=L(P+'clean-music/src/workshop-score.f32.wav'); bed=L('bed6.wav').astype(np.float64); N=len(bed)
r=rec[7785864:7785864+N].astype(np.float64)
env=np.load(P+'clean-music/units/u6-envelope.npy'); print('env shape',env.shape,env.dtype)
e=env if env.ndim==1 else env[:,0]
e=e[:N]
pred=r*e[:,None]
print('max err vs rec*env', np.abs(bed-pred).max(), 'LSB24=',1/2**23)
ed=20*np.log10(np.maximum(e,1e-12))
print('env max step per sample dB (excluding last 4s):', np.abs(np.diff(ed[:N-4*48000])).max())
# time series: env dB per 0.5s
print([ (round(i/48000,1),round(ed[i],2)) for i in range(0,N,24000)])
g=np.load('gain.npy'); 
cs=[]
for s in range(int(N/48000)):
    a=bed[s*48000:(s+1)*48000,0]; b=r[s*48000:(s+1)*48000,0]*e[s*48000:(s+1)*48000]
    a2=r[s*48000:(s+1)*48000,0]
    cs.append((s,round(float(np.corrcoef(a,a2)[0,1]),3),round(float(np.corrcoef(a,b)[0,1]),6)))
print('per-sec corr (raw rec, rec*env):',[c for c in cs if c[1]<0.97])
print('min corr vs rec*env',min(c[2] for c in cs))
