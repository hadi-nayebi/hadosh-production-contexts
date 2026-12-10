import cv2,numpy as np,json
C=lambda n: cv2.imread('cutpng/%05d.png'%n).astype(np.float32)
chips={'carrack':(796,259,115,35),'longship':(560,293,133,34),'trireme':(711,297,117,35),'galleon':(908,311,116,35),
'coracle':(308,313,113,35),'canoe':(490,357,98,35),'kayak':(349,363,95,35),'yacht':(954,517,90,35),'runabout':(332,519,142,35),
'speedboat':(558,531,158,35),'hovercraft':(932,563,154,35),'houseboat':(746,573,160,34)}
V=json.load(open('vessels.json'))
post=C(6520)
out={}
frames=list(range(5812,6240))
cache={}
def get(n):
    if n not in cache: cache[n]=C(n)
    return cache[n]
for k,(x,y,w,h) in chips.items():
    pre=get(5812 if k in('galleon','yacht','runabout','kayak','canoe') else 5842)
    if k not in('galleon','yacht','runabout','kayak','canoe'): pre=get(5842)
    P=pre[y:y+h,x:x+w].ravel(); Q=post[y:y+h,x:x+w].ravel(); D=Q-P
    s=[]
    for f in frames:
        F=get(f)[y:y+h,x:x+w].ravel()
        a=float(np.dot(F-P,D)/max(np.dot(D,D),1)); s.append((f,round(a,3)))
    out[k]=s
    on=[f for f,a in s if a>0.05]; full=[f for f,a in s if a>0.95]
    print(k, on[:1], full[:1])
json.dump(out,open('m/chip_opacity_a.json','w'))
