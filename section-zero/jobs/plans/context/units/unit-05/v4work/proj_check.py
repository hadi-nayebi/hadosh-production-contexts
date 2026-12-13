import json, numpy as np, sys
D=json.load(open('data_u05_v4.json')); sc=D['scale']
def vec(w): return np.array([w['size'],w['history'],w['speed']])*sc
def project(eye,target,lens,pts,up=(0,0,1)):
    e=np.array(eye,float); f=np.array(target,float)-e; f/=np.linalg.norm(f)
    u=np.array(up,float); x=np.cross(f,u); x/=np.linalg.norm(x); y=np.cross(x,f)
    out=[]
    for p in pts:
        v=np.array(p)-e; z=v@f; out.append((round(0.5+(v@x)/z*lens/36,2), round(0.5+(v@y)/z*lens/36*16/9,2)))
    return out
def straight(T0=(0,0,0),D_=30,R=1.6):
    T0=np.array(T0); F=T0-np.array([1,0,0])*D_
    tips=[T0+vec(w)/np.linalg.norm(vec(w))*R*np.linalg.norm(vec(w))/sc for w in D['words']]
    return F,tips
F,tips=straight()
for name,eye,tgt,lens in json.loads(sys.argv[1]):
    pr=project(eye,tgt,lens,[F]+tips); xs=[p[0] for p in pr[1:]]; ys=[p[1] for p in pr[1:]]
    print(name,'F',pr[0],'tips x',min(xs),max(xs),'y',min(ys),max(ys))

def fit(direction, lens, pts, margin=0.08, up=(0,0,1), offset=(0,0)):
    d=np.array(direction,float); d/=np.linalg.norm(d); P=np.array(pts); c=(P.min(0)+P.max(0))/2
    for dist in np.arange(1,200,0.25):
        eye=c-d*dist; pr=project(eye,c,lens,pts,up)
        if all(margin<=p[0]<=1-margin and margin<=p[1]<=1-margin for p in pr): return [round(v,3) for v in eye],[round(v,3) for v in c]
