# Reviewer: list v7 tail (Shaft origin) motion runs per boat in GEN frames, with visibility, vs GEN hub_spans edges.
import json, sys, numpy as np
sys.path.insert(0,'kit'); import timing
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
O=mw[G2V[900]-1,kidx['Shaft | canoe'],:,3]
boats=json.load(open('unit5-build/spec/arrows.json'))['tip_arrows']['items']
maxjump=0
for it in boats:
    b=it['id']; s=kidx['Shaft | '+b]
    org=np.array([mw[G2V[g]-1,s,:,3] for g in range(1,3381)])
    vis=np.array([VIS[G2V[g]-1,s] for g in range(1,3381)])
    st=np.r_[0,np.linalg.norm(np.diff(org,axis=0),axis=1)]
    mv=st>1e-4; runs=[]; i=0
    while i<3380:
        if mv[i]:
            j=i
            while j+1<3380 and mv[j+1]: j+=1
            runs.append((i+1,j+1,round(float(np.linalg.norm(org[j]-org[i-1 if i>0 else 0])),4),int(vis[i:j+1].min()),int(vis[i:j+1].max()),round(float(st[i:j+1].max()),4)))
            i=j+1
        else: i+=1
    big=[r for r in runs if r[2]>0.05]
    print(b,'moving runs (GEN first,last,dist,vis_min,vis_max,maxstep) dist>0.05:',big)
    maxjump=max(maxjump,float(st[vis].max()) if vis.any() else 0)
print('max single-frame v7 tail step while drawn over all boats: %.4f u'%maxjump)
# tail distance from local O (v7 frame) at sample GEN frames, canoe; plus drawn state
s=kidx['Shaft | canoe']
for g in (800,929,930,1042,1500,1813,2156,2295,2296,2700,3115,3116,3300,3380):
    v=G2V[g]-1; print('GEN',g,'tail-O %.4f'%np.linalg.norm(mw[v,s,:,3]-O),'drawn',int(VIS[v,s]))
