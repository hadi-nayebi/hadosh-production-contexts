exec(open('/tmp/p041_keys.py').read().split("# new smooth tilt")[0])
import numpy as np, math, json
fine=np.linspace(0,PE,600)
seg=[np.abs(proj(fine[i+1])-proj(fine[i])).max() for i in range(599)]
L=np.r_[0,np.cumsum(seg)]; print('path length px %.1f'%L[-1])
t0,t1=128.0,129.7333; ts=np.arange(math.ceil(t0*30),math.floor(t1*30)+1)/30
for name,ez in [('smoothstep',lambda u:u*u*(3-2*u)),('smootherstep',lambda u:u*u*u*(u*(6*u-15)+10))]:
  u=np.clip((ts-t0)/(t1-t0),0,1); pf=np.interp(ez(u)*L[-1],L,fine)
  sp=[np.abs(proj(pf[i+1])-proj(pf[i])).max() for i in range(len(pf)-1)]
  keys=[P[k] for k in range(12)]; new=[]
  for p in pf:
    if min(err(k,p) for k in sorted(keys,key=lambda k:abs(k-p))[:2])<=0.5: continue
    keys.append(p); new.append(round(float(p),5))
  print(name,'peak %.2f'%max(sp),'speeds',' '.join('%.1f'%s for s in sp))
  print('  new stills (tol .5)',len(new))
  if name=='smoothstep': json.dump({'t':ts.tolist(),'p':pf.tolist(),'new_keys':new},open('/tmp/p041_smoothstep.json','w'))
