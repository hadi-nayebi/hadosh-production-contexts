import json, os, sys, shutil
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import compare_gen_fix1 as C
SRC=os.path.join(ROOT,'unit2-build/dump')
BASE=os.path.join(ROOT,'unit2-build/scratch/rev-u2-compare')
h=json.load(open(os.path.join(SRC,'gen.json')))

def variant(name, mutate_json=None, extra_channel=None):
    dd=os.path.join(BASE,name); os.makedirs(dd,exist_ok=True)
    for f in os.listdir(SRC):
        dst=os.path.join(dd,f)
        if os.path.lexists(dst): os.remove(dst)
        if f=='gen.json' or (extra_channel and f=='gen.ch.f32'): continue
        os.symlink(os.path.join(SRC,f),dst)
    hh=json.loads(json.dumps(h))
    if mutate_json: mutate_json(hh)
    if extra_channel:
        hh['channels']=hh['channels']+[extra_channel]
        hh['shapes']['ch.f32']=[hh['shapes']['ch.f32'][0],hh['shapes']['ch.f32'][1]+1]
        ch=np.memmap(os.path.join(SRC,'gen.ch.f32'),dtype=np.float32,mode='r').reshape(h['shapes']['ch.f32'])
        out=np.empty(tuple(hh['shapes']['ch.f32']),dtype=np.float32); out[:,:-1]=ch; out[:,-1]=np.nan
        out.tofile(os.path.join(dd,'gen.ch.f32'))
    json.dump(hh,open(os.path.join(dd,'gen.json'),'w'))
    r=C.compare(dd)
    print(name, r['verdict'],'n_fails',r['n_fails'],'fails',[(x.get('kind'),x.get('key'),x.get('why'),x.get('detail')) for x in r['fails'][:4]],'mapped_nonrendering',[x for x in r['mapped'].get('NON-RENDERING',{}).get('rows',[]) if 'probe' in str(x)],flush=True)

variant('unknown-channel', extra_channel='probe|extra')
def dup(hh):
    # duplicate an ordinary key name over a deleted/non-layout slot; map keeps last (correct) copy
    i=hh['keys'].index('Oiled floorboard')
    j=hh['keys'].index('Atelier • room')
    hh['keys'][j]='Oiled floorboard'; hh['types']['Oiled floorboard']='MESH'
    print('dup slots',j,i)
variant('duplicate-key', mutate_json=dup)
def prov(hh):
    for k in ['late_keys','unreadable','sha256_before','sha256_after']: hh.pop(k,None)
variant('provenance-missing', mutate_json=prov)
def prov2(hh):
    hh.pop('not_evaluated',None)
variant('provenance-no-not-evaluated', mutate_json=prov2)
