import numpy as np,glob,json
from PIL import Image
def load(f,s=(320,180)): return np.asarray(Image.open(f).convert('L').resize(s),dtype=np.float32)
res={}
# 5 fps: v16 0-120 (f5), v18 120-240 (g5): global luma steps
lum=[];idx=[]
for k in range(0,1201):
    f=f'work/f5/{k:05d}.jpg' if k<600 else f'work/g5/{k:05d}.jpg'
    try: a=load(f)
    except: continue
    lum.append(a.mean()); idx.append(k)
lum=np.array(lum); d=np.diff(lum)
steps=[(idx[i+1]/5,round(float(d[i]),2)) for i in range(len(d)) if abs(d[i])>2.5]
res['luma_steps_5fps']=steps
# 30fps 0-20s: one-frame pops = frame differs from both neighbours while neighbours agree
import os
fr=[f for f in sorted(glob.glob('work/f30/*.jpg')) if os.path.getsize(f)>2000]
F={int(f[-9:-4]):f for f in fr}
pops=[];jerk=[]
ks=sorted(F); prev=None
D=[]
for k in ks:
    if k-1 in F and k+1 in F:
        try: a,b,c=load(F[k-1]),load(F[k]),load(F[k+1])
        except Exception: continue
        ab=np.abs(b-a).mean(); bc=np.abs(c-b).mean(); ac=np.abs(c-a).mean()
        D.append((k,ab))
        if min(ab,bc)>1.0 and ac<0.5*min(ab,bc): pops.append((k,round(k/30,3),round(ab,2),round(bc,2),round(ac,2)))
res['pops_30fps_v16']=pops
# stop-start: diff drops to ~0 for 1-2 frames inside motion
st=[]
for i in range(2,len(D)-2):
    k,v=D[i]
    if D[i-1][0]==k-1 and D[i+1][0]==k+1 and v<0.15 and D[i-1][1]>0.8 and D[i+1][1]>0.8: st.append((k,round(k/30,3)))
res['stalls_30fps_v16']=st
res['f30_frames']=[min(ks),max(ks),len(ks)]
json.dump(res,open('defects/scan.json','w'),indent=0)
print(json.dumps(res)[:3000])
