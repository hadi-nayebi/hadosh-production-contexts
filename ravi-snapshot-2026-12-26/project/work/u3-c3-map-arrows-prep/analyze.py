import json, math
import numpy as np
h=json.load(open('unit3-build/dump/v6.json')); keys=h['keys']; idx={k:i for i,k in enumerate(keys)}
NF,NO=h['n_frames'],len(keys)
mw=np.memmap('unit3-build/dump/v6.mw.f32',dtype='<f4',mode='r').reshape(NF,NO,3,4)
pres=np.memmap('unit3-build/dump/v6.pres.u8',dtype='u1',mode='r').reshape(NF,NO)
def drawn(name,a=1,b=4084):
    i=idx[name]; m=np.asarray(mw[a-1:b,i],dtype=float)
    sc=np.linalg.norm(m[:,:,:3],axis=1).max(1)
    return (np.asarray(pres[a-1:b,i])==1)&(sc>1e-3)
def spans(mask,a=1):
    out=[]; s=None
    for i,v in enumerate(mask):
        if v and s is None: s=i
        if s is not None and (not v or i==len(mask)-1):
            e=i-1 if not v else i; out.append((s+a,e+a)); s=None
    return out
boats=[b['boat'] for b in json.load(open('unit3-build/spec/boats_map.json'))['boats']]
print('boat shaft/head drawn spans (full, and in 1301-2188)')
for n,b in enumerate(boats):
    hn='Arrowhead.%03d'%(n+2)
    print(b,hn,'shaft',spans(drawn('Shaft | '+b)),'head',spans(drawn(hn)),'headC3',spans(drawn(hn,1301,2188),1301))
# geometry at f2188: head origin, basis scales, shaft origin/axis/len; hub from sets
sets=json.load(open('unit3-build/spec/sets.json')); print('grid instance',sets['grid']['instance'])
bm={b['boat']:b for b in json.load(open('unit3-build/spec/boats_map.json'))['boats']}
ar={e['id']:e for e in json.load(open('unit3-build/spec/arrows.json'))['map_arrows']['items']}
for f in (1400,1600,2188,3000):
    print('frame',f)
    for n,b in enumerate(boats):
        hn='Arrowhead.%03d'%(n+2); H=np.asarray(mw[f-1,idx[hn]],float); S=np.asarray(mw[f-1,idx['Shaft | '+b]],float)
        hs=[round(float(np.linalg.norm(H[:,j])),5) for j in range(3)]
        print(' ',b,hn,'headorg',np.round(H[:,3],4),'headbasis',hs,'shaftorg',np.round(S[:,3],4),
              'shaftbasis',[round(float(np.linalg.norm(S[:,j])),5) for j in range(3)],
              'spec_len',ar[b]['length'],'angle',round(bm[b]['angle_deg'],2),'overlap',ar[b]['overlap'])
