"""J9: recover each unit score's volume envelope vs the clean recording (shutter removed exactly first), save knots."""
import numpy as np, json, sys
sys.argv=[sys.argv[0]]; exec(open('envelope_fit.py').read().split("out={}")[0])
SH={3:(99.06756,0.346),4:(23.33423,0.346)}
SEGS={3:[(0,103.4,135.7333333333),(104.6,None,-19.5752291667)],4:[(0,None,118.5914375)],
      5:[(0,None,53.22)],6:[(0,None,68.22)],2:[(0,None,43.0)]}
FIT=json.load(open('all_units_fit.json'))
rep={}
for u in [int(a) for a in __import__('os').environ['UNITS'].split()]:
    p=P+f'unit1-final/work/snd/0{u}/u{u}-score.wav'; s=rd(p); N=len(s)
    if u in SH:
        a=int(round(SH[u][0]*SR)); n=min(len(SFX),N-a); s=s.copy(); s[a:a+n]-=SH[u][1]*SFX[:n]
    G=np.full(N//K+2,np.nan); res=[]
    for t0,t1,off in SEGS[u]:
        if u in FIT: o=FIT[str(u)]['offset_samples']
        else: o=int(round(off*SR))
        a=int(t0*SR); b=N if t1 is None else int(t1*SR)
        g=fit_env(s[a:b],SRC[a+o:b+o],np.ones(b-a,bool))
        e=s[a:b]-g[:,None]*SRC[a+o:b+o]
        res.append(dict(t0=t0,t1=t1,off=o/SR,null_dB=db(rms(e)),level_dB=db(rms(s[a:b]))))
        ks=np.arange((a+K-1)//K,(b-1)//K+1); G[ks]=g[ks*K-a]
    # gap (Unit 3 old splice): linear between edges
    idx=np.arange(len(G)); ok=~np.isnan(G); G=np.interp(idx,idx[ok],G[ok])
    np.save(f'units/env_u{u}_knots.npy',G.astype('float64'))
    gd=20*np.log10(np.maximum(G,1e-9))
    rep[u]=dict(samples=N,K=K,segments=res,gain_dB_per_s=[round(float(np.median(gd[i:i+120])),1) for i in range(0,len(gd),120)])
    print(u,json.dumps(res)); print(' gain dB/s',rep[u]['gain_dB_per_s'])
json.dump(rep,open(f'logs/fit_units_{"".join(__import__("os").environ["UNITS"].split())}.json','w'),indent=1)
