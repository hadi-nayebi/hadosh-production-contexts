# direct pose-0 -> pose-i screen homographies for a views layer (for a named warp: mats[i]); SIFT on alpha-on-grey canvases,
# USAC_MAGSAC; orientation-preserving fits only (rejects the tray's 180-degree self-similar match); chained through the
# best earlier anchor when the direct fit is weak.
import sys,json,numpy as np,cv2
sys.path.insert(0,'system/capture'); import scene_include
d=scene_include.load('system/scenes/section-zero-b001-035.final.json')
f=json.load(open('system/scenes/section-zero/b021-025.json'))
nid=sys.argv[1]; out=sys.argv[2]
node=[c for slot in f['nodes'].values() for s in slot for c in [s]+s.get('children',[]) if c['id']==nid][0]
sift=cv2.SIFT_create(8000); bf=cv2.BFMatcher(); cl=cv2.createCLAHE(3,(8,8))
def load(v):
    im=cv2.imread('system/scenes/'+d['assets'][v[0]]['src'],cv2.IMREAD_UNCHANGED); x,y,w,h=v[1:5]
    im=cv2.resize(im,(int(round(w)),int(round(h))),interpolation=cv2.INTER_AREA)
    if im.shape[2]==4: a=im[:,:,3:4]/255.0; im=(im[:,:,:3]*a+128*(1-a)).astype(np.uint8)
    C=np.full((720,1280,3),128,np.uint8); x0,y0=int(round(x)),int(round(y))
    ys,xs=slice(max(0,y0),min(720,y0+im.shape[0])),slice(max(0,x0),min(1280,x0+im.shape[1]))
    C[ys,xs]=im[ys.start-y0:ys.stop-y0,xs.start-x0:xs.stop-x0]
    return sift.detectAndCompute(cl.apply(cv2.cvtColor(C,cv2.COLOR_BGR2GRAY)),None)
F=[load(v) for v in node['views']]
def fit(i,j,pred=None,maxd=60):
    m=bf.knnMatch(F[i][1],F[j][1],k=2); A=[];B=[]
    for a,b in m:
        if a.distance>=0.8*b.distance: continue
        p=np.array(F[i][0][a.queryIdx].pt); q=np.array(F[j][0][a.trainIdx].pt)
        if pred is not None:
            pp=cv2.perspectiveTransform(p.reshape(1,1,2),pred).reshape(2)
            if np.hypot(*(pp-q))>maxd: continue
        A.append(p);B.append(q)
    if len(A)<12: return None,len(A)
    h,inl=cv2.findHomography(np.float32(A),np.float32(B),cv2.USAC_MAGSAC,1.5)
    if h is None or h[0,0]<=0 or h[1,1]<=0: return None,0
    return h/h[2,2],int(inl.sum())
steps=json.load(open(sys.argv[3]))['H']
chain=[np.eye(3)]
for h in steps: chain.append(np.array(h).reshape(3,3)@chain[-1])
mats=[np.eye(3)]; info=[]
for j in range(1,len(F)):
    best=None
    for i in sorted({0, max(0,j-20), max(0,j-10), j-1}):
        pred=chain[j]@np.linalg.inv(chain[i])
        h,n=fit(i,j,pred)
        if h is not None and (best is None or n>best[2]): best=(i,h,n)
    if best is None: best=(j-1,np.array(steps[j-1]).reshape(3,3),-1)
    i,h,n=best; mats.append(h@mats[i]); info.append([j,i,n])
gx,gy=np.meshgrid(np.linspace(300,1000,8),np.linspace(150,600,6)); grid=np.float32(np.c_[gx.ravel(),gy.ravel()]).reshape(-1,1,2).astype(np.float64)
dev=[float(np.max(np.linalg.norm(cv2.perspectiveTransform(grid,m)-cv2.perspectiveTransform(grid,c),axis=2))) for m,c in zip(mats,chain)]
mats=[m/m[2,2] for m in mats]
json.dump({'node':nid,'method':'direct/anchored SIFT fits pose0->pose i, predicted by the step chain (60 px gate)','mats':[[round(float(x),9) for x in m.ravel()] for m in mats],'info':info,'dev_vs_chain_px':[round(x,1) for x in dev]},open(out,'w'),indent=1)
print('anchors',[(a,b,c) for a,b,c in info][::6]); print('max dev vs chain',[round(x,1) for x in dev][::6])
