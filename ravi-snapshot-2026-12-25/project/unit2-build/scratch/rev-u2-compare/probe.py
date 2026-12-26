import json, os, sys
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import compare_gen_fix1 as C
DD=os.path.join(ROOT,'unit2-build/scratch/rev-u2-compare/dump')
h=json.load(open(os.path.join(DD,'gen.json')))
mw=np.memmap(os.path.join(DD,'gen.mw.f32'),dtype=np.float32,mode='r+').reshape(h['shapes']['mw.f32'])
col=np.memmap(os.path.join(DD,'gen.col.f32'),dtype=np.float32,mode='r+').reshape(h['shapes']['col.f32'])
ch=np.memmap(os.path.join(DD,'gen.ch.f32'),dtype=np.float32,mode='r+').reshape(h['shapes']['ch.f32'])
ki={k:i for i,k in enumerate(h['keys'])}; ci={c:i for i,c in enumerate(h['channels'])}

def run(name):
    r=C.compare(DD)
    print(name, r['verdict'], 'n_fails', r['n_fails'],
          'required_bad', [(x['fix'],x['check']) for x in r['required'] if not x['ok']][:3],
          'fails', [(x.get('kind'),x.get('key'),x.get('frames'),x.get('why'),x.get('detail')) for x in r['fails'][:4]], flush=True)
    return r

# 1 shifted ordinary rendered object, one frame
k='Oiled floorboard'; i=ki[k]; old=float(mw[999,i,3]); mw[999,i,3]=old+0.5; mw.flush(); run('SHIFT +0.5 f1000 '+k); mw[999,i,3]=old; mw.flush()
# 2 wrong colour, one frame
oldc=col[999,i].copy(); col[999,i]=[1.0,0.0,1.0,1.0]; col.flush(); run('COLOUR magenta f1000 '+k); col[999,i]=oldc; col.flush()
# 3a missing required dissolve: control sz_fade flat 1 => opacity 0 through fade
sz='look|obj-prop|B016 | Walnut cover|["sz_fade"]|0'; j=ci[sz]; oldv=ch[1452:1469,j].copy(); ch[1452:1469,j]=1.0; ch.flush(); run('REQUIRED dissolve control flat'); ch[1452:1469,j]=oldv; ch.flush()
# 3b missing required label rescale: undo factor on Ink | galleon basis at f1000
sets=C.intended_sets(); lab='Ink | galleon'; i=ki[lab]; factor=sets['labels'][lab]
oldm=mw[999,i].copy(); m=mw[999,i].reshape(3,4); m[:,:3]/=factor; mw[999,i]=m.reshape(12); mw.flush(); run('REQUIRED label rescale undone f1000'); mw[999,i]=oldm; mw.flush()
# 4 fade member wrong alpha + wrong member sz_fade, control correct
mem='Walnut | roll'; i=ki[mem]; print('member colour f1460 before', col[1459,i].tolist())
oldc=col[1459,i].copy(); col[1459,i,3]=0.0; col.flush()
msz='look|obj-prop|%s|["sz_fade"]|0'%mem
if msz in ci:
    j=ci[msz]; oldv=float(ch[1459,j]); ch[1459,j]=1.0; ch.flush(); print('member sz_fade f1460',oldv,'->1.0')
else:
    j=None; print('member sz_fade channel absent', [c for c in h['channels'] if mem in c])
run('FADE MEMBER alpha0+sz_fade1 f1460')
col[1459,i]=oldc; col.flush()
if j is not None: ch[1459,j]=oldv; ch.flush()
# 5 pacing-subtree object wrong pose inside allowed span
for k in ['Line | Datum','Registration | 2','Porcelain pin']:
    i=ki[k]; print(k,'pres f100', int(np.memmap(os.path.join(DD,'gen.pres.u8'),dtype=np.uint8,mode='r').reshape(h['shapes']['pres.u8'])[99,i]))
k='Line | Datum'; i=ki[k]; old=float(mw[99,i,3]); mw[99,i,3]=old+0.5; mw.flush(); run('PACING object shift +0.5 f100 '+k); mw[99,i,3]=old; mw.flush()
print('restored')
