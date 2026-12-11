import json,os,numpy as np,subprocess,sys
sys.path.insert(0,os.path.dirname(__file__))
from load import Cues
W=os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/system/scenes/')
S=json.load(open('/tmp/scene_resolved.json'));A=S['assets'];cues=Cues(S['cues'])
_c={}
def rd(src):
    if src not in _c:
        b=subprocess.run(['ffmpeg','-v','quiet','-i',W+src,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
        _c[src]=np.frombuffer(b,'<i2')/32768.
    return _c[src]
rows=[]
for a in S['audio']:
    aid=a['asset']
    if any(s in aid for s in ('shutter','score','sfx')): continue
    v=a.get('voices') or {}
    t0=cues.t(a['time'][0]); t1=cues.t(a['time'][1]); ss=a.get('sourceStart',0)
    res={}
    for mode,order in [('mixed',['hadi','ravi','previous']),('ravi',['ravi','hadi','previous'])]:
        pick=aid
        if v:
            for k in order:
                if v.get(k): pick=v[k];break
        src=A[pick]['src'] if isinstance(A[pick],dict) else A[pick]
        x=rd(src); sr=16000; x=x[int(ss*sr):int((ss+t1-t0)*sr)]
        n=160; e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same')); db=20*np.log10(e+1e-9); thr=db.max()-35
        idx=np.where(db>thr)[0]
        res[mode]=[t0+idx[0]/sr, t0+idx[-1]/sr, pick] if len(idx) else None
    rows.append((t0,a['id'],res))
rows.sort(key=lambda r:r[0])
json.dump(rows,open('/tmp/speech.json','w'))
for mode in ['mixed','ravi']:
    print('== mode',mode)
    prev=None
    for t0,i,res in rows:
        s=res[mode]
        if not s: print('  NO SPEECH',i); continue
        if prev:
            gap=s[0]-prev[1]
            if gap>1.2 or gap<0.15: print(f"  gap {gap:5.2f}s  {prev[2]} -> {i}  {prev[1]:.2f}-{s[0]:.2f}")
        prev=(s[0],s[1],i)
