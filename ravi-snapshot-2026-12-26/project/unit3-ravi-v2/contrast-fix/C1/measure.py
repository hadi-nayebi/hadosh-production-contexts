import subprocess,numpy as np,json,sys
V1='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4'
V2='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4'
W,H=1280,720
def grab(path,a=None):
    c=['ffmpeg','-v','error','-threads','1']+(['-ss',f'{(a-1)/30+0.001:.4f}'] if a else [])+['-i',path,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.uint8).reshape(H,W,3)
def lin(c): c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def Y(x): l=lin(np.asarray(x,np.float32)); return l[...,0]*0.2126+l[...,1]*0.7152+l[...,2]*0.0722
cr=lambda p,q:(max(p,q)+0.05)/(min(p,q)+0.05)
A=grab(V1,1508);B=grab(V2,1508);N=grab(sys.argv[1])
m=np.abs(B.astype(int)-A.astype(int)).max(-1)>60
ys,xs=np.nonzero(m);pad=6;sl=(slice(ys.min()-pad,ys.max()+pad+1),slice(xs.min()-pad,xs.max()+pad+1))
ring=~(np.abs(B[sl].astype(int)-A[sl].astype(int)).max(-1)>8)
bg=np.median(A[sl][ring],0); Lb=float(Y(bg))
r={}
for k,I in [('rest_v1',A),('old_v2',B),('new',N)]:
    c=np.median(I[m],0); r[k]={'rgb':c.astype(int).tolist(),'ratio':round(cr(float(np.median(Y(I[m]))),Lb),2)}
r['cream_ring']=bg.astype(int).tolist(); r['mask_px']=int(m.sum())
r['other_px_changed_vs_v1_gt8']=int((np.abs(N.astype(int)-A.astype(int)).max(-1)>8)[~m].sum())
print(json.dumps(r)); json.dump(r,open('contrast.json','w'),indent=1)
