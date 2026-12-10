import cv2,numpy as np,json,sys
O=np.array([687.95,489.2])
def C(n): return cv2.imread('cutpng/%05d.png'%n).astype(np.float32)
def samp(img,a,b,n=40):
    t=np.linspace(0,1,n); pts=a[None]+(b-a)[None]*t[:,None]
    return np.array([img[int(round(p[1])),int(round(p[0]))] for p in pts])
def prof(a,b,pre,post,f0,f1,step=1,show=True):
    a=np.array(a,float);b=np.array(b,float)
    P=samp(C(pre),a,b);Q=samp(C(post),a,b);D=Q-P;dd=(D*D).sum(1)
    rows=[]
    for f in range(f0,f1+1,step):
        F=samp(C(f),a,b); r=((F-P)*D).sum(1)/np.maximum(dd,200)
        rows.append((f,r))
        if show:
            s=''.join('#' if x>0.6 else ('+' if x>0.3 else '.') for x in r)
            print(f,s,round(float(np.median(r)),2))
    return rows
if __name__=='__main__':
    a=eval(sys.argv[1]);b=eval(sys.argv[2]);prof(a,b,*map(int,sys.argv[3:7]),step=int(sys.argv[7]) if len(sys.argv)>7 else 1)
