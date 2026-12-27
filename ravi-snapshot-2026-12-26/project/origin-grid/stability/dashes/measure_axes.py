import json,sys,numpy as np
sys.path.insert(0,'.'); from dashmath import *
B='/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/'
for u,f0,f1 in (('u5',3077,3236),('u6',329,1348)):
    d=json.load(open(B+'checks-baseline/fd-%s.json'%u))
    g=[v for k,v in sorted(d['grids']['Origin grid'].items(),key=lambda x:int(x[0])) if v][0]; O=np.array(g['origin'])
    key=max(k for k in d['arrows']['canoe'] if d['arrows']['canoe'][k] and f0<=int(k)<=f1) if u=='u5' else '1'
    L=np.median([np.linalg.norm(np.array(a[key]['tip'])-O) for a in d['arrows'].values() if a.get(key)])
    per=[]
    for k in [k for k in sorted(d['camera'],key=int) if f0<=int(k)<=f1]:
        ds=[];gs=[]
        for nm in ('ax','ay','az'):
            a=np.array(g[nm]);a/=np.linalg.norm(a)
            for sg in (1,-1):
                s,S,z,t=screen_arc(O,O+sg*a*1.5*L,d['camera'][k],n=4096)
                m=np.mod(t*10-(.5-.275),1.0)<.55
                for kd,Lr,cl,end in runs(m,s,S,z):
                    if cl or end: continue
                    (ds if kd=='dash' else gs).append(Lr)
        if ds: per.append((int(k),np.median(ds),np.median(gs)))
    per=np.array(per); print(u,'L=%.3f'%L,'dash med %.1f (%.1f-%.1f) gap med %.1f (%.1f-%.1f)'%(np.median(per[:,1]),per[:,1].min(),per[:,1].max(),np.median(per[:,2]),per[:,2].min(),per[:,2].max()))
    print('  at first frame f%d: dash %.1f gap %.1f; last f%d dash %.1f gap %.1f'%(per[0,0],per[0,1],per[0,2],per[-1,0],per[-1,1],per[-1,2]))
