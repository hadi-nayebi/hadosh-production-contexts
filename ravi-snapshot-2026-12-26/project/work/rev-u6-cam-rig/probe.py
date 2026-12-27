import copy, json, math, os, sys
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0,os.path.join(ROOT,'kit')); sys.path.insert(0,os.path.join(ROOT,'unit6-build'))
import spec_eval as E, sparse_keys as S
import check_cam_rig_u6 as C
P=lambda *a: os.path.join(ROOT,*a)
cam=json.load(open(P('unit6-build/spec/camera.json'))); rig=cam['rig']; mf9=rig['mf9']
ev=json.load(open(P('unit6-build/dump/v5g.json'))); keys=ev['keys']
mw=np.memmap(P('unit6-build/dump/v5g.mw.f32'),dtype=np.float32,mode='r').reshape(ev['n_frames'],-1,12)
def origin(name,f): return np.asarray(mw[f-1,keys.index(name)],float).reshape(3,4)[:,3]
tip_dump=origin('Mean \u2022 head',1); hub_fill=np.array(json.load(open(P('unit6-build/spec-hub-fill.json')))['hubs']['Hub | local'],float)
print('tip mf9 vs dump f1 diff',np.linalg.norm(np.array(mf9['pivot_tip'])-tip_dump))
print('hub mf9 vs hub-fill diff',np.linalg.norm(np.array(mf9['hub'])-hub_fill))
print('tip move f1->f1319(v5g)',np.linalg.norm(origin('Mean \u2022 head',1319)-tip_dump))
# unrotate endpoints vs reference_path held values + dump camera
tip=np.array(mf9['pivot_tip']); u=np.array(mf9['orbit_axis_camera_right']); deg=mf9['orbit_deg']
un=lambda p: tip+C.rot_about(np.array(p,float)-tip,u,-deg)
rp=cam['reference_path']['keys']
ref=lambda f: np.array([S.eval_fcurve(rp['location_%d'%i],f,'CONSTANT') for i in range(3)])
print('unrot start vs refpath f1',np.linalg.norm(un(rig['start'])-ref(1)),'end vs refpath f1319',np.linalg.norm(un(rig['end'])-ref(1319)))
print('refpath f758 vs f787 dist',np.linalg.norm(ref(787)-ref(758)),'refpath hold1 max dev',max(np.linalg.norm(ref(f)-ref(1)) for f in range(1,759,37)),'hold2',max(np.linalg.norm(ref(f)-ref(1319)) for f in range(787,1320,37)))
print('dump camera f1 vs refpath f1',np.linalg.norm(origin('Camera \u2022 continuous',1)-ref(1)))
# tip/hub px + full-matrix hold drift + angles both holds
cone=(tip-np.array(mf9['hub'])); cone/=np.linalg.norm(cone)
for f in (1,758,787,1319):
    M=E.camera_rig_matrix(cam,f)
    print(f,'tip_px',np.round(E.project(M,tip),1),'hub_px',np.round(E.project(M,np.array(mf9['hub'])),1),
          'angle',round(C.angle_deg(M[:3,3]-tip,cone),4),'cam-tip dist',round(float(np.linalg.norm(M[:3,3]-tip)),6))
for a,b in ((1,758),(787,1319)):
    M0=E.camera_rig_matrix(cam,a); d=max(np.abs(E.camera_rig_matrix(cam,f)-M0).max() for f in range(a,b+1))
    print('hold full-matrix max dev',a,b,d)
