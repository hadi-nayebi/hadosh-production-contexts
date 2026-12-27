import numpy as np, soundfile as sf, json, glob
S={1:'unit1-final/work/snd/01/score.wav'}
for u in range(2,7): S[u]=f'unit1-final/work/snd/0{u}/u{u}-score.wav'
def db(x): return 20*np.log10(max(np.sqrt(np.mean(x**2)),1e-9))
out={}
for u,p in S.items():
    a,r=sf.read(p,dtype='float64'); a=a if a.ndim==1 else a.mean(1)
    L=len(a)/r; w=int(.5*r)
    env=[round(db(a[i:i+w]),1) for i in range(0,len(a)-w+1,w)]
    body=np.median(env)
    head=env[:12]; tail=env[-14:]
    out[u]=dict(len=round(L,3),median_db=float(body),head_0to6s=head,tail_last7s=tail)
    print(u,round(L,3),'median',body,'\n head',head,'\n tail',tail)
json.dump(out,open('cut16-build/logs/score_envelopes.json','w'),indent=1)
