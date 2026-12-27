import sys,json,numpy as np
sys.path.insert(0,'work/u4-c1-rows-b'); import dumpio
names=sys.argv[1].split(',')
for lab,dd in (('v3','unit4-build/dump'),('v5','unit4-build/dump-v5')):
  meta,idx,mw,pres,col,ch=dumpio.load('unit4-build/'+('dump' if lab=='v3' else 'dump-v5'),lab)
  for n in names:
    i=idx[n]; P=pres[:,i]; fr=np.nonzero(P)[0]+1
    print(lab,n,'drawn',(fr.min(),fr.max(),len(fr)) if len(fr) else None)
    prev=None
    for f in range(670,1300):
      m=np.array(mw[f-1,i]).round(4); 
      key=(tuple(m),int(P[f-1]))
      if key!=prev: 
        if f<760 or f%50==0 or True: pass
        print(' f',f,int(P[f-1]),m.tolist()) if (prev is None or f in range(680,800) and f%2==0 or f>1150) else None
      prev=key
