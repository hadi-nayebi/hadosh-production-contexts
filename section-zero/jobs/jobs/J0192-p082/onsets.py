import numpy as np, wave, json
W='/home/hatch/workspace/section-zero/polish/pipeline/wt/system/scenes/assets/audio/voice/placeholder-ravi/'
def load(b):
    w=wave.open(W+f'{b}_voice.wav'); sr=w.getframerate(); n=w.getnframes(); raw=w.readframes(n)
    a=np.frombuffer(raw,np.uint8).reshape(-1,3); x=(a[:,0].astype(np.int32)|(a[:,1].astype(np.int32)<<8)|(a[:,2].astype(np.int32)<<16)); x=np.where(x>=2**23,x-2**24,x)/2**23
    return x,sr
words=json.load(open('words.json'))
want={'B093':['vessel','job,','store','water.','Same','container.','describing'],'B094':['calculator','Change','in,','direction','comes','out','changes.'],
 'B094a':['Back','ball,','give','every','length','bursts','open.'],'B094b':['Some','hold','categories','finer','inside','tips','lead','others.'],
 'B094c':['deeper','category,','more','directions','there'],'B094d':['sketch.','Each','category','own','starting','real','model','uses','one.']}
out={}
for b,ws in want.items():
    x,sr=load(b); hop=int(sr*0.005)
    e=np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0,len(x)-hop,hop)]); db=20*np.log10(e+1e-6)
    sm=np.convolve(db,np.ones(3)/3,'same'); d=np.diff(sm)
    for wd in ws:
        cand=[s for (t,s,e2) in words[b] if t==wd]
        if not cand: print('MISSING',b,wd); continue
        st=cand[0]
        i0=max(0,int((st-0.10)/0.005)); i1=int((st+0.10)/0.005)
        k=i0+int(np.argmax(d[i0:i1])); out[f'{b}:{wd.strip(".,").lower()}']=round(k*0.005,3)
print(json.dumps(out))
json.dump(out,open('onsets.json','w'),indent=1)
