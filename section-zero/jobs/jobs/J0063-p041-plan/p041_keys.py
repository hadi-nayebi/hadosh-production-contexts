import numpy as np, json, math
import tiltcam16b as T
P=np.array(json.load(open('poses.json'))['p']); PE=P[-1]
X=T.TRAY_S[::4]
def H_fit(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst):
        A+= [[-x,-y,-1,0,0,0,u*x,u*y,u],[0,0,0,-x,-y,-1,v*x,v*y,v]]
    _,_,V=np.linalg.svd(np.array(A));return V[-1].reshape(3,3)
def apply(H,p):
    q=np.c_[p,np.ones(len(p))]@H.T; return q[:,:2]/q[:,2:]
cache={}
def proj(p):
    if p not in cache: cache[p]=T.proj(T.K_of(p),X)
    return cache[p]
def err(pk,p):
    a=proj(pk);b=proj(p);H=H_fit(a,b);return np.abs(apply(H,a)-b).max()
# new smooth tilt: 128.0-129.733 scene, 30fps, ease in-out cubic (smoothstep-like)
fps=30; t0,t1=128.0,129.7333
ts=np.arange(math.ceil(t0*fps),math.floor(t1*fps)+1)/fps
def ez(u): u=np.clip(u,0,1); return u*u*u*(u*(6*u-15)+10)  # smootherstep
pf=PE*ez((ts-t0)/(t1-t0))
spd=[np.abs(proj(pf[i+1])-proj(pf[i])).max() for i in range(len(pf)-1)]
print('frames',len(pf),'peak tray px/frame %.2f'%max(spd))
for tol in [0.5,0.75,1.0]:
  have=set(range(12))  # tray stills done (grid idx)
  need=set()
  for p in pf:
    avail=sorted(have|need, key=lambda k:abs(P[k]-p))
    if err(P[avail[0]],p)<=tol: continue
    # choose nearest grid idx
    k=int(np.argmin(abs(P-p)))
    if err(P[k],p)>tol: print('  grid too coarse at p=%.3f err %.2f'%(p,err(P[k],p)))
    need.add(k)
  print('tol',tol,'new tray stills needed',len(need),sorted(need))
print('--- keys at frame poses')
for tol in [0.5,1.0]:
  keys=[P[k] for k in range(12)]; new=[]
  for p in pf:
    if min(err(k,p) for k in sorted(keys,key=lambda k:abs(k-p))[:2])<=tol: continue
    keys.append(p); new.append(round(float(p),4))
  print('tol',tol,'new stills',len(new))
# existing ChatGPT track speed
tr=[[125.866667,0.4],[125.9,3.1],[125.933333,5.87],[126.0,9.6],[126.066667,12.98],[126.133333,17.55],[126.2,21.98],[126.266667,24.74],[126.333333,28.2],[126.4,30.91],[126.466667,33.31],[126.533333,36.62],[126.6,38.32],[126.666667,41.78],[126.733333,43.23],[126.8,46.36],[126.866667,49.88],[126.933333,51.98],[127.0,53.51],[127.066667,55.9],[127.133333,57.11],[127.2,59.94],[127.266667,62.89],[127.333333,63.5],[127.4,66.26],[127.466667,66.47],[127.533333,67.69],[127.6,68.0]]
tt=np.array([a for a,b in tr]);kk=np.array([b for a,b in tr])
fr=np.arange(math.ceil(tt[0]*30),math.floor(tt[-1]*30)+1)/30
po=[T.p_old(k) for k in np.interp(fr,tt,kk)]
sp=[np.abs(proj(po[i+1])-proj(po[i])).max() for i in range(len(po)-1)]
print('live track frames',len(po),'peak %.2f'%max(sp),'speeds',' '.join('%.1f'%s for s in sp))
print('new smooth speeds',' '.join('%.1f'%s for s in spd))
