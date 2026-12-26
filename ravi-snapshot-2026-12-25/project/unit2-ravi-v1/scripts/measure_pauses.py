"""Speech edges of Unit 2 voice takes (RMS gate -45 dB below take peak, 10 ms) -> gaps between takes."""
import json, numpy as np, soundfile as sf
S='../unit1-final/work/snd/02/'
st=json.load(open('../work/cut13/opening/sound/u2-strips.json'))['strips']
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
json.dump(rows,open('logs/pauses_cut13.json','w'),indent=1)
