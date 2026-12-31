"""Household bearings in the inherited world. All coordinates are present at landing.
The membership check is in standard units. Calibration maps the three means
to the chapter's original exit directions, with depth free for readability.
"""
import numpy as np, r4data as D
from layout4 import old, B, R, motion
measure=np.array([[1/p if p else 0. for p in x[5:]]+[x[3]] for x in D._FIXTURE])
X=D.standardize(measure)*[1.,1.,-1.]
assert D.cluster(X)==D.PARTITION
members={k:[D.HOMES.index(n) for n in v] for k,v in D.GROUPS.items()}
means=np.array([X[v].mean(axis=0)for v in members.values()])
# The two independent centers must retain all three dot products.
# This fixes the scales for the three mutually perpendicular coordinates.
pairs=[(0,0),(0,1),(1,1)]
w=np.sqrt(np.linalg.solve([means[i]*means[j]for i,j in pairs],[old[i]@old[j]for i,j in pairs]))
u,_,vt=np.linalg.svd((means*w).T@old)
rot=u@vt
if np.linalg.det(rot)>0:
 u[:,-1]*=-1
 rot=u@vt
T6=w[:,None]*rot
assert np.allclose(rot@rot.T,np.eye(3))
local=X@T6
assert abs(means@T6-old).max()<1e-6 and np.linalg.matrix_rank(T6)==3
pos=motion.H+local@B.T
dest={k:pos[v].mean(axis=0)for k,v in members.items()}
def xy(m,theta=0,d=.22):
 a=np.deg2rad(theta);c=np.cos(a);s=np.sin(a)
 p=m@np.array([[c,-s,0],[s,c,0],[0,0,1]])@R.T
 return np.array([640,360])+p[:,:2]*[1244.44,-1244.44]/(d-p[:,2:])
if __name__=='__main__':
 print(w, T6)
 for i,n in enumerate(D.HOMES):print(n,*[xy(local,a)[i].round().astype(int)for a in [30,15,0,-10]])
