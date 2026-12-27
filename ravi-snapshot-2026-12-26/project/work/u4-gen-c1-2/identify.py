import sys; sys.path.insert(0,'work/u4-gen-c1-2')
import numpy as np
from search_fast import prep
F,R,J,speed,pts = prep('Rim | houseboat')
for pn,px in pts:
    dx=np.maximum(np.maximum(R[:,0]-px[:,0],px[:,0]-R[:,2]),0.0)
    dy=np.maximum(np.maximum(R[:,1]-px[:,1],px[:,1]-R[:,3]),0.0)
    gap=np.hypot(dx,dy)
    depth=np.minimum(np.minimum(px[:,0]-R[:,0],R[:,2]-px[:,0]),np.minimum(px[:,1]-R[:,1],R[:,3]-px[:,1]))
    gap=np.where((dx==0)&(dy==0),-depth,gap)
    gap=np.where(~np.isnan(px[:,0]),gap,1e9)
    s=np.where(speed<=2.0,gap,1e9); m=np.where(speed>2.0,gap,1e9)
    print(pn,'settled',round(float(s.min()),1),'f%d'%F[s.argmin()],'moving',round(float(m.min()),1),'f%d'%F[m.argmin()])
