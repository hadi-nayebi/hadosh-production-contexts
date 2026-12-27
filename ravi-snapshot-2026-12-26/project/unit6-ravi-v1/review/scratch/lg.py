import numpy as np
exec(open('fm.py').read().split('res={}')[0])
# split mask into left/right halves via connected regions roughly: use x ranges from diff
from scipy import ndimage
for name,(a,b,ws) in {'U6-04':(44,106,(62,81)),'U6-07':(208,304,(233,278))}.items():
    fr=list(range(a,b+1))
    D=np.stack([np.abs(V(mp(f))-C(f)) for f in fr]).max(0); m=D>20
    lab,n=ndimage.label(ndimage.binary_dilation(m,iterations=4))
    sizes=ndimage.sum(m,lab,range(1,n+1)); big=[i+1 for i in np.argsort(sizes)[::-1][:2]]
    for L in big:
        mm=(lab==L)&m; ys,xs=np.where(mm)
        vv=[int((V(mp(f))[mm]>50).sum()) for f in fr]; cc=[int((C(f)[mm]>50).sum()) for f in fr]
        first=next(f for f,x in zip(fr,vv) if x>0); mx=max(vv); full=next(f for f,x in zip(fr,vv) if x>=0.9*mx)
        jumps=max(abs(vv[i+1]-vv[i]) for i in range(len(vv)-1))
        print(name,'region x',xs.min(),xs.max(),'y',ys.min(),ys.max(),'first',first,'~full(90%)',full,'max',mx,'max1fjump',jumps,'| series',[ (f,x) for f,x in zip(fr,vv) if first-1<=f<=full+3])
