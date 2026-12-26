import numpy as np, soundfile as sf, json, sys
sys.path.insert(0,'cut16-build/scripts')
from rebuild_check import voice_track, groups, mixf
R=48000; W=R//4; out={}
for u,g in groups.items():
    m=np.concatenate([sf.read(mixf[i],dtype='float64')[0] for i in g]); n=len(m)
    s,_=sf.read(f'unit1-final/work/snd/0{u}/u{u}-score.wav',dtype='float64'); s=s[:n] if s.ndim==2 else s[:n,None].repeat(2,1)
    v=voice_track(u,n); G=[];Q=[]
    for i in range(0,n-W,W):
        if np.abs(v[i:i+W]).max()>0: continue
        a=s[i:i+W].ravel(); b=m[i:i+W].ravel()
        if a@a<1e-8: continue
        gg=a@b/(a@a); G.append(gg); Q.append(float((b-gg*a)@(b-gg*a)/(b@b)))
    G=np.array(G);Q=np.array(Q)
    out[u]=dict(nwin=len(G),g_med=float(np.median(G)),g_p10=float(np.percentile(G,10)),g_p90=float(np.percentile(G,90)),resid_ratio_med=float(np.median(Q)))
    print(u,out[u])
json.dump(out,open('cut16-build/logs/music_gain.json','w'),indent=1)
