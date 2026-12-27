"""Independent review REV-U4-HOUSEBOAT-GLOW-NAN. Run from PROJ:
python3 work/rev-u4-houseboat-glow-nan/rev.py
Reads raw dump f32/json, v3 dump, live spec, builder spec-copy; plants on own copies in this dir."""
import collections, hashlib, json, math, os, shutil, sys
import numpy as np
PROJ='/home/hatch/workspace/projects/section-zero-blender'
W=os.path.join(PROJ,'work/rev-u4-houseboat-glow-nan')
GLOW='Map | houseboat | line | glow C6'; PLAIN='Map | houseboat | line'
def load(d,label):
    meta=json.load(open(f'{PROJ}/{d}/{label}.json'))
    ch=np.fromfile(f'{PROJ}/{d}/{label}.ch.f32',dtype=np.float32).reshape(meta['shapes']['ch.f32'])
    return meta,ch
# 1 census own recount, all channels + look subset, NaN and inf separately
for d,label in [('unit4-build/dump-gen-c02','gen'),('unit4-build/dump-gen-c02','v3'),('unit4-build/dump-gen-c01','gen')]:
    meta,ch=load(d,label); chans=meta['channels']
    look=[i for i,c in enumerate(chans) if c.startswith('look|')]
    bad=[]
    for i in look:
        n=int(np.isnan(ch[:,i]).sum()); inf=int(np.isinf(ch[:,i]).sum())
        if n or inf: bad.append((chans[i],n,inf))
    allnan=[chans[i] for i in range(len(chans)) if np.isnan(ch[:,i]).all()]
    print(d,label,'frames',meta['frames'],'rows',ch.shape[0],'channels',len(chans),'look',len(look),
          'look_nonfinite',len(bad),'all_channel_all_nan',len(allnan))
    for b in bad: print('  ',b)
    assert all(c.startswith('look|'+GLOW) for c in allnan) or label=='v3'
# 2 v3 assignment: every map arrow item vs v3 Shaft|<id> / head child of Head|<id>
v3=json.load(open(f'{PROJ}/unit4-build/dump/dump-v3.json'))
objs=v3['objects']
def mats(name=None,parent=None):
    return [(o['name'],o['materials']) for o in objs
            if (name is None or o['name']==name) and (parent is None or o.get('parent')==parent) and o['materials']]
print('v3 Shaft|houseboat',mats('Shaft | houseboat'))
print('v3 head children Head|houseboat',mats(parent='Head | houseboat'))
print('v3 glow users',[(o['name'],o.get('parent')) for o in objs if GLOW in o['materials']])
print('v3 plain users',[o['name'] for o in objs if PLAIN in o['materials']])
for nm in (GLOW,PLAIN):
    m=v3['materials'][nm]
    print('v3 material',nm,'users',m['users'],'blend',m['blend'],'node_types',m['nodes']['types'],'diffuse',m['diffuse'])
arr=json.load(open(f'{PROJ}/unit4-build/spec/arrows.json'))
mismatch=[]
for it in arr['map_arrows']['items']:
    bid=it['id']
    shaft=mats(f'Shaft | {bid}')
    head=mats(parent=f'Head | {bid}')
    spec_s=it['material']['shaft']; spec_h=it['material']['head']
    # speedboat shaft is a list (sheen segments) - compare as set vs v3 shaft objects if any
    print('arrow',bid,'spec_shaft',spec_s if isinstance(spec_s,str) else f'list{len(spec_s)}','spec_head',spec_h,
          'v3_shaft',shaft,'v3_head',head)
    if shaft and isinstance(spec_s,str) and shaft[0][1]!=[spec_s]: mismatch.append((bid,'shaft',spec_s,shaft))
    if head and head[0][1]!=[spec_h]: mismatch.append((bid,'head',spec_h,head))
print('arrow_material_mismatches_vs_v3 count_outside',len(mismatch),mismatch)
# 3 spec look census: all numeric leaves in params, plain vs glow param-by-param
lk=json.load(open(f'{PROJ}/unit4-build/spec/look.json')); params=lk['params']
def nums(x,path=''):
    if isinstance(x,bool): return
    if isinstance(x,(int,float)): yield path,x
    elif isinstance(x,dict):
        for k,v in x.items(): yield from nums(v,path+'/'+k)
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from nums(v,f'{path}[{i}]')
nonfinite=[(p['prop'],path,v) for p in params for path,v in nums(p) if not math.isfinite(v)]
print('spec_params',len(params),'unique_props',len({p["prop"] for p in params}),'nonfinite_numeric_leaves',len(nonfinite))
for owner in (PLAIN,GLOW):
    ps=[p for p in params if p['owner']==owner]
    print(owner,'params',len(ps),[(p['path'],p['index'],len(p['keys']),
          [(k['co'][0],round(k['co'][1],4)) for k in p['keys']]) for p in ps])
