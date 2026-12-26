import numpy as np, soundfile as sf, json, os
R=48000; SPF=1600
A='work/cut15/Audio/'; mixf=[f'{A}Mix-{i:02}.flac' for i in range(1,14)]
groups={3:[3,4,5],4:[6,7],5:[8,9,10],6:[11,12]}
def voice_track(u,n):
    d=json.load(open(f'unit1-final/work/snd/0{u}/strips.json')); v=np.zeros(n)
    for x in d:
        if x['ch']!=2: continue
        t,r=sf.read(f'unit1-final/work/snd/0{u}/'+os.path.basename(x['file']),dtype='float64'); t=t if t.ndim==1 else t.mean(1)
        a=(x['start']-1)*SPF; t=t[:n-a]; v[a:a+len(t)]+=t
    return v
if __name__=="__main__":
    res={}
    for u,g in groups.items():
        m=np.concatenate([sf.read(mixf[i],dtype='float64')[0] for i in g]); n=len(m)
        s,_=sf.read(f'unit1-final/work/snd/0{u}/u{u}-score.wav',dtype='float64'); s=s if s.ndim==2 else s[:,None].repeat(2,1)
        v=voice_track(u,n)
        est=s[:n]+v[:,None]
        # fit global gain
        k=float((est.ravel()@m.ravel())/(est.ravel()@est.ravel()))
        e=m-k*est; err=float(np.abs(e).max()); rms=20*np.log10(np.sqrt(np.mean(e**2))+1e-12)
        # voice only fit with separate gains
        X=np.stack([s[:n].ravel(),np.repeat(v,2)],1); c,*_=np.linalg.lstsq(X,m.ravel(),rcond=None)
        e2=m.ravel()-X@c
        res[u]=dict(k=k,maxerr=err,rms_db=rms,sep_gains=c.tolist(),sep_maxerr=float(np.abs(e2).max()))
        print(u,res[u])
    json.dump(res,open('cut16-build/logs/rebuild_check.json','w'),indent=1)
