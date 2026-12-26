import json,math,os
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender'); UB=os.path.join(ROOT,'unit3-build')
fill=json.load(open(os.path.join(UB,'spec-boats-map-fill.json'))); rows={b['boat']:b for b in fill['boats']}
d=json.load(open(os.path.join(UB,'dump/v6.json'))); keys=d['keys']; ki={k:i for i,k in enumerate(keys)}
mw=np.memmap(os.path.join(UB,'dump/v6.mw.f32'),dtype=np.float32,mode='r').reshape(4084,len(keys),12)
pres=np.memmap(os.path.join(UB,'dump/v6.pres.u8'),dtype=np.uint8,mode='r').reshape(4084,len(keys))
for name in rows:
    for pre in ('Map pin | ','Head | '):
        n=pre+name; bad=[]
        for f in np.where(pres[:,ki[n]]>0)[0]:
            m=np.asarray(mw[f,ki[n]],dtype=np.float64).reshape(3,4)
            dx,dy=m[0,3]-0.1,m[1,3]+0.58; r=math.hypot(dx,dy)
            if r>0.05:
                dev=abs((math.degrees(math.atan2(dy,dx))-rows[name]['angle_deg']+180)%360-180)
                if dev>0.01: bad.append((int(f+1),round(dev,3),round(r,3)))
        if bad: print(name,pre,'dev>0.01deg frames',len(bad),'first',bad[:3],'last',bad[-3:])
        else: print(name,pre,'angle holds all present frames r>0.05')
