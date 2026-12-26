"""Music level every 0.5 s across Unit 5 (Cut 16 film) and both joins; SFX transient scan of u5-score.wav. Read-only."""
import sys, json, wave, numpy as np
sys.path.insert(0, '../kit'); sys.path.insert(0, '..')
from kit import qa
W='../cut16-build/work/'
def riff(p):
    import struct
    f=open(p,'rb'); f.read(12); fmt=None
    while True:
        h=f.read(8)
        if len(h)<8: break
        cid,sz=struct.unpack('<4sI',h)
        if cid==b'fmt ': d=f.read(sz); tag,ch,sr,_,_,bits=struct.unpack('<HHIIHH',d[:16]); fmt=(tag,ch,sr,bits)
        elif cid==b'data': return fmt,f.tell(),sz
        else: f.seek(sz+(sz&1),1)
def rd(p, t0, t1):
    fmt,off,sz=riff(p); tag,ch,sr,bits=fmt
    if tag==3 or (tag==0xFFFE and bits==32):
        dt=np.float32 if bits==32 else np.float64
        mm=np.memmap(p,dtype=dt,mode='r',offset=off,shape=(sz//(bits//8)//ch,ch))
        a=max(0,int(t0*sr)); b=min(len(mm),a+int((t1-t0)*sr)); return np.asarray(mm[a:b],float).mean(1), sr
    try:
        import soundfile as sf
        info=sf.info(p); sr=info.samplerate; a=max(0,int(t0*sr)); y,_=sf.read(p,start=a,stop=a+int((t1-t0)*sr),dtype='float64',always_2d=True); return y.mean(1), sr
    except ImportError: pass
    w=wave.open(p); sr=w.getframerate(); ch=w.getnchannels(); sw=w.getsampwidth()
    a=max(0,int(t0*sr)); w.setpos(a); raw=w.readframes(int((t1-t0)*sr))
    dt={2:np.int16,4:np.int32}.get(sw)
    if sw==3:
        b=np.frombuffer(raw,np.uint8).reshape(-1,3); y=(b[:,0].astype(np.int32)|(b[:,1].astype(np.int32)<<8)|(b[:,2].astype(np.int32)<<16)); y=np.where(y>=1<<23,y-(1<<24),y)/float(1<<23)
    elif sw==4 and w.getcomptype()=='NONE':
        y=np.frombuffer(raw,np.int32)/2**31
    else: y=np.frombuffer(raw,dt)/32768.
    return y.reshape(-1,ch).mean(1), sr
U5S=10157/30; U6S=13232/30
out={}
for name,j in (('4to5',U5S),('5to6',U6S)):
    bed,sr=rd(W+'film-bed.wav',j-6,j+6); voice,_=rd(W+'film-voice.wav',j-6,j+6)
    try: r=qa.join_music(bed,voice,sr,6.0)
    except Exception as e: r=repr(e)
    out[name]=r
# 0.5 s table across whole unit, +-6 s
bed,sr=rd(W+'film-bed.wav',U5S-6,U6S+6); voice,_=rd(W+'film-voice.wav',U5S-6,U6S+6)
step=int(sr*.5); n=len(bed)//step
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
tab=[]
for i in range(n):
    t=U5S-6+i*.5; b=bed[i*step:(i+1)*step]; v=voice[i*step:(i+1)*step]
    tab.append([round(t,2), round(t-U5S,2), round(db(b),1), round(db(v),1)])
low=[r for r in tab if r[2]<-55]
out['table_rows']=len(tab); out['below55']=low
# runs of low under voice
json.dump(dict(out=out,table=tab),open('logs/music_u5.json','w'),indent=0, default=str)
print(json.dumps(out,default=str)[:3000])
# SFX scan on u5-score
w=wave.open('../unit1-final/work/snd/05/u5-score.wav'); sr=w.getframerate(); n=w.getnframes(); print('u5-score', n/sr, 's', sr, w.getnchannels(), w.getsampwidth())
y,_=rd('../unit1-final/work/snd/05/u5-score.wav',0,n/sr)
# high-pass energy per frame (1/30 s)
d=np.diff(y); f=int(sr/30); m=len(d)//f; e=20*np.log10(np.sqrt((d[:m*f].reshape(m,f)**2).mean(1))+1e-9)
med=np.median(e); peaks=[(i+1, round(e[i]-med,1)) for i in range(m) if e[i]-med>20]
print('hf median', round(med,1), 'frames >20 dB above median:', peaks[:30])
