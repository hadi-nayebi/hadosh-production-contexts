"""Speech edges of Unit 6 voice takes + internal silences >=0.45 s (RMS gate -45 dB, 10 ms). Read-only."""
import json, numpy as np, wave
def read(p):
    w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); sw=w.getsampwidth(); raw=w.readframes(n)
    if sw==3:
        b=np.frombuffer(raw,np.uint8).reshape(-1,3); y=(b[:,0].astype(np.int32)|(b[:,1].astype(np.int32)<<8)|(b[:,2].astype(np.int32)<<16)); y=np.where(y>=1<<23,y-(1<<24),y).astype(float)
    else: y=np.frombuffer(raw,{2:np.int16,4:np.int32}[sw]).astype(float)
    return y.reshape(-1,ch), w.getframerate()
S='../unit1-final/work/snd/06/'
st=[s for s in json.load(open('../unit1-final/work/snd/06/strips.json')) if 'Voice' in s['name']]; [s.update(id=s['name'].split()[0],file=s['name'].split()[0]+'.wav') for s in st]
W=None
words=[(f,w) for f,w,c in json.load(open('logs/words_u6.json'))]
def lt(t): return '%d:%05.2f'%(t//60,t%60)
rows=[];internal=[]
for r in st:
    y,sr=read(S+r['file']); y=y if y.ndim==1 else y.mean(1)
    w=int(sr*.01); n=len(y)//w; e=np.sqrt((y[:n*w].reshape(n,w)**2).mean(1)+1e-12); db=20*np.log10(e/e.max())
    on=np.nonzero(db>-45)[0]; a,b=on[0]*w,(on[-1]+1)*w
    t0=(r['start']-1)/30
    # internal silences
    sp=db>-45; i=on[0]
    while i<on[-1]:
        if not sp[i]:
            j=i
            while j<on[-1] and not sp[j]: j+=1
            if (j-i)*0.01>=0.45:
                ts,te=t0+i*0.01,t0+j*0.01
                prev=[x for x in words if (x[0]-1)/30<=ts+0.05]; nxt=[x for x in words if (x[0]-1)/30>=te-0.15]
                internal.append(dict(take=r['id'],start=round(ts,2),end=round(te,2),dur=round(te-ts,2),local=lt(ts),after=prev[-1][1] if prev else '',before=nxt[0][1] if nxt else ''))
            i=j
        else: i+=1
    rows.append(dict(id=r['id'],start=r['start'],end=r['end'],speech_on=round(t0+a/sr,3),speech_off=round(t0+b/sr,3),dur=round(len(y)/sr,3)))
for i in range(len(rows)-1):
    rows[i]['gap_after']=round(rows[i+1]['speech_on']-rows[i]['speech_off'],3)
    last=[x for x in words if x[0]<=rows[i]['end']]; rows[i]['last_word']=last[-1][1] if last else ''
rows[-1]['tail']=round(2340/30-rows[-1]['speech_off'],3)
for r in rows: print(r)
for x in internal: print('INT',x)
json.dump(dict(takes=rows,internal=internal),open('logs/pauses_u6.json','w'),indent=1)
