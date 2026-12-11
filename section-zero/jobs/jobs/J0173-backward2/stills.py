# JSON-first still detector: frames where no visible node's x/y/scale/angle/opacity/draw/reveal changes.
import sys,os,json
WT=os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt')
sys.path.insert(0,WT+'/tools'); sys.path.insert(0,WT+'/system/capture')
import scene_motion as sm, scene_include
spec=scene_include.load(WT+'/system/scenes/section-zero-b001-035.final.json')
sc=sm.Scene(spec); fps=sc.fps
wins=[(float(a),float(b)) for a,b in (w.split('-') for w in sys.argv[1:])]
CH=sm.MOTION+['opacity','draw','revealRight','revealLeft','pathProgress','blur']
TH={'x':0.25,'y':0.25,'opacity':0.004,'draw':0.003,'scale':0.0015,'angle':0.05}
for t0,t1 in wins:
    f0,f1=int(t0*fps),int(t1*fps); n=f1-f0+1
    moving=[0]*n; who=[set() for _ in range(n)]
    for path,node,tr,ckp,cks,vis in sc.nodes():
        keys=[k for k in CH if isinstance(tr.get(k),list) and len(tr[k])>=2]
        if not keys: continue
        fr=[f for f in vis if f0<=f<=f1]
        if not fr: continue
        ts=[sm.local_time(cks,f/fps) for f in fr]
        for k in keys:
            v=[sm.sample(tr[k],t,0) for t in ts]
            th=TH.get(k,0.002)
            for i in range(1,len(v)):
                if abs(v[i]-v[i-1])>th and fr[i]==fr[i-1]+1:
                    moving[fr[i]-f0]=1; who[fr[i]-f0].add(path.split('/')[-1])
    # also any node entering/leaving visibility (time windows)
    runs=[];s=None
    for i,m in enumerate(moving+[1]):
        if not m and s is None: s=i
        if m and s is not None:
            if i-s>=int(2.0*fps): runs.append((s,i))
            s=None
    print(f'window {t0}-{t1}: still runs >=2.0 s')
    for a,b in runs:
        print(f'  {(f0+a)/fps:8.2f}-{(f0+b)/fps:8.2f}  {(b-a)/fps:5.2f} s {"<-- >3s" if (b-a)/fps>3 else ""}')
