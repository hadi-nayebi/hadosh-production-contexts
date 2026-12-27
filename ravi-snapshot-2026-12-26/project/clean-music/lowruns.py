import numpy as np, soundfile as sf, sys, json
R=48000
def runs(b,thr=-55):
    lv=[20*np.log10(np.sqrt((b[i:i+R//2]**2).mean())+1e-12) for i in range(0,len(b)-R//2+1,R//2)]
    out=[];s=None
    for i,x in enumerate(lv+[0]):
        if x<thr and s is None: s=i
        if x>=thr and s is not None:
            if i-s>=2: out.append((s*0.5,(i-s)*0.5,round(min(lv[s:i]),1)))
            s=None
    return out,round(min(lv),1)
for u in sys.argv[1:]:
    b=sf.read(f'units/u{u}-clean-bed.wav',dtype='float64')[0]; print(u,runs(b))
