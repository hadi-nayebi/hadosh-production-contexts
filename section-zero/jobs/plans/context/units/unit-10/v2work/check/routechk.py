"""projected-route V check for Unit 10 v2 (turning angle over +-6 samples of the projected G->ideas->inventions->boat route)"""
import numpy as np, json, sys
src=open('shots_u10_v2.py').read().split('S = [')[0]; exec(src)
k0,k1=D['k0'],D['k1']
def stem(n):
    par=D['nodes'][n]['parent']; gp=D['nodes'][par]['parent']; P0,P1=nd[par],nd[n]
    if not gp: return [P0+(P1-P0)*t for t in np.linspace(0,1,20)]
    a=(P0-nd[gp]); a/=np.linalg.norm(a); d=P1-P0; R=np.linalg.norm(d); d/=R
    return [hermite(P0,a*k0*R,P1,d*k1*R,t) for t in np.linspace(0,1,40)]
route=stem('ideas')+stem('inventions')+[curve('boat',t) for t in np.linspace(0,1,40)]
def proj(eye,target,lens,p):
    f=target-eye; f/=np.linalg.norm(f); u=np.array([0,0,1.]); x=np.cross(f,u); x/=np.linalg.norm(x); y=np.cross(x,f)
    v=p-eye; z=v@f; return np.array([0.5+(v@x)/z*lens/36, 0.5+(v@y)/z*lens/36*16/9]), z
def sharp(eye,target,lens):
    pts=[]
    for p in route:
        q,z=proj(np.array(eye),np.array(target),lens,p)
        if z>0.05 and -0.2<q[0]<1.2 and -0.2<q[1]<1.2: pts.append(q*[1920,1080])
    worst=0
    for i in range(len(pts)):
        a=pts[i]-pts[max(0,i-6)]; b=pts[min(len(pts)-1,i+6)]-pts[i]
        if np.linalg.norm(a)<3 or np.linalg.norm(b)<3: continue
        worst=max(worst,np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1))))
    return round(worst,1), len(pts)
S=json.load(open('shots_u10_v2.json'))
if __name__=='__main__' and len(sys.argv)==1:
    for s in S:
        if s['panel'] in (6,7,11,15,16,17,18,23): print(s['panel'], sharp(s['eye'],s['target'],s.get('lens',35)))
