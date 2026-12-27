import sys; sys.path.insert(0,'work/u4-gen-c1-2')
import numpy as np
from search_fast import prep
F,R,J,speed,pts = prep('Rim | houseboat')
def ramp_seg(f,f0=500,f1=530):
    if f<f0: return 0.0
    if f>=f1: return 1.0
    t=(f-f0)/(f1-f0); return t*t*(3-2*t)
for vec in [(0,-0.5,0.8),(0,-0.5,0),(0,0,0.8),(-0.5,-0.5,0.8),(0.5,-0.5,0.8)]:
    shift=np.einsum('aij,j->ai',J,np.array(vec))*np.array([ramp_seg(f) for f in F])[:,None]
    R2=R+np.hstack([shift,shift])
    print(vec,'rect f613',[round(x) for x in R2[612]],'f581',[round(x) for x in R2[580]])
    for pn,px in pts:
        dx=np.maximum(np.maximum(R2[:,0]-px[:,0],px[:,0]-R2[:,2]),0.0)
        dy=np.maximum(np.maximum(R2[:,1]-px[:,1],px[:,1]-R2[:,3]),0.0)
        gap=np.hypot(dx,dy)
        depth=np.minimum(np.minimum(px[:,0]-R2[:,0],R2[:,2]-px[:,0]),np.minimum(px[:,1]-R2[:,1],R2[:,3]-px[:,1]))
        gap=np.where((dx==0)&(dy==0),-depth,gap); gap=np.where(~np.isnan(px[:,0]),gap,1e9)
        s=np.where(speed<=2.0,gap,1e9)
        if s.min()<8: print('  ',pn,'settled',round(float(s.min()),1),'f%d'%F[s.argmin()])
