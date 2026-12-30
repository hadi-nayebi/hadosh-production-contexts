import numpy as np, r4data as D, sys
sys.path.insert(0,'r2')
import motion
B=np.array(motion.M['dwellings']['basis'])
cent=np.array(list(D.CENTERS.values()))
old=np.array([motion._dwelling_map()[1][k] for k in D.CENTERS])@B
T=np.zeros((3,3))
R=np.array([[.94552,-.325565,0],[.15285,.4439,.88299],[-.28745,-.8348,.46948]])
def coords(arr):
 v=arr@R.T
 return np.rint([640,360]+[1244,-1244]*v[:,:2]/(.202-v[:,2:])).astype(int)
AXES=np.array([-.028,-.018,.019])
XY=D.XY*AXES
XYZ=D.XYZ*AXES
# Constrain the display transform to the three outgoing steps of the
# original film. The two independent centroids fix two rows of the
# transform. A depth choice for the third keeps the palace in frame.
T[2]=[.006,.010,.032]
T[:2]=np.linalg.solve(cent[:2,:2],old[:2]-cent[:2,2:]*T[2])
FINAL=D.MATERIAL@T
assert np.max(abs(cent@T-old))<1.e-6

if __name__=='__main__':
 print(T,old)
 for n,a,b,c in zip(D.HOMES,coords(XY),coords(XYZ),coords(FINAL)):print(n,a,b,c)

