import numpy as np, json, math, sys
sys.argv=['x']
import tiltcam16b as T
P=json.load(open('poses.json'))['p']
X=T.TRAY_S[::3]
zr=X[:,2]; print('tray height range', zr.min(), zr.max(), 'n', len(X))
def H_fit(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst):
        A+= [[-x,-y,-1,0,0,0,u*x,u*y,u],[0,0,0,-x,-y,-1,v*x,v*y,v]]
    _,_,V=np.linalg.svd(np.array(A));return V[-1].reshape(3,3)
def apply(H,p):
    q=np.c_[p,np.ones(len(p))]@H.T; return q[:,:2]/q[:,2:]
def err(pk,p):
    Kk=T.K_of(pk);Kp=T.K_of(p)
    # fit homography on ALL tray verts (least-squares best warp, what a fitted warp would do)
    a=T.proj(Kk,X);b=T.proj(Kp,X);H=H_fit(a,b);return np.abs(apply(H,a)-b).max()
# dense target poses: 52 frames over tilt => sample p finely
ps=np.linspace(0,P[-1],200)
for N in [5,7,9,11,13,21,41]:
    keys=np.linspace(0,P[-1],N)
    e=max(err(keys[np.argmin(abs(keys-p))],p) for p in ps)
    print(N,'keys: max warp error px %.2f'%e)
# boats: points up to boat height ~ treat as tray verts lifted by h
