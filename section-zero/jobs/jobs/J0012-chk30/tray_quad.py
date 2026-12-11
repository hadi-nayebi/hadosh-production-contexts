import sys,json,numpy as np,cv2
sys.path.insert(0,'system/capture'); import scene_include
d=scene_include.load('system/scenes/section-zero-b001-035.final.json')
f=json.load(open('system/scenes/section-zero/b021-025.json'))
tilt=f['nodes']['in-two-numbers-1'][0]; node=[c for c in tilt['children'] if c['id']=='two-tray'][0]
quads=[]
for v in node['views']:
    im=cv2.imread('system/scenes/'+d['assets'][v[0]]['src'],cv2.IMREAD_UNCHANGED)
    x,y,w,h=v[1:5]; a=im[:,:,3]
    a=cv2.resize(a,(int(round(w)),int(round(h))),interpolation=cv2.INTER_AREA)
    _,m=cv2.threshold(a,127,255,cv2.THRESH_BINARY)
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)
    hull=cv2.convexHull(c); per=cv2.arcLength(hull,True)
    q=None
    for e in np.linspace(0.005,0.08,60):
        ap=cv2.approxPolyDP(hull,e*per,True)
        if len(ap)==4: q=ap.reshape(4,2).astype(np.float64); break
    q+= [x,y]
    # order: tl,tr,br,bl
    s=q.sum(1); df=q[:,1]-q[:,0]
    o=np.array([q[np.argmin(s)],q[np.argmin(df)],q[np.argmax(s)],q[np.argmax(df)]])
    quads.append(o)
quads=np.array(quads)
gx,gy=np.meshgrid(np.linspace(300,1000,8),np.linspace(150,600,6)); grid=np.float32(np.c_[gx.ravel(),gy.ravel()]).reshape(-1,1,2)
Hs=[];step=[]
for i in range(len(quads)-1):
    H=cv2.getPerspectiveTransform(np.float32(quads[i]),np.float32(quads[i+1])); H=H/H[2,2]
    Hs.append([round(float(x),9) for x in H.ravel()])
    step.append(float(np.mean(np.linalg.norm(cv2.perspectiveTransform(grid,H)-grid,axis=2))))
arc=np.concatenate([[0],np.cumsum(step)]); arc=arc/arc[-1]
json.dump({'node':'two-tray','method':'alpha-contour quad (tray rim corners) per still, H = perspective transform quad_i -> quad_i+1','quads':quads.round(2).tolist(),'H':Hs,'step_px':[round(s,3) for s in step],'arc':[round(float(a),6) for a in arc]},open(sys.argv[1],'w'),indent=1)
print('steps',[round(s,1) for s in step]); print(quads[0].round(1).tolist(), quads[-1].round(1).tolist())
