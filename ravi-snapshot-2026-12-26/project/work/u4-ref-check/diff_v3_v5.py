# Quick v3 (accepted evaluated dump) vs v5 (render-v5 audit dump of Picture-04-Ravi-v5-C5.blend, fcurve eval, sampled frames) world-matrix diff
import json,numpy as np,collections
P='unit4-build/dump/'
v=json.load(open(P+'v3.json')); keys=v['keys']; K=len(keys)
mw=np.memmap(P+'v3.mw.f32',dtype=np.float32,mode='r').reshape(1962,K,3,4)
a=json.load(open('unit4-ravi-v2/render-v5/audit-u4-v5-dump.json'))
idx={k:i for i,k in enumerate(keys)}
res=[]
for n,o in a['objects'].items():
    if n not in idx: res.append((9e9,n,'missing in v3',0));continue
    best=(0.0,0)
    for f,m in o['m'].items():
        f=int(f); m=np.array(m)[:3]; r=mw[f-1,idx[n]]
        if np.isnan(r).any(): continue
        d=float(np.abs(m[:,3]-r[:,3]).max())
        s=float(np.abs(np.linalg.norm(m[:,:3],axis=0)-np.linalg.norm(r[:,:3],axis=0)).max())
        best=max(best,(max(d,s),f))
    res.append((best[0],n,best[1],len(o['m'])))
res.sort(key=lambda r:-r[0])
moved=[r for r in res if r[0]>1e-3]
print('objects compared',len(res),'differ>1e-3 u',len(moved))
for r in moved[:60]: print(('%.4f'%r[0]) if r[0]<9e8 else 'MISSING',r[1],'worst frame',r[2],'sampled frames',r[3])
ck=idx[v['camera_key']]
cd=max(float(np.abs(np.array(a['camera'][str(f)])[:3]-mw[f-1,ck]).max()) for f in range(1,1963))
print('camera max matrix diff v3 vs v5',cd)
