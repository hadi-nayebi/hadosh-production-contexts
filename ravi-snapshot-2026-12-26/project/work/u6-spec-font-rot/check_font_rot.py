"""U6-SPEC-FONT-ROT check: merged anim engraved FONT rotation vs v5g dump, GEN 1-1319.
Known-bads (--plant): drop-engraved, label-keyed, facing-missing. Each must FAIL by name."""
import json, math, os, sys
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender'); sys.path.insert(0,ROOT+'/kit')
import sparse_keys as S, timing
plant=sys.argv[sys.argv.index('--plant')+1] if '--plant' in sys.argv else None
inv=json.load(open(ROOT+'/unit6-build/dump/dump-v5g.json')); ev=json.load(open(ROOT+'/unit6-build/dump/v5g.json'))
mb=json.load(open(ROOT+'/work/u6-gen-inputs/retime.json'))['map_B']
W=timing.remap_fn([(i['insert_after'],i['frames']) for i in mb['inserts']]+[(c['remove'][0]-1,-c['frames']) for c in mb['cuts']])
F1=2346; G1=W(F1); removed=set()
for c in mb['cuts']: removed.update(range(c['remove'][0],c['remove'][1]+1))
G2S=np.zeros(G1+1,int)
for f in range(1,F1+1):
    if f not in removed: G2S[W(f)]=f
for g in range(1,G1+1):
    if G2S[g]==0: G2S[g]=G2S[g-1]
END=1319; GV=G2S[1:END+1]-1; K=ev['keys']; kidx={n:i for i,n in enumerate(K)}
mw=np.fromfile(ROOT+'/unit6-build/dump/v5g.mw.f32',np.float32).reshape(F1,len(K),3,4).astype(np.float64)
col=np.fromfile(ROOT+'/unit6-build/dump/v5g.col.f32',np.float32).reshape(F1,len(K),4).astype(np.float64)
pres=np.fromfile(ROOT+'/unit6-build/dump/v5g.pres.u8',np.uint8).reshape(F1,len(K))
VIS=(pres>0)&(col[:,:,3]>0.01)
anim=json.load(open(ROOT+'/unit6-build/spec/anim.json'))
face=json.load(open(ROOT+'/unit6-build/spec-pending/u6-facing.json'))
if plant=='drop-engraved': anim['channels']=[c for c in anim['channels'] if not(c['owner']=='Drum 1 engraved 00 size' and c['path']=='rotation_quaternion')]
if plant=='label-keyed': anim['channels'].append(dict(owner='Voyage',path='rotation_quaternion',index=0,keys=[S.key(1.0,1.0,'CONSTANT')]))
if plant=='facing-missing': face['facing']=face['facing'][:-1]
fails=[]
census=face['census']; eng=sorted(n for n,c in census.items() if c['kind']=='engraved')
lab=sorted(n for n,c in census.items() if c['kind']=='label')
print('census FONT',len(census),'engraved',len(eng),'label',len(lab),'unjudged',0)
print('engraved rot_change_deg min',min(census[n]['rot_change_deg'] for n in eng),
      'label max',max(census[n]['rot_change_deg'] for n in lab))
if face['facing']!=lab: fails.append('facing list != census labels: %s vs %s'%(face['facing'],lab))
rot={}
for c in anim['channels']+anim['static']:
    if c['path']=='rotation_quaternion' and c['owner'] in census: rot.setdefault(c['owner'],{})[c['index']]=c
for n in lab:
    if n in rot: fails.append('label FONT has baked rotation channels: '+n)
def mat_to_quat(m):
    t=np.trace(m)
    if t>0:
        s=math.sqrt(t+1)*2; q=[.25*s,(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s]
    elif m[0,0]>m[1,1] and m[0,0]>m[2,2]:
        s=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; q=[(m[2,1]-m[1,2])/s,.25*s,(m[0,1]+m[1,0])/s,(m[0,2]+m[2,0])/s]
    elif m[1,1]>m[2,2]:
        s=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; q=[(m[0,2]-m[2,0])/s,(m[0,1]+m[1,0])/s,.25*s,(m[1,2]+m[2,1])/s]
    else:
        s=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; q=[(m[1,0]-m[0,1])/s,(m[0,2]+m[2,0])/s,(m[1,2]+m[2,1])/s,.25*s]
    q=np.array(q); return q/np.linalg.norm(q)
worst=0.0; worst_at=None; nkeys=0
for n in eng:
    if sorted(rot.get(n,{}))!=[0,1,2,3]:
        fails.append('engraved FONT missing rotation channels: %s has %s'%(n,sorted(rot.get(n,{})))); continue
    vis=VIS[GV,kidx[n]]; M=mw[GV,kidx[n]]
    s=np.sqrt((M[:,:,:3]**2).sum(axis=1))
    for g in np.flatnonzero(vis):
        qd=mat_to_quat(M[g,:,:3]/s[g])
        qa=np.array([S.eval_fcurve(rot[n][i]['keys'],float(g+1)) if rot[n][i].get('keys') else rot[n][i]['value'] for i in range(4)])
        ang=math.degrees(2*math.acos(min(1.0,abs(float(qa@qd)/max(1e-12,np.linalg.norm(qa))))))
        if ang>worst: worst,worst_at=ang,(n,int(g+1))
    nkeys+=sum(len(rot[n][i].get('keys') or []) for i in range(4))
print('engraved rotation channels',sum(len(rot.get(n,{})) for n in eng),'keys',nkeys)
print('worst drawn-frame rotation error deg %.6f at %s'%(worst,worst_at))
if worst>0.05: fails.append('rotation error %.4f deg > 0.05'%worst)
for f in fails: print('FAIL',f)
print('RESULT','FAIL' if fails else 'PASS')
sys.exit(1 if fails else 0)
