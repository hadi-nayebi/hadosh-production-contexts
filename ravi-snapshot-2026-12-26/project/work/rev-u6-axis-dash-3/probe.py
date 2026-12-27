#!/usr/bin/env python3
"""REV-U6-AXIS-DASH-3 unseen plants. Run from project root."""
import collections, json, os, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT); sys.path.insert(0, 'unit6-build')
import compare_u6 as CMP
entries = json.load(open('unit6-build/spec/intended-differences.json'))['entries']
print('census entries', len(entries), dict(collections.Counter(e.get('kind') for e in entries)))
print('census channels', dict(collections.Counter(e.get('channel') for e in entries)))
cam_spec = json.load(open('unit6-build/spec/camera.json')); cam = cam_spec['object']
_, intended, reference = CMP.mf9_paths(cam_spec); src = CMP.gen2src(1319)
dashes = ['Axis dash | axis-%d' % j for j in range(3)]

def write_dump(prefix, frames, extra):
    nf=len(frames); keys=[x[0] for x in extra]
    json.dump({'keys':keys,'types':{x[0]:x[1] for x in extra},'frames':[frames[0],frames[-1]],
               'n_frames':nf,'camera_key_exact':cam}, open(prefix+'.json','w'))
    mw=np.zeros((nf,len(keys),3,4),np.float32); pres=np.zeros((nf,len(keys)),np.uint8)
    col=np.ones((nf,len(keys),4),np.float32)
    for i,x in enumerate(extra):
        pres[:,i]=x[2]; mw[:,i]=x[3]
        if len(x)>4: col[:,i]=x[4]
    mw.tofile(prefix+'.mw.f32'); col.tofile(prefix+'.col.f32'); pres.tofile(prefix+'.pres.u8')

def run(td,name,g0,entries_,gen_extra,ref_extra=()):
    nf=8; spec=os.path.join(td,name+'-spec'); os.makedirs(spec)
    json.dump(cam_spec,open(os.path.join(spec,'camera.json'),'w'))
    json.dump({'entries':entries_},open(os.path.join(spec,'intended-differences.json'),'w'))
    write_dump(os.path.join(td,name+'-gen'),list(range(g0,g0+nf)),
               [(cam,'CAMERA',np.ones(nf,np.uint8),intended[g0-1:g0-1+nf])]+list(gen_extra))
    rf=list(range(src[g0-1],src[g0+nf-2]+1)); rnf=len(rf); padded=[]
    for x in ref_extra:
        mm=np.concatenate([x[3],np.tile(x[3][-1:],(rnf-nf,1,1))]) if rnf>nf else x[3][:rnf]
        padded.append((x[0],x[1],np.ones(rnf,np.uint8),mm))
    write_dump(os.path.join(td,name+'-ref'),rf,
               [(cam,'CAMERA',np.ones(rnf,np.uint8),np.tile(reference[0],(rnf,1,1)))]+padded)
    out=os.path.join(td,name+'.json')
    rc=CMP.main([os.path.join(td,name+'-gen'),'--ref',os.path.join(td,name+'-ref'),
                 '--out',out,'--spec',spec])
    p=json.load(open(out)); print(name,'rc',rc,p.get('failure_kinds'),p.get('input_malformed','')[:80])
    return rc,p

ident=np.tile(np.eye(3,4),(8,1,1)); ones=np.ones(8,np.uint8)
with tempfile.TemporaryDirectory() as td:
    drawn=[(d,'MESH',ones,ident) for d in dashes]
    run(td,'alpha0-dash',359,entries,[(d,'MESH',ones,ident,np.tile([1,1,1,0.],(8,1))) for d in dashes])
    run(td,'empty-type',359,entries,[(d,'EMPTY',ones,ident) for d in dashes])
    run(td,'kind-uppercase',359,[dict(e,kind='GEN_ONLY') if e.get('kind')=='gen_only' else e for e in entries],drawn)
    run(td,'dash-before-span',332,entries,drawn)  # axis0 span starts 340; judged 332-339
    run(td,'ref-draws-dash',359,entries,drawn,[(dashes[0],'MESH',ones,ident)])
    # rotation plants
    overlay=json.load(open('work/kit-text-facing/spec-overlay/intended-differences.json'))['entries']
    rot=[e for e in overlay if e.get('channel')=='rotation']
    merged=[e for e in entries if e.get('channel')!='rotation']+rot
    facing=np.zeros((8,3,4)); ref=np.zeros((8,3,4))
    for i,cm in enumerate(intended[81:89]):
        pos=cm[:,3]-2*cm[:,2]+0.5*cm[:,0]; z=cm[:,3]-pos; z/=np.linalg.norm(z)
        x=cm[:,0]-z*float(cm[:,0]@z); x/=np.linalg.norm(x)
        facing[i,:,0],facing[i,:,1],facing[i,:,2]=x,np.cross(z,x),z; facing[i,:,3]=pos
        ref[i,:,:3]=cm[:,:3]; ref[i,:,3]=pos
    refl=[('ID cutter','FONT',ones,ref)]
    for name,mod in [('roll80',lambda m: m.__setitem__((slice(None),slice(None),0),
                        m[:,:,0]*np.cos(np.radians(80))+m[:,:,1]*np.sin(np.radians(80))) or
                        m.__setitem__((slice(None),slice(None),1),
                        -facing[:,:,0]*np.sin(np.radians(80))+facing[:,:,1]*np.cos(np.radians(80)))),
                     ('shear',lambda m: m.__setitem__((slice(None),slice(None),0),m[:,:,0]+0.5*m[:,:,1])),
                     ('reflect-x',lambda m: m.__setitem__((slice(None),slice(None),0),-m[:,:,0]))]:
        m=facing.copy(); mod(m)
        run(td,'rot-'+name,82,merged,[('ID cutter','FONT',ones,m)],refl)
    run(td,'rot-colour',82,merged,[('ID cutter','FONT',ones,facing,np.tile([0.,1,1,1],(8,1)))],refl)
print('PROBE DONE')
