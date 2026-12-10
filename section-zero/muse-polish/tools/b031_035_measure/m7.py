import cv2,numpy as np,json
A='../push/section-zero/muse-polish/system/scenes/assets/opening/muse-derived/b021-025/standin/'
G=lambda f: cv2.cvtColor(cv2.imread('cutpng/%05d.png'%f),cv2.COLOR_BGR2GRAY)
def track(t,b,frames,pad=40,sub=True):
    h,w=t.shape; out=[]
    for f in frames:
        im=G(f); x0,y0=b[0]-pad,b[1]-pad; reg=im[y0:y0+h+2*pad,x0:x0+w+2*pad]
        r=cv2.matchTemplate(reg,t,cv2.TM_CCOEFF_NORMED); _,mx,_,ml=cv2.minMaxLoc(r)
        x,y=ml; dx=dy=0
        if sub and 0<x<r.shape[1]-1 and 0<y<r.shape[0]-1:
            a,b2,c=r[y,x-1],r[y,x],r[y,x+1]; dx=0.5*(a-c)/(a-2*b2+c) if (a-2*b2+c)!=0 else 0
            a,b2,c=r[y-1,x],r[y,x],r[y+1,x]; dy=0.5*(a-c)/(a-2*b2+c) if (a-2*b2+c)!=0 else 0
        out.append([f,round(float(x0+x+dx),2),round(float(y0+y+dy),2),round(float(mx),3)])
    return out
R={}
for nm,b in [('label-longer-history',(294,262)),('label-more-recent',(290,548))]:
    t=cv2.cvtColor(cv2.imread(A+nm+'.webp'),cv2.COLOR_BGR2GRAY)
    R[nm]=track(t,b,range(5811,5846))
t=G(6700)[531:566,558:716]
R['speed_chip']=track(t,(558,531),range(6990,7140),pad=80)
json.dump(R,open('m/m7.json','w'))
for k,v in R.items(): print(k,[tuple(r) for r in v if r[0]%3==0])
