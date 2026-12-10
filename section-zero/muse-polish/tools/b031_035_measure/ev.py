import cv2,numpy as np
prev=None;out=[]
for f in range(5840,7150):
    im=cv2.resize(cv2.imread('cutpng/%05d.png'%f),(320,180),interpolation=cv2.INTER_AREA).astype(np.float32)
    if prev is not None:
        d=np.abs(im-prev).max(2)
        m=d>10
        if m.sum()>3:
            ys,xs=np.nonzero(m); out.append((f,int(m.sum()),int(xs.min()*4),int(ys.min()*4),int(xs.max()*4),int(ys.max()*4)))
    prev=im
for o in out: print(*o)
