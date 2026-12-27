#!/usr/bin/env python3
"""REV-U6-AXIS-DASH-4 unseen plants: negative/NaN/inf alpha, alpha-0
undrawn, live gen_only census. Run from project root."""
import json, os, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT); sys.path.insert(0, 'unit6-build')
import compare_u6 as CMP
fails=[]
def ok(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else ' -- %r'%(x,)))
    if not c: fails.append(n)
entries=json.load(open('unit6-build/spec/intended-differences.json'))['entries']
gen=[e for e in entries if e.get('kind')=='gen_only']
print('census entries',len(entries),'gen_only',len(gen),
      [ (e['object'],e['span_gen']) for e in gen])
ok('census gen_only 3 Axis dash', len(gen)==3 and
   sorted(e['object'] for e in gen)==['Axis dash | axis-%d'%i for i in range(3)],gen)
dashes=['Axis dash | axis-%d'%i for i in range(3)]
cam_spec=json.load(open('unit6-build/spec/camera.json')); cam=cam_spec['object']
_,intended,reference=CMP.mf9_paths(cam_spec); src=CMP.gen2src(1319)
def write_dump(prefix,frames,extra):
    nf=len(frames); keys=[x[0] for x in extra]
    json.dump({'keys':keys,'types':{x[0]:x[1] for x in extra},
      'frames':[frames[0],frames[-1]],'n_frames':nf,
      'camera_key_exact':cam,'sha256_before':'probe'},open(prefix+'.json','w'))
    mw=np.zeros((nf,len(keys),3,4),np.float32); pres=np.zeros((nf,len(keys)),np.uint8)
    col=np.ones((nf,len(keys),4),np.float32)
    for i,x in enumerate(extra):
        pres[:,i]=x[2]; mw[:,i]=x[3]
        if len(x)>4: col[:,i,3]=x[4]
    mw.tofile(prefix+'.mw.f32'); col.tofile(prefix+'.col.f32'); pres.tofile(prefix+'.pres.u8')
def run(td,name,g0,extra):
    nf=8
    write_dump(os.path.join(td,name+'-gen'),list(range(g0,g0+nf)),
      [(cam,'CAMERA',np.ones(nf,np.uint8),intended[g0-1:g0-1+nf])]+list(extra))
    rf=list(range(src[g0-1],src[g0+nf-2]+1)); rnf=len(rf)
    write_dump(os.path.join(td,name+'-ref'),rf,
      [(cam,'CAMERA',np.ones(rnf,np.uint8),np.tile(reference[0],(rnf,1,1)))])
    out=os.path.join(td,name+'.proof.json')
    rc=CMP.main([os.path.join(td,name+'-gen'),'--ref',os.path.join(td,name+'-ref'),'--out',out])
    return rc,json.load(open(out))
ident8=np.tile(np.eye(3,4),(8,1,1))
with tempfile.TemporaryDirectory(prefix='rev-u6-axis-dash-4-') as td:
    for name,val,kinds in [
        ('neg',-0.5,{'gen-only-alpha':3}),
        ('nan',float('nan'),{'gen-only-alpha':3,'non-finite-gen':3}),
        ('inf',float('inf'),{'non-finite-gen':3})]:
        rc,p=run(td,name,359,[(d,'MESH',np.ones(8,np.uint8),ident8,val) for d in dashes])
        ok(f'unseen alpha {name} FAIL by name {kinds}',rc==1 and p['failure_kinds']==kinds,p.get('failures'))
    # alpha 0 but undrawn: undrawn only, no double-count alpha
    rc,p=run(td,'undrawn0',359,[(d,'MESH',np.zeros(8,np.uint8),ident8,0.0) for d in dashes])
    ok('alpha-0 undrawn FAIL gen-only-undrawn only',rc==1 and p['failure_kinds']=={'gen-only-undrawn':3},p.get('failures'))
    # drawn alpha-0 at 340-347: axis-0 in span (340) alpha FAIL;
    # axis-1/2 pre-span (349/359) drawn FAIL drawn-in-gen-not-in-ref
    rc,p=run(td,'prespan',340,[(d,'MESH',np.ones(8,np.uint8),ident8,0.0) for d in dashes])
    ok('pre-span drawn alpha-0 not exempt',rc==1 and
       p['failure_kinds'].get('gen-only-alpha')==1 and
       p['failure_kinds'].get('drawn-in-gen-not-in-ref')==2,p.get('failures'))
print('PROBE','PASS' if not fails else 'FAIL %r'%fails)
sys.exit(1 if fails else 0)
