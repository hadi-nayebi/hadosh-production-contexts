import soundfile as sf, numpy as np, librosa, json
P={1:'work/snd/01/score.wav',2:'work/snd/02/u2-score.wav',3:'work/snd/03/u3-score.wav',4:'work/snd/04/u4-score.wav',5:'work/snd/05/u5-score.wav',6:'work/snd/06/u6-score.wav'}
SR=11025; out={}
def db(a): return round(float(20*np.log10(np.sqrt((a**2).mean())+1e-12)),1)
units={}
for k,p in P.items():
    y,sr=sf.read(p); m=y.mean(1)
    units[k]=dict(raw=m,sr=sr,y=librosa.resample(m.astype(np.float32),orig_sr=sr,target_sr=SR))
    info=sf.info(p)
    tempo,b=librosa.beat.beat_track(y=units[k]['y'],sr=SR,units='time')
    units[k]['beats']=b
    out[k]=dict(seconds=round(len(m)/sr,3),subtype=info.subtype,tempo=float(tempo[0]),first_beat=round(float(b[0]),3),last_beat=round(float(b[-1]),3),
      head_db=[db(m[int(t*sr):int((t+.1)*sr)]) for t in (0,.1,.3,.6,1)], tail_db=[db(m[len(m)-int(t*sr):len(m)-int(t*sr)+int(.1*sr)]) for t in (1,.6,.3,.2,.1)])
B=60/136.0
print(json.dumps(out,indent=1))
# junction beat phase: gap between last beat of n and first beat of n+1 across cut
for k in range(1,6):
    gap=(out[k]['seconds']-out[k]['last_beat'])+out[k+1]['first_beat']
    print(f'junction {k}->{k+1}: beat gap {gap:.3f}s = {gap/B:.2f} beats (continuous grid would be an integer)')
# repeated-material search per unit: beat windows, normalized correlation
for k,u in units.items():
    y=u['y']; b=u['beats']; L=int(B*SR)*2  # 2-beat windows
    idx=[int(t*SR) for t in b if int(t*SR)+L<len(y)]
    W=np.stack([y[i:i+L] for i in idx]); W=W-W.mean(1,keepdims=True); n=np.linalg.norm(W,axis=1); ok=n>1e-4
    Wn=W/np.maximum(n[:,None],1e-9); C=Wn@Wn.T
    hits=[]
    for i in range(len(idx)):
        for j in range(i+2,len(idx)):
            if ok[i] and ok[j] and C[i,j]>0.97: hits.append((round(b[i],2),round(b[j],2),round(float(C[i,j]),4)))
    lags={}
    for a,c,v in hits: lags.setdefault(round(c-a,1),[]).append((a,c,v))
    print(f'unit {k}: {len(hits)} near-identical 2-beat pairs (corr>0.97); lag groups:',{l:len(v) for l,v in sorted(lags.items())})
    for l,v in sorted(lags.items()): print('   lag',l,'s examples',v[:4])
