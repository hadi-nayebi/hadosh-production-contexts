"""Compare overlay-test renders (pos = with overlay, neg = Cut 16 renderer) with delivered Unit-03-Ravi-v2.mp4.
Movie range a-10..b+10 extracted once per range to a raw file (memmap), so memory stays small."""
import subprocess as sp, numpy as np, json, glob, os
M='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4'
FS=720*1280*3
def extract(p,first0,n,dst):
    if not os.path.exists(dst):
        sp.run(['ffmpeg','-v','error','-threads','1','-i',p,'-vf',f'select=between(n\\,{first0}\\,{first0+n-1})','-fps_mode','passthrough','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-y',dst],check=True)
    return np.memmap(dst,np.uint8,'r').reshape(-1,720,1280,3)
os.makedirs('/tmp/ovt',exist_ok=True); res={}
for kind in ('pos','neg'):
  for clip in sorted(glob.glob(f'{kind}/*.mp4')):
    tag=os.path.basename(clip)[:-4]; a,b=map(int,open(f'{kind}/{tag}.ranges').read().split())
    Mv=extract(M,a-11,b-a+21,f'/tmp/ovt/movie_{a}_{b}.raw')       # movie frames a-10..b+10 (1-based)
    Pv=extract(clip,0,b-a+1,f'/tmp/ovt/{kind}_{tag}.raw')
    for i,g in enumerate(range(a,b+1)):
        P=Pv[i].astype(np.int16); row={}
        for k in range(-10,11):
            row[k]=round(float(np.abs(P-Mv[i+10+k].astype(np.int16)).mean()),3)
        best=min(row,key=row.get)
        res[f'{kind}/{tag}/{g}']=dict(right=row[0],best_offset=best,best=row[best],minus10=row[-10],plus10=row[10])
        print(kind,tag,g,'right %.2f'%row[0],'best offset %+d (%.2f)'%(best,row[best]),'-10 %.2f +10 %.2f'%(row[-10],row[10]),flush=True)
json.dump(res,open('compare.json','w'),indent=1)
