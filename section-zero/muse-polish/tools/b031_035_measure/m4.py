import cv2,numpy as np,json
res={}
for f in list(range(6258,6300))+list(range(6500,6600,2)):
    im=cv2.imread('cutpng/%05d.png'%f).astype(int)
    mn=im.min(2); sp=im.max(2)-mn
    m=((mn>220)&(sp<22)).astype(np.uint8)
    rows=np.nonzero(m.sum(1)>60)[0]; cols=np.nonzero(m.sum(0)>30)[0]
    r=[int(rows.min()),int(rows.max())] if len(rows) else None
    c=[int(cols.min()),int(cols.max())] if len(cols) else None
    res[f]=[c,r,int(m.sum())]
    print(f,c,r,int(m.sum()), im.mean().round(1))
json.dump(res,open('m/print_box.json','w'))