# plain vs glow: same (path,index) set? keys equal outside Bounce pulse frames?
def keymap(owner):
    return {(p['path'],p['index']):[(k['co'][0],k['co'][1]) for k in p['keys']] for p in params if p['owner']==owner}
pm,gm=keymap(PLAIN),keymap(GLOW)
print('plain_glow_param_keys_equal_set',set(pm)==set(gm))
for k in sorted(set(pm)|set(gm)):
    if pm.get(k)!=gm.get(k): print('  differing',k,'plain',pm.get(k),'glow',gm.get(k))
# anim rows for glow/plain
anim=json.load(open(f'{PROJ}/unit4-build/spec/anim.json'))
for sect in ('channels','static'):
    rows=[r for r in anim.get(sect,[]) if isinstance(r,dict) and r.get('owner') in (PLAIN,GLOW)]
    print('anim',sect,[(r.get('owner'),r.get('path'),r.get('owner_kind')) for r in rows])
# 4 spec-copy vs live: every JSON file, deep diff paths
live=f'{PROJ}/unit4-build/spec'; copy=f'{PROJ}/work/u4-houseboat-glow-nan/spec-copy'
def diff(a,b,path=''):
    if type(a)!=type(b): yield path,a,b; return
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b: yield path+'/'+k,a.get(k),b.get(k)
            else: yield from diff(a[k],b[k],path+'/'+k)
    elif isinstance(a,list):
        if len(a)!=len(b): yield path+f'[len {len(a)}!={len(b)}]',None,None
        for i,(x,y) in enumerate(zip(a,b)): yield from diff(x,y,f'{path}[{i}]')
    elif a!=b: yield path,a,b
for f in sorted(os.listdir(live)):
    if not f.endswith('.json'): continue
    a=json.load(open(os.path.join(live,f))); b=json.load(open(os.path.join(copy,f)))
    ds=list(diff(a,b))
    print('copy_vs_live',f,'diffs',len(ds),ds[:4])
for f in ('arrows.json','look.json'):
    print('live_sha',f,hashlib.sha256(open(os.path.join(live,f),'rb').read()).hexdigest())
# 5 scope mechanism plants on own copies: filled / unfilled / shaft-only / head-only / unseen spelling
sys.path.insert(0,os.path.join(PROJ,'kit')); import chunk_scope
def plant(name,shaft,head):
    dst=os.path.join(W,name)
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(live,dst,ignore=shutil.ignore_patterns('__pycache__','*.lock'))
    p=os.path.join(dst,'arrows.json'); a=json.load(open(p))
    it=[x for x in a['map_arrows']['items'] if x['id']=='houseboat'][0]
    it['material']={'shaft':shaft,'head':head}; json.dump(a,open(p,'w'),indent=1)
    out=os.path.join(W,name+'-scoped')
    if os.path.exists(out): shutil.rmtree(out)
    scoped,rep=chunk_scope.scope_spec(dst,681,1298,os.path.join(PROJ,'unit4-build/dump'),out_dir=out)
    look=json.load(open(os.path.join(scoped,'look.json')))
    glow=[q for q in look['params'] if q['owner']==GLOW]
    bad=[k for k,v in (('shaft',shaft),('head',head)) if v!=GLOW]
    print('plant',name,'shaft',shaft,'head',head,'refused_by_name',bad,
          'unbuilt_materials',rep['unbuilt_materials'],'scoped_look',len(look['params']),'glow_params',len(glow))
    return bad,rep,len(look['params']),len(glow)  # glow count
b,r,n,g=plant('p-filled',GLOW,GLOW); assert b==[] and r['unbuilt_materials']=={} and (n,g)==(553,6)
b,r,n,g=plant('p-unfilled',PLAIN,PLAIN); assert b==['shaft','head'] and GLOW in r['unbuilt_materials'] and (n,g)==(547,0)
b,r,n,g=plant('p-shaft-only',GLOW,PLAIN); assert b==['head']
b,r,n,g=plant('p-head-only',PLAIN,GLOW); assert b==['shaft']
# unseen spelling plant: glow name with underscore variant on both - scope must drop real glow, variant is a new unused name
b,r,n,g=plant('p-unseen-spelling','Map | houseboat | line | glow_C6','Map | houseboat | line | glow_C6')
print('unseen_spelling_outcome refused',b,'glow_dropped',GLOW in r['unbuilt_materials'],'scoped_look',n,'glow_params',g)
print('REV_SCRIPT PASS')
