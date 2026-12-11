import numpy as np, json, math
import tiltcam16b as T
P=np.array(json.load(open('poses.json'))['p'])
d=json.load(open('/tmp/p041_smoothstep.json')); pf=np.array(d['p'])
X=T.TRAY_S[::4]; c={}
def pr(p):
    if p not in c: c[p]=T.proj(T.K_of(p),X)
    return c[p]
def e(a,b): return np.abs(pr(a)-pr(b)).max()
for tol in [0.5,1.0]:
  keys=[float(P[k]) for k in range(12)]; reuse=0; new=[]
  for p in pf:
    best=min(keys,key=lambda k:e(k,p))
    if e(best,p)<=tol:
        if best in [float(x) for x in P[:12]]: reuse+=1
        continue
    keys.append(float(p)); new.append(float(p))
  print('tol',tol,'frames',len(pf),'new tray stills',len(new),'frames served by existing grid stills',reuse)
