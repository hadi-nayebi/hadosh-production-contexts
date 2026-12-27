"""Speech edges of Unit 3 voice takes (RMS gate -45 dB below take peak, 10 ms) -> gaps between takes. Read-only."""
import json, numpy as np, wave
class sf:
    @staticmethod
    def read(p):
        w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); sw=w.getsampwidth(); raw=w.readframes(n)
        if sw==3:
            b=np.frombuffer(raw,np.uint8).reshape(-1,3); y=(b[:,0].astype(np.int32)|(b[:,1].astype(np.int32)<<8)|(b[:,2].astype(np.int32)<<16)); y=np.where(y>=1<<23,y-(1<<24),y).astype(float)
        else: y=np.frombuffer(raw,{2:np.int16,4:np.int32}[sw]).astype(float)
        return y.reshape(-1,ch), w.getframerate()
S='../unit1-final/work/snd/03/'
st=json.load(open('../work/cut15/opening/sound/u3-strips.json'))['strips']
rows=[]
for r in st:
    y,sr=sf.read(S+r['id']+'.wav'); y=y if y.ndim==1 else y.mean(1)
    w=int(sr*.01); n=len(y)//w; e=np.sqrt((y[:n*w].reshape(n,w)**2).mean(1)+1e-12); db=20*np.log10(e/e.max())
    on=np.nonzero(db>-45)[0]; a,b=on[0]*w,(on[-1]+1)*w
    t0=(r['start']-1)/30
    rows.append(dict(id=r['id'],start=r['start'],end=r['end'],speech_on=round(t0+a/sr,3),speech_off=round(t0+b/sr,3),dur=round(len(y)/sr,3)))
for i in range(len(rows)-1):
    rows[i]['gap_after']=round(rows[i+1]['speech_on']-rows[i]['speech_off'],3)
for r in rows: print(r)
json.dump(rows,open('logs/pauses_u3.json','w'),indent=1)
