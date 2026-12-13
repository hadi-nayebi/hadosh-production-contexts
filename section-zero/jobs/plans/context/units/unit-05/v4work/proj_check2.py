"""v6-fix camera fitting with the remapped straight geometry (size->+Y, history->+Z, speed->+X along axis)."""
import json, numpy as np, sys
def project(eye,target,lens,pts,up=(0,0,1)):
    e=np.array(eye,float); f=np.array(target,float)-e; f/=np.linalg.norm(f)
    u=np.array(up,float); x=np.cross(f,u); x/=np.linalg.norm(x); y=np.cross(x,f)
    out=[]
    for p in pts:
        v=np.array(p)-e; z=v@f; out.append((round(0.5+(v@x)/z*lens/36,3), round(0.5+(v@y)/z*lens/36*16/9,3)))
    return out
D=json.load(open('data_u05_v4.json')); sc=D['scale']
def rv(w): return np.array([w['speed'],w['size'],w['history']])*sc
def straight(D_=18,R=1.6):
    F=np.array([-D_,0,0.]); tips=[rv(w)*R/sc for w in D['words']]; return F,tips
def show(eye,tgt,lens,D_,up=(0,0,1)):
    F,tips=straight(D_); pr=project(eye,tgt,lens,[F]+tips,up); xs=[p[0] for p in pr[1:]]; ys=[p[1] for p in pr[1:]]
    return dict(F=pr[0],x=(min(xs),max(xs)),y=(min(ys),max(ys)))
def fit(direction,lens,pts,margin=0.1,up=(0,0,1),aim=None):
    d=np.array(direction,float); d/=np.linalg.norm(d); P=np.array(pts); c=(P.min(0)+P.max(0))/2 if aim is None else np.array(aim,float)
    for dist in np.arange(0.5,300,0.1):
        eye=c-d*dist; pr=project(eye,c,lens,pts,up)
        if all(margin<=p[0]<=1-margin and margin<=p[1]<=1-margin for p in pr): return [round(v,3) for v in eye],[round(v,3) for v in c]
