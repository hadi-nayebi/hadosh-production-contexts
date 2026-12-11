"""JSON-first stills check (J0128): frames where NO node's keyed track value changes and no node enters/leaves.
Uses the generic scene_motion sampler (player rules). Usage: stills.py ROOT.json T0 T1 [max_still_s]"""
import sys,os
TOOLS=sys.argv[5] if len(sys.argv)>5 else os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/tools')
sys.path.insert(0,TOOLS); sys.path.insert(0,os.path.join(TOOLS,'..','system','capture'))
import scene_include, scene_motion as sm
spec=scene_include.load(sys.argv[1]); t0,t1=float(sys.argv[2]),float(sys.argv[3]); lim=float(sys.argv[4]) if len(sys.argv)>4 else 3.0
sc=sm.Scene(spec); fps=sc.fps; f0,f1=int(t0*fps),int(t1*fps)
change=[0]*(f1-f0+1); who=[set() for _ in change]
for path,n,tr,ckp,cks,vis in sc.nodes():
    vs=set(vis)
    for f in range(f0+1,f1+1):
        if (f in vs)!=(f-1 in vs): change[f-f0]+=1; who[f-f0].add(path+':span')
    fr=[f for f in range(f0,f1+1) if f in vs]
    if not fr: continue
    for k,v in tr.items():
        if not (isinstance(v,list) and len(v)>=2 and all(isinstance(x,list) and isinstance(x[1],(int,float)) for x in v)): continue
        thr=0.3 if k in('x','y') else 0.002
        prev=None
        for f in fr:
            val=sm.sample(v,sm.local_time(cks,f/fps),0)
            if prev is not None and abs(val-prev[1])>thr*(f-prev[0]) and f-prev[0]==1: change[f-f0]+=1; who[f-f0].add(path+':'+k)
            prev=(f,val)
run=None; worst=[]
for i,c in enumerate(change+[1]):
    if c==0 and run is None: run=i
    if c and run is not None:
        L=(i-run)/fps
        if L>=1.0: worst.append((L,(f0+run)/fps,(f0+i)/fps))
        run=None
worst.sort(reverse=True)
for L,a,b in worst[:12]: print(f'still {L:5.2f}s  {a:8.3f}-{b:8.3f}' + ('  OVER' if L>lim else ''))
print('max still',round(worst[0][0],2) if worst else 0,'s; over',lim,'s:',sum(1 for w in worst if w[0]>lim))
