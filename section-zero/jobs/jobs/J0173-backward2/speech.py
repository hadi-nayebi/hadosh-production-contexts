import json,glob,wave,numpy as np,os,sys
os.chdir(os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/system/scenes'))
root=json.load(open('section-zero-b001-035.final.json'))
assets={}
def ga(a):
    if isinstance(a,dict):
        for k,v in a.items():
            if isinstance(v,dict) and 'src' in v: assets[k]=v
    elif isinstance(a,list):
        for v in a:
            if isinstance(v,dict) and 'id' in v and 'src' in v: assets[v['id']]=v
ga(root.get('assets'))
clips=[]
for f in sorted(glob.glob('section-zero/*.json')):
    d=json.load(open(f)); ga(d.get('assets'))
    for k,v in (d.get('audio_runs') or {}).items():
        for c in v if isinstance(v,list) else []:
            if isinstance(c,dict) and 'time' in c: clips.append((c,f))
def rd(p):
    w=wave.open(p); sr=w.getframerate(); n=w.getnframes(); sw=w.getsampwidth(); ch=w.getnchannels(); b=w.readframes(n)
    if sw==3:
        a=np.frombuffer(b,np.uint8).reshape(-1,3); x=(a[:,0].astype(np.int32)|(a[:,1].astype(np.int32)<<8)|(a[:,2].astype(np.int32)<<16)); x=np.where(x>=1<<23,x-(1<<24),x)/float(1<<23)
    elif sw==2: x=np.frombuffer(b,np.int16)/32768.
    else: x=np.frombuffer(b,np.int32)/2**31
    return x.reshape(-1,ch).mean(1),sr
out=[]
lo,hi=float(sys.argv[1]),float(sys.argv[2])
for c,f in clips:
    t0,t1=c['time']
    if not (lo<=t0<=hi): continue
    a=assets.get(c.get('asset'))
    if not a or not str(a['src']).endswith('.wav'):
        if 'voice' in str(c.get('id')): print('skip',c.get('id'),a and a['src']); 
        continue
    x,sr=rd(a['src']); ss=c.get('sourceStart',0) or 0
    hop=int(sr*0.01); e=np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0,len(x)-hop,hop)])
    db=20*np.log10(e+1e-9); act=np.where(db>db.max()-35)[0]
    if not len(act): continue
    s=act[0]/100-ss; en=act[-1]/100-ss
    out.append((t0+s,t0+min(en,t1-t0),c.get('id'),t0,t1))
out.sort()
prev=None
for s,e,i,t0,t1 in out:
    g='' if prev is None else f"gap {s-prev[1]:+.2f}"
    print(f"{i:20s} clip {t0:8.3f}-{t1:8.3f} speech {s:8.3f}-{e:8.3f} {g}")
    prev=(s,e)
