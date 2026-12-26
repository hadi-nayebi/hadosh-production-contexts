import subprocess, numpy as np, json, sys
V1='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4'
V2='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4'
W,H=1280,720; peak=sys.argv[1]; OUT=int(sys.argv[2])
def grab(path,a=None):
    cmd=['ffmpeg','-v','error','-threads','1']+(['-ss',f'{(a-1)/30+0.001:.4f}'] if a else [])+['-i',path,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.uint8).reshape(H,W,3)
def lin(c): c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def Y(x): l=lin(np.asarray(x,np.float32)); return l[...,0]*0.2126+l[...,1]*0.7152+l[...,2]*0.0722
cr=lambda p,q:(max(p,q)+0.05)/(min(p,q)+0.05)
A=grab(V1,OUT); B2=grab(V2,OUT); N=grab(peak)
m=np.abs(B2.astype(np.int16)-A.astype(np.int16)).max(-1)>60   # same accent mask as review (v2 vs v1)
ys,xs=np.nonzero(m); pad=6; sl=(slice(ys.min()-pad,ys.max()+pad+1),slice(xs.min()-pad,xs.max()+pad+1))
ring=~(np.abs(B2[sl].astype(np.int16)-A[sl].astype(np.int16)).max(-1)>8); bg=B2[sl][ring]; Lb=float(np.median(Y(bg)))
# per head (split mask at x midpoint between the two clusters)
xmid=(xs.min()+xs.max())/2; o={"scene_frame":int(sys.argv[3]),"output_frame":OUT,"mask_px":int(m.sum()),"cream":np.median(bg,0).astype(int).tolist()}
for name,img in [("rest_v1",A),("old_v2",B2),("new_C2",N)]:
    o[name]={"colour":np.median(img[m],0).astype(int).tolist(),"ratio":round(cr(float(np.median(Y(img[m]))),Lb),2)}
    for side,sel in [("left",xs<xmid),("right",xs>=xmid)]:
        px=img[ys[sel],xs[sel]]; o[name][side]={"colour":np.median(px,0).astype(int).tolist(),"ratio":round(cr(float(np.median(Y(px))),Lb),2),"px":int(sel.sum())}
# outside-mask difference new vs old v2 (should be ~0)
d=np.abs(N.astype(np.int16)-B2.astype(np.int16)).max(-1); dil=m.copy()
for _ in range(4): dil=dil|np.roll(dil,1,0)|np.roll(dil,-1,0)|np.roll(dil,1,1)|np.roll(dil,-1,1)
o["outside_mask_px_diff_gt8"]=int((d[~dil]>8).sum())
json.dump(o,open('contrast.json','w'),indent=1); print(json.dumps(o))
from PIL import Image; Image.fromarray(N).save('peak.png')
