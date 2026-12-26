import numpy as np, soundfile as sf, json
R=48000
A='work/cut15/Audio/'; mixf=[f'{A}Mix-{i:02}.flac' for i in range(1,14)]
groups={1:[0],2:[1,2],3:[3,4,5],4:[6,7],5:[8,9,10],6:[11,12]}
S={1:'unit1-final/work/snd/01/score.wav'}
for u in range(2,7): S[u]=f'unit1-final/work/snd/0{u}/u{u}-score.wav'
out={}
for u,g in groups.items():
    m=np.concatenate([sf.read(mixf[i],dtype='float64')[0] for i in g])
    s,_=sf.read(S[u],dtype='float64'); s=s if s.ndim==2 else s[:,None].repeat(2,1)
    n=min(len(m),len(s)); w=R//4; G=[]
    for i in range(0,n-w,w):
        x=s[i:i+w].ravel(); y=m[i:i+w].ravel()
        if x@x<1e-6*w: continue
        gg=x@y/(x@x); r=y-gg*x
        if r@r < 1e-4*(y@y): G.append(gg)
    G=np.array(G); k=float(np.median(G)) if len(G) else None
    res=m[:n]-k*s[:n] if k else None
    vf=None
    if k:
        # residual energy in windows used
        pass
    out[u]=dict(k=k,nwin=len(G),spread=float(G.std()) if len(G) else None)
    print(u,out[u])
json.dump(out,open('cut16-build/logs/gainfit.json','w'),indent=1)
