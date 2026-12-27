# Reviewer: where were v7 straight-arrow tails around the GEN hub-span edges? (read-only on accepted v7 dump)
import json, sys, numpy as np
sys.path.insert(0, 'kit'); import timing
DD='unit5-build/dump/'
ev=json.load(open(DD+'v7.json')); K=ev['keys']; NK=len(K); kidx={n:i for i,n in enumerate(K)}; F1=3236
mw=np.fromfile(DD+'v7.mw.f32',np.float32).reshape(F1,NK,3,4).astype(np.float64)
col=np.fromfile(DD+'v7.col.f32',np.float32).reshape(F1,NK,4)
pres=np.fromfile(DD+'v7.pres.u8',np.uint8).reshape(F1,NK)
wsc=np.linalg.norm(mw[:,:,:,:3],axis=2).max(axis=2)
VIS=(pres>0)&(wsc>1e-3)&(col[:,:,3]>0.01)
rt=json.load(open('work/u5-gen-inputs/retime.json')); W=timing.remap_fn([tuple(e) for e in rt['edits']])
G2V=np.zeros(3381,int)
for f in range(1,F1+1): G2V[W(f)]=f
for g in range(1,3381):
    if G2V[g]==0: G2V[g]=G2V[g-1]
hub=json.load(open('unit5-build/spec-hub-fill.json'))['hubs']
# hubs are in GEN film frame; v7 frame differs by F1 rotation about O. Measure tail motion in v7 frame directly.
for b in sys.argv[1:]:
    s=kidx['Shaft | '+b]; h=kidx['Head | '+b]
    print('==',b)
    for a,z in ((900,960),(1800,1830),(2280,2310),(3100,3130)):
        prev=None
        for g in range(a,z+1):
            v=G2V[g]-1
            M=mw[v,s]; o=M[:,3]; ax=M[:,:3]
            # tail candidates: origin; also the shaft's longest-axis endpoints are unknown, report origin + axis lengths
            st=np.linalg.norm(o-prev) if prev is not None else 0.0
            if g in (a,z) or st>1e-3:
                print(g,'v7',v+1,'vis',int(VIS[v,s]),int(VIS[v,h]),'origin',np.round(o,4),'step %.4f'%st,'headpos',np.round(mw[v,h,:,3],4))
            prev=o
