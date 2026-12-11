# fit per-step screen homographies for a views layer (SIFT on RGB+alpha canvas, USAC_MAGSAC), sanity-checked;
# failed steps re-fit through a skip pair (i -> i+2) composed with the next step's inverse.
import sys,json,numpy as np,cv2
sys.path.insert(0,'system/capture'); import scene_include
d=scene_include.load('system/scenes/section-zero-b001-035.final.json')
f=json.load(open('system/scenes/section-zero/b021-025.json'))
nid=sys.argv[1]; out=sys.argv[2]; MAXD=float(sys.argv[3]) if len(sys.argv)>3 else 40
node=None
for slot in f['nodes'].values():
    for s in slot:
        for c in [s]+s.get('children',[]):
            if c['id']==nid: node=c
sift=cv2.SIFT_create(6000); bf=cv2.BFMatcher(); cl=cv2.createCLAHE(3,(8,8))
def load(v):
    im=cv2.imread('system/scenes/'+d['assets'][v[0]]['src'],cv2.IMREAD_UNCHANGED)
    x,y,w,h=v[1:5]
    im=cv2.resize(im,(int(round(w)),int(round(h))),interpolation=cv2.INTER_AREA)
    if im.shape[2]==4:
        a=im[:,:,3:4]/255.0; im=(im[:,:,:3]*a+128*(1-a)).astype(np.uint8)
    C=np.full((720,1280,3),128,np.uint8); x0,y0=int(round(x)),int(round(y))
    ys,xs=slice(max(0,y0),min(720,y0+im.shape[0])),slice(max(0,x0),min(1280,x0+im.shape[1]))
    C[ys,xs]=im[ys.start-y0:ys.stop-y0,xs.start-x0:xs.stop-x0]
    g=cl.apply(cv2.cvtColor(C,cv2.COLOR_BGR2GRAY)); k,ds=sift.detectAndCompute(g,None)
    return k,ds,(x0,y0,im.shape[1],im.shape[0]),g
F=[load(v) for v in node['views']]
bx=F[0][2]; gx,gy=np.meshgrid(np.linspace(bx[0]+0.1*bx[2],bx[0]+0.9*bx[2],8),np.linspace(bx[1]+0.1*bx[3],bx[1]+0.9*bx[3],6))
grid=np.float32(np.c_[gx.ravel(),gy.ravel()]).reshape(-1,1,2)
def fit(i,j):
    m=bf.knnMatch(F[i][1],F[j][1],k=2); good=[a for a,b in m if a.distance<0.8*b.distance and np.hypot(*(np.subtract(F[i][0][a.queryIdx].pt,F[j][0][a.trainIdx].pt)))<MAXD*(j-i)]
    if len(good)<12: return None,len(good),0
    A=np.float32([F[i][0][a.queryIdx].pt for a in good]); B=np.float32([F[j][0][a.trainIdx].pt for a in good])
    h,inl=cv2.findHomography(A,B,cv2.USAC_MAGSAC,1.5)
    if h is None: return None,len(good),0
    h=h/h[2,2]
    res=np.linalg.norm(cv2.perspectiveTransform(A[inl.ravel()>0].reshape(-1,1,2),h).reshape(-1,2)-B[inl.ravel()>0],axis=1)
    return h,int(inl.sum()),float(np.median(res))
def stp(h): return float(np.mean(np.linalg.norm(cv2.perspectiveTransform(grid,h)-grid,axis=2)))
H=[];info=[]
for i in range(len(F)-1):
    h,n,r=fit(i,i+1)
    H.append(h); info.append([i,n,r, stp(h) if h is not None else None])
# sanity: step > 4x median of neighbours or None -> refit via skip
st=[x[3] for x in info]
for i in range(len(H)):
    nb=[s for s in st[max(0,i-3):i]+st[i+1:i+4] if s is not None]
    med=float(np.median(nb)) if nb else 5
    if H[i] is None or st[i]>max(4*med,12):
        g0=cv2.GaussianBlur(F[i][3],(0,0),1.5).astype(np.float32); g1=cv2.GaussianBlur(F[i+1][3],(0,0),1.5).astype(np.float32)
        Wm=np.eye(3,dtype=np.float32)
        try:
            cc,Wm=cv2.findTransformECC(g0,g1,Wm,cv2.MOTION_HOMOGRAPHY,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-7),None,5)
            # ECC warp maps template(g0) coords -> input(g1) coords inverse-wise: findTransformECC returns W with g1(W x) ~ g0(x)
            Hn=Wm.astype(np.float64); Hn=Hn/Hn[2,2]
            H[i]=Hn; info[i]+=['ECC',float(cc),stp(Hn)]
        except cv2.error as e:
            info[i]+=['ECC failed',str(e)[:60]]
step=[stp(h) for h in H]
arc=np.concatenate([[0],np.cumsum(step)]); arc=arc/arc[-1]
json.dump({'node':nid,'method':'SIFT RGB(alpha on grey), matches limited to < MAXD px displacement per step (rejects the 180-degree self-similar tray match), USAC_MAGSAC 1.5 px; grid over the layer bbox','maxd':MAXD,'H':[[round(float(x),9) for x in h.ravel()] for h in H],'step_px':[round(s,3) for s in step],'arc':[round(float(a),6) for a in arc],'info':info},open(out,'w'),indent=1)
print(nid,'steps',[round(s,1) for s in step]); print('inliers/resid',[(x[1],round(x[2],2)) for x in info][:70]); print([x for x in info if len(x)>4])
