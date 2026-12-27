import json, numpy as np, os
def load(dirp,label):
    h=json.load(open(f'{dirp}/{label}.json')); keys=h['keys']; f0,f1=h['frames']; n=f1-f0+1
    pres=np.memmap(f'{dirp}/{label}.pres.u8',dtype=np.uint8,mode='r').reshape(n,len(keys))
    mw=np.memmap(f'{dirp}/{label}.mw.f32',dtype=np.float32,mode='r').reshape(n,len(keys),12)
    return h,keys,f0,pres,mw
def drawn(keys,f0,pres,mw,name):
    if name not in keys: return None
    i=keys.index(name); p=np.asarray(pres[:,i]); m=np.asarray(mw[:,i,:])
    scale=np.linalg.norm(m[:,0:3],axis=1)  # basis col? approx max
    sx=np.sqrt(m[:,0]**2+m[:,4]**2+m[:,8]**2); sy=np.sqrt(m[:,1]**2+m[:,5]**2+m[:,9]**2); sz=np.sqrt(m[:,2]**2+m[:,6]**2+m[:,10]**2)
    mx=np.maximum(np.maximum(sx,sy),sz)
    d=(p>0)&(mx>1e-3)
    fr=np.nonzero(d)[0]+f0
    return (int(fr.min()),int(fr.max()),int(len(fr))) if len(fr) else (None,None,0)
for dirp,label in [('unit3-build/dump-gen','gen'),('unit3-build/dump-gen-c02','gen'),('unit3-build/dump','v6')]:
    h,keys,f0,pres,mw=load(dirp,label)
    print(dirp,h['frames'],'sha',h['sha256_before'][:8])
    for name in sorted(k for k in keys if 'Leader' in k or 'thread' in k or 'Copper' in k or 'GridZ' in k or 'spindle' in k.lower()):
        print('  ',name,drawn(keys,f0,pres,mw,name))
# counts over leader lives in v6: Model | * shapes, Word | * labels
h,keys,f0,pres,mw=load('unit3-build/dump','v6')
def drawn_mask(name):
    i=keys.index(name); m=np.asarray(mw[:,i,:])
    sx=np.sqrt(m[:,0]**2+m[:,4]**2+m[:,8]**2); sy=np.sqrt(m[:,1]**2+m[:,5]**2+m[:,9]**2); sz=np.sqrt(m[:,2]**2+m[:,6]**2+m[:,10]**2)
    return (np.asarray(pres[:,i])>0)&(np.maximum(np.maximum(sx,sy),sz)>1e-3)
models=[k for k in keys if k.startswith('Model | ')]
words=[k for k in keys if k.startswith('Word | ')]
print('models',models); print('words',words)
mc=sum(drawn_mask(k).astype(int) for k in models); wc=sum(drawn_mask(k).astype(int) for k in words)
for name in ['Leader | galleon','Leader thread | carrack','Leader thread | houseboat','B035 | Copper line','Leader | carrack','Leader | houseboat']:
    if name not in keys: print(name,'ABSENT v6'); continue
    d=drawn_mask(name); fr=np.nonzero(d)[0]
    print(name,'drawn',int(fr.min()+1),int(fr.max()+1),'shapes min/max',int(mc[d].min()),int(mc[d].max()),'words min/max',int(wc[d].min()),int(wc[d].max()))
