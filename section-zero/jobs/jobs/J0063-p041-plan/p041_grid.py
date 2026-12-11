exec(open('/tmp/p041_keys.py').read().split("# new smooth tilt")[0])
import json
d=json.load(open('/tmp/p041_smoothstep.json')); pf=d['p']
spd=[0]+[np.abs(proj(pf[i+1])-proj(pf[i])).max() for i in range(len(pf)-1)]
have=set(range(12)); need=set()
for p,s in zip(pf,spd):
  tol=1.0 if s>=3 else 0.5
  ks=sorted(have|need,key=lambda k:abs(P[k]-p))[:2]
  if min(err(P[k],p) for k in ks)<=tol: continue
  # pick grid idx minimizing err among the two bracketing grid stills not yet chosen
  cand=sorted(range(41),key=lambda k:err(P[k],p))[0]; need.add(cand)
print('new grid tray stills',len(need),sorted(need))
# worst err with final set
allk=have|need; we=max(min(err(P[k],p) for k in sorted(allk,key=lambda k:abs(P[k]-p))[:2]) for p in pf)
print('worst frame warp err %.2f'%we)
json.dump({'tray_new':sorted(need)},open('/tmp/p041_gridset.json','w'))
