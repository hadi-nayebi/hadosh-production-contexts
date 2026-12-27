#!/usr/bin/env python3
"""REV-U6-AXIS-DASH-2 unseen/tightness plants against real consumers."""
import collections, json, os, sys, tempfile
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(ROOT)
sys.path.insert(0,'unit6-build'); sys.path.insert(0,'unit3-build')
import compare_u6 as CMP, check_screen_floors as C
entries=json.load(open('unit6-build/spec/intended-differences.json'))['entries']
kinds=collections.Counter(e.get('kind') for e in entries)
print('census kinds',dict(kinds),'entries',len(entries))
print('census axis',sum(e['kind']=='removed_v6/must_not_draw_gen' and e['object'].startswith('Axis ') and 'dash' not in e['object'] for e in entries),
      sum(e['kind']=='gen_only' for e in entries))
# classify census/unseen
for n in ['Axis dash | axis-0','Axis dash | axis-2','Axis dash|axis-0','axis dash | axis-0','Axis dash | ','Axis dashes | axis-0']:
    print('classify',repr(n),C.classify(n))
cam_spec=json.load(open('unit6-build/spec/camera.json')); cam=cam_spec['object']
_,intended,reference=CMP.mf9_paths(cam_spec); src=CMP.gen2src(380)
pieces=['Axis %d %d'%(j,i) for j in range(3) for i in range(-10,10)]
dashes=['Axis dash | axis-%d'%j for j in range(3)]
def dump(prefix,frames,keys,cam_mw,pres_map):
    n=len(frames); json.dump({'keys':keys,'types':{k:('CAMERA' if k==cam else 'MESH') for k in keys},'frames':[frames[0],frames[-1]],'n_frames':n,'camera_key_exact':cam,'sha256_before':'probe'},open(prefix+'.json','w'))
    mw=np.tile(np.eye(3,4,dtype=np.float32),(n,len(keys),1,1)); mw[:,0]=cam_mw; mw.tofile(prefix+'.mw.f32')
    np.ones((n,len(keys),4),np.float32).tofile(prefix+'.col.f32')
    pres=np.zeros((n,len(keys)),np.uint8); pres[:,0]=1
    for k,fr in pres_map.items():
        for f in fr:
            if frames[0]<=f<=frames[-1]: pres[f-frames[0],keys.index(k)]=1
    pres.tofile(prefix+'.pres.u8')
def run(td,name,ents,gen_keys=None,gen_pres=None,ref_keys=None,ref_pres=None):
    g0,g1=340,380; sd=os.path.join(td,name+'-spec'); os.makedirs(sd)
    json.dump(cam_spec,open(sd+'/camera.json','w')); json.dump({'entries':ents},open(sd+'/intended-differences.json','w'))
    gk=gen_keys if gen_keys is not None else [cam]+dashes
    spans=[340,349,359]
    gp=gen_pres if gen_pres is not None else {d:range(spans[i],381) for i,d in enumerate(dashes)}
    rk=ref_keys if ref_keys is not None else [cam]+pieces
    rf=list(range(src[g0-1],src[g1-1]+1))
    rp=ref_pres if ref_pres is not None else {p:rf for p in pieces}
    dump(os.path.join(td,name+'-gen'),list(range(g0,g1+1)),gk,intended[g0-1:g1].astype(np.float32),gp)
    dump(os.path.join(td,name+'-ref'),rf,rk,np.tile(reference[0],(len(rf),1,1)).astype(np.float32),rp)
    out=os.path.join(td,name+'.json'); rc=CMP.main([os.path.join(td,name+'-gen'),'--ref',os.path.join(td,name+'-ref'),'--out',out,'--spec',sd])
    p=json.load(open(out)); print(name,'rc',rc,p['verdict'],'judged',p.get('judged'),'fails',[(f['kind'],f['object']) for f in p.get('failures',[])][:6]); return rc,p
with tempfile.TemporaryDirectory() as td:
    run(td,'live',entries)
    # absent one gen_only line entirely (merge dropped it)
    run(td,'absent-dash',entries,gen_keys=[cam]+dashes[:2],gen_pres={d:range([340,349][i],381) for i,d in enumerate(dashes[:2])})
    # gen_only present but never drawn in span
    gp={d:range([340,349,359][i],381) for i,d in enumerate(dashes)}; gp[dashes[2]]=[]
    run(td,'undrawn-dash',entries,gen_pres=gp)
    # ref draws gen_only name in span
    rf=list(range(src[339],src[379]+1)); rp={p:rf for p in pieces}; rp[dashes[0]]=rf
    run(td,'ref-draws-dash',entries,ref_keys=[cam]+pieces+[dashes[0]],ref_pres=rp)
    # GEN draws a removed piece
    run(td,'gen-draws-removed',entries,gen_keys=[cam]+dashes+[pieces[0]],gen_pres={**{d:range([340,349,359][i],381) for i,d in enumerate(dashes)},pieces[0]:range(340,381)})
    # unseen kind spellings: mutate gen_only kind
    for label,kind in [('kind-trailing','gen_only '),('kind-not','not_gen_only'),('kind-upper','GEN_ONLY'),('kind-joined','genonly')]:
        ents=json.loads(json.dumps(entries))
        for e in ents:
            if e['kind']=='gen_only': e['kind']=kind
        run(td,label,ents)
    # duplicate/conflicting: gen_only object also removed (both kinds via separate entry)
    ents=json.loads(json.dumps(entries)); ents.append({'object':dashes[0],'kind':'removed_v6/must_not_draw_gen','channel':'presence','span_gen':[1,2323],'reason':'plant'})
    run(td,'conflict-removed-genonly',ents)
print('PROBE DONE')
