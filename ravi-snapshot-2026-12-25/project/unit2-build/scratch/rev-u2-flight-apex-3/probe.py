import json, math, os, sys, copy
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'kit')); sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import sparse_keys as S, flight_apex as FA
P=lambda *a: os.path.join(ROOT,*a)
anim=json.load(open(P('unit2-build/spec/anim.json')))
old=json.load(open(P('unit2-build/scratch/u2-flight-apex-3/anim.json')))
layout=json.load(open(P('unit2-build/spec/layout.json')))
cam=json.load(open(P('unit2-build/spec/camera.json')))
intended=json.load(open(P('unit2-build/spec/intended-differences.json')))

def chans(a): return {(c['owner'],c['path'],c['index']):c for c in a['channels']}
live, bak = chans(anim), chans(old)
assert set(live)==set(bak)
changed=[k for k in live if live[k]!=bak[k]]
print('changed channels vs backup:', changed)

# landing/bounce identity on changed channels: landing key co/ipo/hr, all keys after land
for k in changed:
    lk=[x for x in live[k]['keys'] if x['co'][0]==126][0]
    bk=[x for x in bak[k]['keys'] if x['co'][0]==126][0]
    print(k,'landing co/ipo/hr equal:', lk['co']==bk['co'], lk['ipo']==bk['ipo'], lk['hr']==bk['hr'],
          'hl differs:', lk['hl']!=bk['hl'],
          'keys>126 identical:', [x for x in live[k]['keys'] if x['co'][0]>126]==[x for x in bak[k]['keys'] if x['co'][0]>126],
          'keys<110 identical:', [x for x in live[k]['keys'] if x['co'][0]<110]==[x for x in bak[k]['keys'] if x['co'][0]<110])

def val(a,owner,path,idx,f):
    c=chans(a).get((owner,path,idx))
    if c is not None: return S.eval_fcurve(c['keys'], f)
    o=layout['objects'][owner]
    return {'location':o['loc'],'rotation_euler':o['rot_euler'],'scale':o['scale']}[path][idx]

def basis(a,name,f):
    loc=[val(a,name,'location',i,f) for i in range(3)]
    rot=[val(a,name,'rotation_euler',i,f) for i in range(3)]
    sca=[val(a,name,'scale',i,f) for i in range(3)]
    cx,sx,cy,sy,cz,sz=[g(v) for v in rot for g in (math.cos,math.sin)]
    # order cx,sx,cy,sy,cz,sz as constructed
    R=np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],
                [sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],
                [-sy,cy*sx,cy*cx]])
    W=np.eye(4); W[:3,:3]=R*np.array(sca)[None,:]; W[:3,3]=loc
    return W

def world(a,name,f):
    o=layout['objects'][name]
    mpi=np.array(o['mpi'],float)
    if o['parent'] in layout['objects']:
        return world(a,o['parent'],f) @ mpi @ basis(a,name,f)
    return mpi @ basis(a,name,f)

cam_name=cam['object']; fpx=cam['data']['lens']/cam['data']['sensor']*1280
def project(a,pts,frames):
    out=[]
    for p,f in zip(pts,frames):
        M=world(a,cam_name,f); R=M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0)
        rel=(np.asarray(p,float)-M[:3,3])@R
        out.append([640+fpx*rel[0]/-rel[2],360-fpx*rel[1]/-rel[2]])
    return np.array(out)

owner, plaque='ID | print galleon','ID | galleon plaque'
print('parents:',layout['objects'][owner]['parent'],layout['objects'][plaque]['parent'])
print('mpi equal:',layout['objects'][owner]['mpi']==layout['objects'][plaque]['mpi'])
rest=np.array([0.0,-0.181,-0.001])
for label,a in [('live',anim),('backup independent-arc',old)]:
    fr=list(range(110,127)); errs=[]; local=[]
    for f in fr:
        grow=val(a,owner,'scale',0,f)
        opos=world(a,owner,f)[:3,3]; cpos=world(a,plaque,f)[:3,3]
        par=layout['objects'][owner]['parent']
        pm=world(a,par,f)[:3,:3]
        desired=opos+pm@rest*grow
        err=np.hypot(*(project(a,[cpos], [f])[0]-project(a,[desired],[f])[0]))
        errs.append(err)
        oloc=np.array([val(a,owner,'location',i,f) for i in range(3)])
        cloc=np.array([val(a,plaque,'location',i,f) for i in range(3)])
        local.append(np.abs((cloc-oloc)-rest*grow).max())
    errs=np.array(errs)
    print(label,'rigidity max px %.3g at f%d'%(errs.max(),fr[int(errs.argmax())]),
          'apex f115-117 px', [round(float(errs[f-110]),6) for f in (115,116,117)],
          'local offset err max u %.3g'%max(local))
    csc=[val(a,plaque,'scale',0,f) for f in fr]; osc=[val(a,owner,'scale',0,f) for f in fr]
    print(label,'scale max diff',max(abs(x-y) for x,y in zip(csc,osc)),'grow f110/117/126',osc[0],osc[7],osc[-1])

# idempotence on a copy
a2=copy.deepcopy(anim); FA.apply_anim(a2); once=copy.deepcopy(a2); FA.apply_anim(a2)
print('apply idempotent:', a2==once, 'apply(live copy)==live:', once==anim)
ent=[d for d in intended['differences'] if d['id']=='U2-FLIGHT-APEX'][0]
print('intended jobs:',ent['jobs'],'companions:',ent['flights'][0].get('companions'))
print('FLIGHTS companions:',FA.FLIGHTS[0].get('companions'))
