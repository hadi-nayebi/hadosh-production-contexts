import numpy as np
SRC=[(0,0),(9.4,0),(9.4,10),(0,10)]
DST=[(302.94,244.81),(1113.59,245.02),(1220.02,620.04),(209.78,620.41)]
def fit(src,dst):
    A=[];b=[]
    for (x,y),(u,v) in zip(src,dst):
        A.append([x,y,1,0,0,0,-u*x,-u*y]);b.append(u)
        A.append([0,0,0,x,y,1,-v*x,-v*y]);b.append(v)
    h=np.linalg.solve(np.array(A),np.array(b)); return np.append(h,1).reshape(3,3)
H=fit(SRC,DST); Hi=np.linalg.inv(H)
def P(u,v):
    p=H@[u,v,1]; return p[0]/p[2],p[1]/p[2]
def Pinv(x,y):
    p=Hi@[x,y,1]; return p[0]/p[2],p[1]/p[2]
if __name__=='__main__':
    for v in range(11): print(v, [round(c,1) for c in P(0,v)], [round(c,1) for c in P(9.4,v)])
    for x in [258.22,365.84,473.42,580.96,688,795.92]: print('u at bottom x',x, round(Pinv(x,620.2)[0],3))
