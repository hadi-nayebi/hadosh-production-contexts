import subprocess, numpy as np, json
V1='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4'
V2='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4'
W,H=1280,720; FS=W*H*3; TH=8
def grab(path,a,n):
    p=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{(a-1)/30+0.001:.4f}','-i',path,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    return np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W,3)
def lin(c): c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def Y(x): l=lin(np.asarray(x,np.float32)); return l[...,0]*0.2126+l[...,1]*0.7152+l[...,2]*0.0722
cr=lambda p,q:(max(p,q)+0.05)/(min(p,q)+0.05)
res={}
for name,a,b,word in [('glow',1498,1522,1508),('arrowheads',2888,2948,2893),('flash',2955,2985,2970),('shimmer',3920,3945,3932)]:
    r={'word_out':word,'frames':{}};best=None
    for s in range(a,b+1,12):
        n=min(12,b-s+1); A=grab(V1,s,n); B=grab(V2,s,n)
        for i in range(min(len(A),len(B))):
            fr=s+i; d=np.abs(B[i].astype(np.int16)-A[i].astype(np.int16)).max(-1); m=d>TH; c=int(m.sum())
            e={'n':c,'max':int(d.max()),'luma2':round(float(Y(B[i][::4,::4]).mean()),4),'luma1':round(float(Y(A[i][::4,::4]).mean()),4)}
            if c>10:
                ys,xs=np.nonzero(m); e['cx']=round(float(xs.mean()),1); e['bbox']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
                if best is None or c>best[0]:
                    x0,y0,x1,y1=e['bbox'];pad=10;sl=(slice(max(0,y0-pad),y1+pad),slice(max(0,x0-pad),x1+pad))
                    acc=B[i][m];old=A[i][m];bg=B[i][sl][~m[sl]]
                    La,Lo,Lb=[float(np.median(Y(x))) for x in (acc,old,bg)]
                    best=(c,dict(peak_frame=fr,acc_rgb=np.median(acc,0).tolist(),old_rgb=np.median(old,0).tolist(),bg_rgb=np.median(bg,0).tolist(),
                       c_acc_bg=round(cr(La,Lb),2),c_old_bg=round(cr(Lo,Lb),2),c_acc_old=round(cr(La,Lo),2)))
            r['frames'][fr]=e
    if best: r.update(best[1])
    res[name]=r
    print(name,{k:v for k,v in r.items() if k!='frames'})
    print('  ',[(f,e['n'],e['max'],e.get('cx')) for f,e in r['frames'].items()])
json.dump(res,open('pic2.json','w'),indent=1)
