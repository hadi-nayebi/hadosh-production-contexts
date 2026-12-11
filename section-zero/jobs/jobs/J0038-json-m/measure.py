import numpy as np, sys
from PIL import Image
from collections import deque
def load(f): return np.asarray(Image.open(f).convert('RGB')).astype(int)
def cream(a): r,g,b=a[...,0],a[...,1],a[...,2]; return (a.min(-1)>205)&(r-b>8)&(r-b<50)
def amber(a): r,g,b=a[...,0],a[...,1],a[...,2]; return (r>190)&(b<150)&(r-b>60)
def comp(m,seed,rad=40):
    sy,sx=seed; best=None
    for d in range(rad):
        ys,xs=np.nonzero(m[max(0,sy-d):sy+d+1,max(0,sx-d):sx+d+1])
        if len(ys): best=(ys[0]+max(0,sy-d),xs[0]+max(0,sx-d));break
    if best is None: return None
    seen=np.zeros_like(m); q=deque([best]); seen[best]=1; Y=[];X=[]
    while q:
        y,x=q.popleft(); Y.append(y);X.append(x)
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<m.shape[0] and 0<=nx<m.shape[1] and m[ny,nx] and not seen[ny,nx]: seen[ny,nx]=1;q.append((ny,nx))
    return min(X),max(X),min(Y),max(Y),len(X)
mode=sys.argv[1]
if mode=='mr':
    for f,seed in [(s.split(':')[0],tuple(map(int,s.split(':')[1].split(',')))) for s in sys.argv[2:]]:
        print(f,comp(cream(load(f)),seed))
if mode=='gaps':
    MR=(264,673,581,633)
    for f in sys.argv[2:]:
        a=load(f); c=cream(a); am=amber(a)
        ru=comp(c,(536,404)); sp=comp(c,(548,636),15) ; spa=comp(am,(548,636),15)
        s=sp if (sp and sp[4]>500 and sp[2]<560) else spa
        # axis: darkest column 676..720 over rows 585..630
        sub=a[585:630,676:730].sum(-1).mean(0); ax=676+int(np.argmin(sub))
        def gap(b): # separation between boxes
            dx=max(b[0]-MR[1],MR[0]-b[1],0)-1; dy=max(b[2]-MR[3],MR[2]-b[3],0)-1
            return (dx if dx>=0 else 0, dy if dy>=0 else 0)
        print(f,'runabout',ru[:4],gap(ru),'speedboat',s[:4] if s else None,gap(s) if s else None,'axis x',ax,'gap',ax-MR[1]-1, 'darkcol',sub.min().round())
