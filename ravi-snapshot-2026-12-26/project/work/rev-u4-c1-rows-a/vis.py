import sys,os,json,numpy as np
sys.path.insert(0,'work/u4-c1-rows-a'); import rows_a_lib as L
m,mw,pres,ch=L.dump()
hide=json.load(open('unit4-build/spec/u4-hide-render.json'))['objects']
names=sys.argv[1:]
for n in names:
    i=m['keys'].index(n); M=np.asarray(mw[:680,i],dtype=float)
    s=np.linalg.norm(M[:,:3,:3],axis=0).max(0) if False else np.linalg.norm(M[:,:,:3],axis=1).min(1)
    big=np.nonzero(s>1e-3)[0]+1
    print(n,'| drawn(minscale>1e-3) C1 frames',len(big),(big[0],big[-1]) if len(big) else '', '| hide runs', hide.get(n,{}).get('runs') if isinstance(hide.get(n),dict) else hide.get(n))
