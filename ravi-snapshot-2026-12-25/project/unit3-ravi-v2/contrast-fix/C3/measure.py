import subprocess, numpy as np, json, sys
V1='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4'
V2='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4'
W,H=1280,720
def grab(path,a=None):
    cmd=['ffmpeg','-v','error','-threads','1']+(['-ss',f'{(a-1)/30+0.001:.4f}'] if a else [])+['-i',path,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.uint8).reshape(H,W,3).astype(np.int16)
def lin(c): c=np.asarray(c,np.float64)/255; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def Y(x): l=lin(x); return l[...,0]*0.2126+l[...,1]*0.7152+l[...,2]*0.0722
cr=lambda p,q:(max(p,q)+0.05)/(min(p,q)+0.05)
def lab(c):
    l=lin(c); M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]]); xyz=M@l/np.array([0.95047,1,1.08883])
    f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116); return np.array([116*f[1]-16,500*(f[0]-f[1]),200*(f[1]-f[2])])
new=grab(sys.argv[1]); A=grab(V1,3932); B=grab(V2,3932)
# accent mask from old v2 (cream band) — the same band pixels
m=np.abs(B-A).max(-1)>60
ys,xs=np.nonzero(m); pad=6; sl=(slice(ys.min()-pad,ys.max()+pad+1),slice(xs.min()-pad,xs.max()+pad+1))
# cream ring: pixels in bbox that are unchanged and bright (table)
box=A[sl]; ring=(np.abs(B[sl]-A[sl]).max(-1)<=8)&(Y(box)>0.6)
bg=np.median(box[ring],0); Lb=float(Y(bg))
def stat(img):
    c=np.median(img[m],0); return c.astype(int).tolist(), round(cr(float(np.median(Y(img[m]))),Lb),2)
rest,oldv2,newc=stat(A),stat(B),stat(new)
mn=np.abs(new-A).max(-1)>12
o={'scene_frame':3976,'output_frame':3932,'mask_px':int(m.sum()),'new_changed_px_vs_v1':int(mn.sum()),'cream_bg':bg.astype(int).tolist(),
 'rest_v1':{'rgb':rest[0],'ratio':rest[1]},'old_v2':{'rgb':oldv2[0],'ratio':oldv2[1]},'new':{'rgb':newc[0],'ratio':newc[1]},
 'deltaE76_new_vs_rest':round(float(np.linalg.norm(lab(newc[0])-lab(rest[0]))),1),
 'peak_px_new':np.median(new[m][np.argsort(-new[m][:,0])[:max(1,int(m.sum())//10)]],0).astype(int).tolist()}
print(json.dumps(o,indent=1)); json.dump(o,open('contrast.json','w'),indent=1)
import PIL.Image as I; I.fromarray(new.astype(np.uint8)).save('peak.png')
y0,y1,x0,x1=ys.min()-40,ys.max()+40,xs.min()-40,xs.max()+40
I.fromarray(np.concatenate([A[y0:y1,x0:x1],B[y0:y1,x0:x1],new[y0:y1,x0:x1]],1).astype(np.uint8)).resize(((x1-x0)*3*2,(y1-y0)*2)).save('/tmp/c3_cmp.png')