# framing with ACTUAL rig aim (rotated look->target), v5g census frames, rotated ref camera path
layout=list(json.load(open(P('unit6-build/spec/layout.json')))['objects'])
names=[n for n in layout if n in keys and not n.startswith('Distant | hearth')]+['Mean \u2022 head']+[k for k in keys if k.startswith('Head | ')]
idx=[keys.index(n) for n in names]; nfr=1322
col=np.memmap(P('unit6-build/dump/v5g.col.f32'),dtype=np.float32,mode='r').reshape(ev['n_frames'],-1,4)
pres=np.memmap(P('unit6-build/dump/v5g.pres.u8'),dtype=np.uint8,mode='r').reshape(ev['n_frames'],-1)
pos=np.asarray(mw[:nfr,idx,:],float).reshape(nfr,-1,3,4)[:,:,:,3]
drawn=(pres[:nfr,idx]>0)&(col[:nfr,idx,3]>0.01)
campos=np.asarray(mw[:nfr,keys.index('Camera \u2022 continuous'),:],float).reshape(nfr,3,4)[:,:,3]
look0,target0=un(rig['look']),un(rig['target']); a0,b0=un(rig['start']),un(rig['end'])
for label,aim_mode in (('aim=tip (builder census)','tip'),('aim=rig look->target','rig')):
    worst=[1e18,-1e18,1e18,-1e18]; out=tot=0; arg={}
    for f in range(nfr):
        cp=tip+C.rot_about(campos[f]-tip,u,deg)
        if aim_mode=='tip': aim=tip
        else:
            t=np.clip(np.dot(campos[f]-a0,b0-a0)/np.dot(b0-a0,b0-a0),0,1)
            aim=tip+C.rot_about(look0+t*(target0-look0)-tip,u,deg)
        M=E.track_to(cp,aim); pts=pos[f][drawn[f]]; nms=[names[i] for i in np.where(drawn[f])[0]]
        rel=(np.linalg.inv(M)[:3,:3]@(pts-M[:3,3]).T).T; ok=-rel[:,2]>0.01
        q=np.stack([640+1244.444444*rel[ok,0]/-rel[ok,2],360-1244.444444*rel[ok,1]/-rel[ok,2]],axis=1)
        nms=[n for n,o in zip(nms,ok) if o]; tot+=len(q)
        out+=int(((q[:,0]<0)|(q[:,0]>1280)|(q[:,1]<0)|(q[:,1]>720)).sum())
        for j,(lab,fn) in enumerate([('xmin',np.argmin),('xmax',np.argmax)]):
            i=fn(q[:,0]);
            if (j==0 and q[i,0]<worst[0]) or (j==1 and q[i,0]>worst[1]): worst[j]=q[i,0]; arg[lab]=(nms[i],f+1,round(float(q[i,0]),1),round(float(q[i,1]),1))
        for j,(lab,fn) in enumerate([('ymin',np.argmin),('ymax',np.argmax)],start=2):
            i=fn(q[:,1]);
            if (j==2 and q[i,1]<worst[2]) or (j==3 and q[i,1]>worst[3]): worst[j]=q[i,1]; arg[lab]=(nms[i],f+1,round(float(q[i,0]),1),round(float(q[i,1]),1))
    print(label,'bbox',np.round(worst,1),'out',out,'total',tot,'min_margin',round(min(worst[0],1280-worst[1],worst[2],720-worst[3]),1),'arg',arg)
# unseen plants against check()
def plant(label,mut):
    bad=copy.deepcopy(cam); mut(bad)
    try:
        fails,notes=C.check(bad); print('plant',label,'fails=',fails)
    except Exception as e: print('plant',label,'CRASH',type(e).__name__,e)
plant('constraint typo TRACK_T0',lambda b: b['rig'].__setitem__('constraint','TRACK_T0'))
plant('track typo',lambda b: b['rig'].__setitem__('track','TRACK_POSITIVE_Z'))
plant('lens 50 in data',lambda b: b['data'].__setitem__('lens',50.0))
plant('mf9 deleted',lambda b: b['rig'].pop('mf9'))
plant('NaN dolly co',lambda b: b['rig']['dolly_keys'][5]['co'].__setitem__(1,float('nan')))
plant('rail_resolution 0',lambda b: b['rig'].__setitem__('rail_resolution',0))
plant('mf9 tip shifted 0.2 (declared pivot lie)',lambda b: b['rig']['mf9']['pivot_tip'].__setitem__(0,b['rig']['mf9']['pivot_tip'][0]+0.2))
