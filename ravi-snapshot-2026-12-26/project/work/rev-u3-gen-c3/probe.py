import json, numpy as np, os
P='/home/hatch/workspace/projects/section-zero-blender/unit3-build/dump-gen-c03'
def load(label):
    h=json.load(open(f'{P}/{label}.json')); f0,f1=h['frames']; n=f1-f0+1; K=len(h['keys'])
    mw=np.memmap(f'{P}/{label}.mw.f32',dtype='<f4').reshape(n,K,3,4)
    pres=np.memmap(f'{P}/{label}.pres.u8',dtype=np.uint8).reshape(n,K)
    return h,f0,mw,pres
h,f0,mw,pres=load('gen'); keys=h['keys']; idx={k:i for i,k in enumerate(keys)}
hub=np.array([0.1,-0.58,0.1442])
print('frames',h['frames'],'keys',len(keys))
print('GridZ keys',[k for k in keys if 'GridZ' in k or 'spindle' in k.lower()])
print('Leader keys',[k for k in keys if k.startswith('Leader')])
def drawn(k):
    i=idx[k]; d=np.nonzero(pres[:,i]>0)[0]
    return (int(d.min()+f0),int(d.max()+f0),len(d)) if len(d) else None
for k in keys:
    if 'ring' in k.lower() or k.startswith('Shaft') or k.startswith('Arrowhead |'):
        print(k,'drawn',drawn(k))
# ring geometry
for k in [k for k in keys if 'ring' in k.lower()]:
    i=idx[k]; d=np.nonzero(pres[:,i]>0)[0]
    if len(d):
        pos=mw[d,i,:,3]; off=np.linalg.norm(pos-hub,axis=1)
        sc=np.linalg.norm(mw[d,i,:,0],axis=1)
        print(k,'pos off hub max',float(off.max()),'basisX len min/max',float(sc.min()),float(sc.max()),
              'peak frame',int(d[np.argmax(sc)]+f0))
# shaft tails = origin
for k in [k for k in keys if k.startswith('Shaft')]:
    i=idx[k]; d=np.nonzero(pres[:,i]>0)[0]
    # drawn in chunk range only
    d=np.array([x for x in d if 1303<=x+f0<=2188])
    off=np.linalg.norm(mw[d,i,:,3].astype(np.float64)-hub,axis=1)
    print(k,'chunk drawn',len(d),'tail off hub max',float(off.max()))
# v6 origin pin scale peak 1300-1450
hv,f0v,mwv,presv=load('v6'); kv=hv['keys']
cands=[k for k in kv if 'Origin' in k or 'Porcelain pin.03' in k]
print('v6 origin-ish keys',cands[:10])
for k in cands:
    i=kv.index(k); lo,hi=1300-f0v,1450-f0v
    sc=np.linalg.norm(mwv[lo:hi,i,:,0],axis=1)
    if sc.max()>0: print(k,'scale max',float(sc.max()),'at',int(np.argmax(sc)+1300),'pres',int(presv[lo:hi,i].sum()))

for k in ['GridRing | ring','Origin grid | Grid \u2022 size and history | ring']:
    i=idx[k]; sc=np.linalg.norm(mw[:,i,:,0].astype(np.float64),axis=1)
    d=np.nonzero((pres[:,i]>0)&(sc>1e-3))[0]
    print(k,'visible(scale>1e-3)',int(d.min()+f0),int(d.max()+f0),len(d),'scale max',float(sc.max()),'peak',int(np.argmax(sc)+f0))
    pos=mw[d,i,:,3].astype(np.float64); print('  pos off hub max',float(np.linalg.norm(pos-hub,axis=1).max()))
