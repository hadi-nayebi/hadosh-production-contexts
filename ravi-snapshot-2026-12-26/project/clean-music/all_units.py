import numpy as np, json, sys
sys.argv=[sys.argv[0]]; exec(open('envelope_fit.py').read().split("out={}")[0])
OFF={1:0.0,2:43.0,5:53.22,6:68.22}
res={}
for u,o in OFF.items():
    p=P+f'unit1-final/work/snd/0{u}/'+('score.wav' if u==1 else f'u{u}-score.wav')
    s=rd(p); N=len(s)
    # refine integer offset +-50 samples
    oi=int(round(o*SR)); best=None
    seg=s[SR*5:SR*15].mean(1)
    for d in range(-60,61):
        r=SRC[SR*5+oi+d:SR*15+oi+d].mean(1); c=(seg*r).sum()/np.sqrt((seg**2).sum()*(r**2).sum())
        if best is None or c>best[0]: best=(c,d)
    oi+=best[1]
    if oi+N>len(SRC): res[u]={'error':'runs past end of recording'}; continue
    r=SRC[oi:oi+N]; g=fit_env(s,r,np.ones(N,bool)); e=s-g[:,None]*r
    # per-second null to detect jumps
    per=[db(rms(e[i:i+SR])) for i in range(0,N-SR+1,SR)]
    res[u]={'offset_samples':oi,'offset_s':oi/SR,'length_s':N/SR,'recording_end_s':(oi+N)/SR,'null_dB':db(rms(e)),'worst_1s_null_dB':max(per),'level_dB':db(rms(s))}
    print(u,res[u])
json.dump(res,open('all_units_fit.json','w'),indent=1)
