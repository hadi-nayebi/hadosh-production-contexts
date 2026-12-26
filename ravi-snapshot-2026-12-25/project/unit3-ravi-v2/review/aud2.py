import numpy as np, json
from scipy.io import wavfile
R='/home/hatch/workspace/projects/section-zero-blender/'
def L(p):
    sr,x=wavfile.read(p); x=np.asarray(x)
    x=(x/2147483648.0).astype(np.float32) if x.dtype==np.int32 else x.astype(np.float32)
    return sr,x.mean(1) if x.ndim==2 else x
sr,m2=L(R+'unit3-ravi-v2/work/audio/u3-v2.wav');_,b2=L(R+'clean-music/units/u3-clean-bed.wav')
_,m1=L(R+'unit3-ravi-v1/work/audio/u3-v1.wav');_,b1=L(R+'unit3-ravi-v1/work/audio/u3-v1-music-bed.wav')
v=m1-b1; o={}
for t in [49.2751,86.9492,86.9562,86.9634]:
    i=int(t*sr); w=slice(i-3,i+4)
    o[str(t)]={'d2_mix2':float(np.abs(np.diff(m2[w],2)).max()),'d2_voice':float(np.abs(np.diff(v[w],2)).max()),'d2_bed2':float(np.abs(np.diff(b2[w],2)).max()),'d2_mix1':float(np.abs(np.diff(m1[w],2)).max()),'frame':round(t*30+1,1)}
n=sr//2;M=len(v)//n
lv=10*np.log10((v[:M*n].reshape(M,n)**2).mean(1)+1e-20);l2=10*np.log10((b2[:M*n].reshape(M,n)**2).mean(1)+1e-20);l1=10*np.log10((b1[:M*n].reshape(M,n)**2).mean(1)+1e-20)
low=[[i*0.5,round(float(lv[i]-l2[i]),1),round(float(lv[i]-l1[i]),1)] for i in range(M) if lv[i]>-40 and lv[i]-l2[i]<12]
o['v2_vmr_below_12dB_blocks']=low
json.dump(o,open('aud2.json','w'),indent=1);print(json.dumps(o))
