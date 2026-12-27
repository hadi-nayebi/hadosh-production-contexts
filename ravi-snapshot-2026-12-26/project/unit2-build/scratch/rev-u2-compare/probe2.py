import json, os, sys
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import compare_gen_fix1 as C
DD=os.path.join(ROOT,'unit2-build/scratch/rev-u2-compare/dump')
h=json.load(open(os.path.join(DD,'gen.json')))
mw=np.memmap(os.path.join(DD,'gen.mw.f32'),dtype=np.float32,mode='r+').reshape(h['shapes']['mw.f32'])
col=np.memmap(os.path.join(DD,'gen.col.f32'),dtype=np.float32,mode='r+').reshape(h['shapes']['col.f32'])
ki={k:i for i,k in enumerate(h['keys'])}
def run(name):
    r=C.compare(DD)
    print(name, r['verdict'], 'n_fails', r['n_fails'],
          'required_bad', [(x['fix'],x['check']) for x in r['required'] if not x['ok']][:3],
          'fails', [(x.get('kind'),x.get('key'),x.get('frames'),x.get('detail')) for x in r['fails'][:4]], flush=True)
sets=C.intended_sets()
# label rescale undone at a present frame f200
lab='Ink | galleon'; i=ki[lab]; factor=sets['labels'][lab]
oldm=mw[199,i].copy(); m=mw[199,i].reshape(3,4); m[:,:3]/=factor; mw[199,i]=m.reshape(12); mw.flush(); run('REQUIRED label rescale undone f200'); mw[199,i]=oldm; mw.flush()
# pacing required missing: hide Line | Datum f17-40 by tiny scale => first present back to f41
k='Line | Datum'; i=ki[k]; old=mw[16:40,i].copy(); mm=mw[16:40,i].reshape(-1,3,4); mm[:,:,:3]*=1e-6; mw[16:40,i]=mm.reshape(-1,12); mw.flush(); run('REQUIRED pacing shift removed'); mw[16:40,i]=old; mw.flush()
# pacing colour wrong inside span
i=ki[k]; oldc=col[99,i].copy(); col[99,i]=[1,0,1,1]; col.flush(); run('PACING colour magenta f100'); col[99,i]=oldc; col.flush()
# flight landing wrong: shift owner at land frame
owner,(lo,hi,root)=sorted(sets['flights'].items())[0]; i=ki[owner]; old=float(mw[hi-1,i,3]); mw[hi-1,i,3]=old+0.5; mw.flush(); run('FLIGHT landing shift %s f%d'%(owner,hi)); mw[hi-1,i,3]=old; mw.flush()
# FA-J22 all absent f1697 by tiny scale
idx=[ki[n] for n in sets['fa_j22'] if n in ki]; old=mw[1696,idx].copy(); mm=mw[1696,idx].reshape(-1,3,4); mm[:,:,:3]*=1e-6; mw[1696,idx]=mm.reshape(-1,12); mw.flush(); run('REQUIRED FA-J22 absent f1697'); mw[1696,idx]=old; mw.flush()
print('restored')
