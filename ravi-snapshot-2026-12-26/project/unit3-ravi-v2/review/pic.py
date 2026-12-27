import subprocess, numpy as np, json
V1='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4'
V2='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4'
W,H=1280,720; FS=W*H*3
def stream(path,a,b):
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',path,'-vf',f'trim=start_frame={a-1}:end_frame={b}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    for _ in range(b-a+1):
        buf=p.stdout.read(FS)
        if len(buf)<FS: break
        yield np.frombuffer(buf,np.uint8).reshape(H,W,3)
    p.kill()
def lin(c):
    c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def Y(rgb): l=lin(rgb.astype(np.float32)); return 0.2126*l[...,0]+0.7152*l[...,1]+0.0722*l[...,2]
cr=lambda p,q:(max(p,q)+0.05)/(min(p,q)+0.05)
res={}
for name,a,b,word in [('glow',1495,1530,1508),('arrowheads',2885,2950,2893),('flash',2945,3010,2970),('shimmer',3915,3950,3932)]:
    r={'range':[a,b],'word_out':word,'cnt':{},'luma_v2':{},'luma_v1':{},'cx':{}}
    best=(-1,None)
    for i,(f1,f2) in enumerate(zip(stream(V1,a,b),stream(V2,a,b))):
        fr=a+i; d=np.abs(f2.astype(np.int16)-f1.astype(np.int16)).max(-1); m=d>20; c=int(m.sum())
        r['cnt'][fr]=c; r['luma_v2'][fr]=round(float(Y(f2[::4,::4]).mean()),4); r['luma_v1'][fr]=round(float(Y(f1[::4,::4]).mean()),4)
        if c>20: ys,xs=np.nonzero(m); r['cx'][fr]=[round(float(xs.mean()),1),round(float(ys.mean()),1)]
        if c>best[0]:
            if c>0:
                ys,xs=np.nonzero(m); x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max(); pad=12
                sl=(slice(max(0,y0-pad),y1+pad),slice(max(0,x0-pad),x1+pad))
                acc=f2[m]; old=f1[m]; bg=f2[sl][~m[sl]]
                La,Lo,Lb=[float(np.median(Y(x))) for x in (acc,old,bg)]
                best=(c,dict(peak_frame=fr,bbox=[int(x0),int(y0),int(x1),int(y1)],acc_rgb=np.median(acc,0).tolist(),old_rgb=np.median(old,0).tolist(),bg_rgb=np.median(bg,0).tolist(),
                  contrast_accent_vs_bg=round(cr(La,Lb),2),contrast_old_vs_bg=round(cr(Lo,Lb),2),contrast_accent_vs_old=round(cr(La,Lo),2)))
            else: best=(c,None)
    if best[1]: r.update(best[1])
    ch=[f for f,c in r['cnt'].items() if c>50]; r['first_change']=min(ch) if ch else None; r['last_change']=max(ch) if ch else None
    res[name]=r
    print(name,{k:v for k,v in r.items() if k not in('cnt','luma_v2','luma_v1','cx')},flush=True)
json.dump(res,open('pic.json','w'),indent=1)
