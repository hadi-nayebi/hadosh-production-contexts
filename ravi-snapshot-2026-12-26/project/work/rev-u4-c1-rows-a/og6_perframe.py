"""OG-6 margin with the camera of EACH frame (builder used the f300 camera for every pose). Live merged spec."""
import sys,os,json,numpy as np
sys.path.insert(0,'work/u4-c1-rows-a'); import rows_a_lib as L, check_rows_a as C
m,mw,pres,ch=L.dump()
i=L.obj(m,m['camera_key_exact']); M=np.asarray(mw[:680,i],float)
d=np.abs(M-M[299]).max(axis=(1,2)); print('camera frames differing from f300 in f1-680:', [int(x)+1 for x in np.nonzero(d>1e-5)[0]])
s=C.load_spec(); g=L.J(os.path.join(L.DUMP,'geom-v3.json'))['meshes']
st={(c['owner'],c['path'],c['index']):c['value'] for c in s['anim']['static']}
pi=L.obj(m,'B037 | Suspended XY')
hide=s['hide']['objects']
def shown(n,t):
    r=hide.get(n,{}).get('runs') if isinstance(hide.get(n),dict) else None
    return True if r is None else any(a<=t<=b for a,b in r)
worst=(1e9,None); outs=0
for t in range(76,681):
    ci,lens,sens=L.camera(m,mw,ch,t)
    Pm=L.m4(mw[t-1,pi]); Pinv=np.linalg.inv(Pm)
    for n in L.grid_lines(m):
        k=L.obj(m,n); rel=Pinv@L.m4(mw[t-1,k])
        if not (pres[t-1,k]>0 and np.linalg.norm(rel[:3,:3],axis=0).max()>1e-3 and shown(n,t)): continue
        b=g[n]['base']; lo,hi=np.array(b['bbox_min']),np.array(b['bbox_max']); ax=int(np.argmax(hi-lo))
        ds=np.array([st.get((n,'delta_scale',j),1.0) for j in range(3)]); dl=np.array([st.get((n,'delta_location',j),0.0) for j in range(3)])
        for e in (lo[ax],hi[ax]):
            p=np.zeros(3); p[ax]=e
            loc=rel[:3,:3]@(ds*p)+rel[:3,3]+dl; wp=Pm[:3,:3]@loc+Pm[:3,3]
            px,dep=L.project(ci,lens,sens,wp[None])
            mg=min(px[0,0]-L.SAFE_X,L.W-L.SAFE_X-px[0,0],px[0,1]-L.SAFE_Y,L.H-L.SAFE_Y-px[0,1])
            if mg<0: outs+=1
            if mg<worst[0]: worst=(mg,(n,t))
print('per-frame camera, hide runs honoured: worst margin %.2f px at %s, end-samples outside %d'%(worst[0],worst[1],outs))
