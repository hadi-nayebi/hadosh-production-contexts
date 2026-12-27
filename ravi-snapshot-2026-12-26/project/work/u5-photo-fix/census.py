import json, numpy as np, os
DD='unit5-build/dump/'
inv=json.load(open(DD+'dump-v7.json')); ev=json.load(open(DD+'v7.json'))
objs={o['name']:o for o in inv['objects']}
K=ev['keys']; NK=len(K); kidx={n:i for i,n in enumerate(K)}
mw=np.fromfile(DD+'v7.mw.f32',np.float32).reshape(3236,NK,3,4)
col=np.fromfile(DD+'v7.col.f32',np.float32).reshape(3236,NK,4)
pres=np.fromfile(DD+'v7.pres.u8',np.uint8).reshape(3236,NK)
wsc=np.linalg.norm(mw[:,:,:,:3],axis=2).max(axis=2)
old=(pres>0)&(wsc>1e-3)&(col[:,:,3]>0.01)
# corrected: shrink-to-zero floor is 1e-9; smallest real peak scale among Memory = 3.1e-4.
# world size = scale x geometry extent; extent unknown here, so test scale alone at 1e-5
# (4 orders above the absence floor, 1.5 below the smallest real peak).
new=(pres>0)&(wsc>1e-5)&(col[:,:,3]>0.01)
lay=json.load(open('unit5-build/spec/layout.json'))
not_drawn=set(lay['excluded']['not_drawn'])
flips=[n for n in objs if n in not_drawn and new[:,kidx[n]].any()]
print('not_drawn total',len(not_drawn),'flips under wsc>1e-5:',len(flips))
for n in sorted(flips):
    i=kidx[n]; v=new[:,i]
    runs=[];s=None
    for f,x in enumerate(v,1):
        if x and s is None:s=f
        if not x and s is not None:runs.append([s,f-1]);s=None
    if s is not None:runs.append([s,3236])
    print(n,'| mats',objs[n]['materials'],'| wsc max %.6g'%wsc[:,i].max(),'| alpha max %.3f'%col[:,i,3].max(),'| v7 vis runs',runs)
for n in sorted(objs):
    if n.startswith('Memory'):
        i=kidx[n]
        print('MEM',n,'old drawn',bool(old[:,i].any()),'new drawn',bool(new[:,i].any()),'wscmax %.6g'%wsc[:,i].max())

import re, collections
def fam(n): return re.split(r' \||\s•|\s[+−]\s|\s\d', n)[0].strip()
KIT=('Arc','Shaft','Head','Arrow base','Pin','Nucleus','Glow run','Common run','Mean','Tag')
c=collections.Counter(fam(n) for n in flips)
print('flips by family:',dict(c.most_common()))
nonkit=[n for n in flips if fam(n) not in KIT and not n.startswith(KIT)]
print('non-kit flips:',len(nonkit))
for n in sorted(nonkit): print(' NONKIT',n,objs[n]['materials'])
