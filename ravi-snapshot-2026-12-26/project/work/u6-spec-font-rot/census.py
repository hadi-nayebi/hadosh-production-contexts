import json, math, os, sys
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender'); sys.path.insert(0,ROOT+'/kit')
import timing
inv=json.load(open(ROOT+'/unit6-build/dump/dump-v5g.json')); ev=json.load(open(ROOT+'/unit6-build/dump/v5g.json'))
retime=json.load(open(ROOT+'/work/u6-gen-inputs/retime.json')); mb=retime['map_B']
EDITS=[(i['insert_after'],i['frames']) for i in mb['inserts']]+[(c['remove'][0]-1,-c['frames']) for c in mb['cuts']]
W=timing.remap_fn(EDITS); F1=2346; G1=W(F1)
removed=set()
for c in mb['cuts']: removed.update(range(c['remove'][0],c['remove'][1]+1))
GEN2SRC=np.zeros(G1+1,int)
for f in range(1,F1+1):
    if f not in removed: GEN2SRC[W(f)]=f
for g in range(1,G1+1):
    if GEN2SRC[g]==0: GEN2SRC[g]=GEN2SRC[g-1]
END=1319; GV=GEN2SRC[1:END+1]-1
K=ev['keys']; kidx={n:i for i,n in enumerate(K)}; NK=len(K)
mw=np.fromfile(ROOT+'/unit6-build/dump/v5g.mw.f32',np.float32).reshape(F1,NK,3,4).astype(np.float64)
col=np.fromfile(ROOT+'/unit6-build/dump/v5g.col.f32',np.float32).reshape(F1,NK,4).astype(np.float64)
pres=np.fromfile(ROOT+'/unit6-build/dump/v5g.pres.u8',np.uint8).reshape(F1,NK)
VIS=(pres>0)&(col[:,:,3]>0.01)
objs={o['name']:o for o in inv['objects']}
fonts=sorted(n for n,o in objs.items() if o['type']=='FONT')
print('FONT total in dump',len(fonts))
def rot(M):
    s=np.sqrt((M[:,:,:3]**2).sum(axis=1)); return M[:,:,:3]/s[:,None,:],s
def ang(R,R0):
    # angle of R @ R0.T per frame
    tr=np.einsum('fij,ij->f',R,R0)  # trace(R R0^T)=sum_ij R_ij R0_ij
    return np.degrees(np.arccos(np.clip((tr-1)/2,-1,1)))
cam=[o['name'] for o in inv['objects'] if o['type']=='CAMERA'][0]
Rc,_=rot(mw[GV,kidx[cam]])
cam_ang=ang(Rc,Rc[0]); print('camera rot change deg max GEN1-1319 %.4f at %d; C1 max %.4f'%(cam_ang.max(),cam_ang.argmax()+1,cam_ang[:702].max()))
rows=[]
for n in fonts:
    vis=VIS[GV,kidx[n]]; R,s=rot(mw[GV,kidx[n]])
    if not vis.any():
        rows.append((n,0,None,None,None)); continue
    d=np.flatnonzero(vis); a=ang(R,R[d[0]])
    # facing check: object +Z vs direction to camera, on drawn frames
    tocam=mw[GV,kidx[cam]][:,:,3]-mw[GV,kidx[n]][:,:,3]; tocam/=np.linalg.norm(tocam,axis=1)[:,None]
    z=R[:,:,2]; facing=np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f',z,tocam),-1,1)))
    rows.append((n,len(d),int(d[0]+1),float(a[vis].max()),float(facing[vis].max())))
for r in rows: print('%-34s drawn=%4d first=%s rot_change_deg=%s max_Z_to_cam_deg=%s'%(
    r[0],r[1],r[2],('%.4f'%r[3]) if r[3] is not None else '-',('%.3f'%r[4]) if r[4] is not None else '-'))
drawn=[r for r in rows if r[1]>0]
print('drawn in GEN1-1319',len(drawn),'not drawn',[r[0] for r in rows if r[1]==0])
import collections
print('rot_change buckets',collections.Counter('zero<0.01' if r[3]<0.01 else ('small<5' if r[3]<5 else 'large>=5') for r in drawn))
