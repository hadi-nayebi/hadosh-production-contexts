#!/usr/bin/env python3
import subprocess, json, os, hashlib
import numpy as np
ROOT=os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT=os.path.join(ROOT,"unit5-ravi-v2/review-v5b"); SCR=os.path.join(OUT,"scratch")
os.makedirs(SCR,exist_ok=True); os.makedirs(os.path.join(OUT,"frames"),exist_ok=True)
W,H=1280,720; FS=W*H
V5=f"{ROOT}/unit5-ravi-v2/deliver/Unit-05-Ravi-v5.mp4"
V5B=f"{ROOT}/unit5-ravi-v2/deliver/Unit-05-Ravi-v5b.mp4"
V3=f"{ROOT}/unit5-ravi-v2/deliver/Unit-05-Ravi-v3.mp4"

def stream_gray(path, frames=None):
    vf=[]
    if frames: vf=["-vf",f"select='between(n\\,{frames[0]-1}\\,{frames[1]-1})'","-fps_mode","vfr"]
    p=subprocess.Popen(["ffmpeg","-threads","1","-v","error","-i",path]+vf+["-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
    while True:
        buf=p.stdout.read(FS)
        if len(buf)<FS: break
        yield np.frombuffer(buf,dtype=np.uint8).reshape(H,W).copy()
    p.wait()

# pass1: v5 gray to memmap
mm=np.memmap(os.path.join(SCR,"v5.gray"),dtype=np.uint8,mode="w+",shape=(3095,H,W))
n=0
for fr in stream_gray(V5): mm[n]=fr; n+=1
mm.flush(); print("v5 frames",n,flush=True)

# pass2: v5b vs v5
stats=[]; b5b={}
for i,fr in enumerate(stream_gray(V5B),1):
    d=np.abs(fr.astype(np.int16)-mm[i-1].astype(np.int16))
    gt12=d>12
    ys,xs=np.nonzero(gt12)
    stats.append(dict(f=i,mean=round(float(d.mean()),4),max=int(d.max()),
        gt3=int((d>3).sum()),gt8=int((d>8).sum()),gt12=int(gt12.sum()),
        bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None))
    if 1640<=i<=1740: b5b[i]=fr
print("v5b frames",len(stats),flush=True)
np.save(os.path.join(SCR,"b5b.npy"),np.stack([b5b[i] for i in range(1640,1741)]))
json.dump(stats,open(os.path.join(SCR,"diff-stats.json"),"w"))

def summarize(lo,hi,label):
    s=[x for x in stats if lo<=x["f"]<=hi]
    worst=max(s,key=lambda x:x["gt12"]); worstmean=max(s,key=lambda x:x["mean"])
    print(label,f"frames {lo}-{hi} maxmean={worstmean['mean']}@f{worstmean['f']} "
          f"maxgt12={worst['gt12']}@f{worst['f']} maxpix={max(x['max'] for x in s)} "
          f"meangt12={np.mean([x['gt12'] for x in s]):.1f} meandiff={np.mean([x['mean'] for x in s]):.4f}")
summarize(1,537,"OUT-A"); summarize(707,1639,"OUT-B"); summarize(1741,3095,"OUT-C")
summarize(538,706,"PHOTO02"); summarize(1640,1740,"EVENTB")
out=[x for x in stats if not(538<=x["f"]<=706 or 1640<=x["f"]<=1740)]
print("OUTSIDE worst gt12",sorted(out,key=lambda x:-x["gt12"])[:5])
print("OUTSIDE worst mean",sorted(out,key=lambda x:-x["mean"])[:5])
print("PHOTO bbox union sample",[stats[f-1] for f in (538,575,615,630,651,680,706)])
print("B sample",[stats[f-1] for f in (1640,1647,1648,1680,1706,1726,1727,1740)])

# pass3: v3 B range (no-grid reference)
b3={}
for j,fr in enumerate(stream_gray(V3,(1640,1740))): b3[1640+j]=fr
print("v3 B frames",len(b3),flush=True)
np.save(os.path.join(SCR,"b3.npy"),np.stack([b3[i] for i in range(1640,1741)]))

def edges(new,ref):
    d=new.astype(np.int16)-ref.astype(np.int16)  # signed grid-added
    return dict(top=int(d[:2].max()),bottom=int(d[-2:].max()),left=int(d[:,:2].max()),right=int(d[:,-2:].max()),
                top_gt3=int((d[:2]>3).sum()),bot_gt3=int((d[-2:]>3).sum()),
                left_gt3=int((d[:,:2]>3).sum()),right_gt3=int((d[:,-2:]>3).sum()))
for name,get in [("v5-v3",lambda i:mm[i-1]),("v5b-v3",lambda i:b5b[i])]:
    rows={i:edges(get(i),b3[i]) for i in range(1640,1741)}
    mx={k:max((v[k],i) for i,v in rows.items()) for k in rows[1640]}
    print(name,"edge max over f1640-1740 (value,frame):",mx)
    for i in (1640,1680,1688,1700,1706,1712,1726,1740): print(" ",name,i,rows[i])

# grid extent in v5b (vs v3, >8) at key frames + ring extent
for i in (1680,1706,1726,1740):
    d=b5b[i].astype(np.int16)-b3[i].astype(np.int16)
    ys,xs=np.nonzero(d>8)
    print(f"v5b grid>8 f{i}: count={len(xs)} x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}" if len(xs) else f"f{i} none")
    d5=mm[i-1].astype(np.int16)-b3[i].astype(np.int16)
    ys,xs=np.nonzero(d5>8)
    print(f"v5  grid>8 f{i}: count={len(xs)} x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}" if len(xs) else f"f{i} none")
del mm
