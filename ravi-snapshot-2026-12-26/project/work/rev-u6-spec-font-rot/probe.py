import json, collections, math, os, sys
import numpy as np
ROOT=os.getcwd(); sys.path.insert(0,ROOT+'/kit'); import timing
inv=json.load(open('unit6-build/dump/dump-v5g.json')); ev=json.load(open('unit6-build/dump/v5g.json'))
mb=json.load(open('work/u6-gen-inputs/retime.json'))['map_B']
W=timing.remap_fn([(i['insert_after'],i['frames']) for i in mb['inserts']]+[(c['remove'][0]-1,-c['frames']) for c in mb['cuts']])
F1=2346; G1=W(F1); removed=set()
for c in mb['cuts']: removed.update(range(c['remove'][0],c['remove'][1]+1))
G2S=np.zeros(G1+1,int)
for f in range(1,F1+1):
    if f not in removed: G2S[W(f)]=f
for g in range(1,G1+1):
    if G2S[g]==0: G2S[g]=G2S[g-1]
GV=G2S[1:1320]-1; K=ev['keys']; kidx={n:i for i,n in enumerate(K)}
mw=np.fromfile('unit6-build/dump/v5g.mw.f32',np.float32).reshape(F1,len(K),3,4).astype(np.float64)
col=np.fromfile('unit6-build/dump/v5g.col.f32',np.float32).reshape(F1,len(K),4).astype(np.float64)
pres=np.fromfile('unit6-build/dump/v5g.pres.u8',np.uint8).reshape(F1,len(K))
VIS=(pres>0)&(col[:,:,3]>0.01)
objs={o['name']:o for o in inv['objects']}; fonts=[n for n,o in objs.items() if o['type']=='FONT']
drawn=[n for n in fonts if VIS[GV,kidx[n]].any()]
face=json.load(open('unit6-build/spec-pending/u6-facing.json')); census=face['census']
print('independent dump FONT drawn1-1319',len(drawn),'census rows',len(census),'set equal',set(drawn)==set(census),
      'not-drawn FONT',sorted(set(fonts)-set(drawn)))
anim=json.load(open('unit6-build/spec/anim.json'))
rows=[c for c in anim['channels']+anim['static'] if c['owner'] in census]
print('FONT-owner anim path census',collections.Counter(c['path'] for c in rows))
out=sorted({c['path'] for c in rows if 'rot' in c['path'] and c['path']!='rotation_quaternion'})
print('paths outside claimed rotation_quaternion for rotation:',out,'count_outside',len(out))
dup=[k for k,v in collections.Counter((c['owner'],c['path'],c['index']) for c in anim['channels']+anim['static']).items() if v>1]
print('duplicate owner/path/index rows in anim',len(dup))
lab=[n for n,c in census.items() if c['kind']=='label']
cam=[o['name'] for o in inv['objects'] if o['type']=='CAMERA'][0]
def Rof(n,g):
    M=mw[GV[g],kidx[n]][:,:3]; return M/np.sqrt((M**2).sum(axis=0))
for n in sorted(lab):
    g=int(np.flatnonzero(VIS[GV,kidx[n]])[0]); R=Rof(n,g); Rc=Rof(cam,g)
    z=R[:,2]; fwd=-Rc[:,2]; tocam=mw[GV[g],kidx[cam]][:,3]-mw[GV[g],kidx[n]][:,3]; tocam/=np.linalg.norm(tocam)
    ang=lambda a,b: round(float(np.degrees(np.arccos(np.clip(a@b,-1,1)))),3)
    print('label',n,'first',g+1,'Z_vs_-camZ_deg',ang(z,fwd),'Z_vs_to_cam_pos_deg',ang(z,tocam),'X_vs_camX_deg',ang(R[:,0],Rc[:,0]))
# backup anim diff (pre-merge) vs live
bak=json.load(open('work/u6-spec-font-rot/backup/anim.json'))
key=lambda c:(c['owner'],c['path'],c['index'])
for sec in ('channels','static'):
    L={key(c):c for c in bak[sec]}; N={key(c):c for c in anim[sec]}
    print('backup->live',sec,'added',len(set(N)-set(L)),'removed',len(set(L)-set(N)),
          'changed',sum(1 for k in set(L)&set(N) if L[k]!=N[k]),
          'added paths',sorted({k[1] for k in set(N)-set(L)}),'owners',len({k[0] for k in set(N)-set(L)}))
