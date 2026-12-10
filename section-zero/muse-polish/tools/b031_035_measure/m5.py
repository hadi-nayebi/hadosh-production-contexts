import cv2,numpy as np,json
B0=cv2.imread('cutpng/06258.png').astype(np.float32)
B1=cv2.imread('cutpng/06600.png').astype(np.float32)
res={}
for f in list(range(6263,6300))+list(range(6540,6600)):
    F=cv2.imread('cutpng/%05d.png'%f).astype(np.float32)
    B=B0 if f<6400 else B1
    d=np.abs(F*(B.mean()/F.mean())-B).max(2)
    m=(d>45).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,st,c=cv2.connectedComponentsWithStats(m)
    if n<2: res[f]=None; print(f,None); continue
    i=1+np.argmax(st[1:,4]); x,y,w,h,a=st[i]
    res[f]=[int(x),int(y),int(w),int(h),int(a)]; print(f,res[f])
json.dump(res,open('m/print_cc.json','w'))
