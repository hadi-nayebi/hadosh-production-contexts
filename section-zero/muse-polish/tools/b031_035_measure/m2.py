import cv2,numpy as np,json
V=json.load(open('vessels.json')); O=np.array([687.95,489.2])
C=lambda n: cv2.cvtColor(cv2.imread('cutpng/%05d.png'%n),cv2.COLOR_BGR2GRAY).astype(np.float32)
post=C(6520); pre=C(5842)
# refine pins: darkest 3x3 mean within 6px of registration
B=cv2.blur(post,(3,3))
pins={}
for k,v in V.items():
    if k=='cutter': continue
    x,y=v['pin']; xi,yi=int(round(x)),int(round(y))
    w=B[yi-6:yi+7,xi-6:xi+7]; j=np.unravel_index(np.argmin(w),w.shape)
    pins[k]=[xi-6+int(j[1]),yi-6+int(j[0])]
print(pins)
def samp(img,a,b,n=40):
    t=np.linspace(0,1,n); pts=a[None]+(b-a)[None]*t[:,None]
    return np.array([img[int(round(p[1])),int(round(p[0]))] for p in pts])
res={}
for k in ['longship','coracle','carrack','trireme','speedboat','houseboat','hovercraft']:
    p=np.array(pins[k],float); d=p-O; L=np.linalg.norm(d); u=d/L
    a=O+u*14; b=p-u*10
    # use min over a 3px perpendicular band to catch the thin line
    nrm=np.array([-u[1],u[0]])
    def band(img): return np.min(np.stack([samp(img,a+nrm*s,b+nrm*s) for s in (-1.5,-0.75,0,0.75,1.5)]),0)
    P=band(pre); Q=band(post)
    prof=[]
    for f in range(5842,5930):
        F=band(C(f)); r=(P-F)/np.maximum(P-Q,8)
        prof.append((f,[round(float(x),2) for x in r]))
    res[k]=prof
json.dump({'pins':pins,'prof':res},open('m/ray_prof.json','w'))
for k in res:
    print(k)
    for f,r in res[k]:
        s=''.join('#' if x>0.5 else ('+' if x>0.25 else '.') for x in r)
        if '#' in s or '+' in s: print(f,s)
