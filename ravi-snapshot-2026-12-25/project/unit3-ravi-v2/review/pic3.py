import subprocess, numpy as np, json
V1='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4'
V2='/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4'
W,H=1280,720
def grab(path,a,n):
    p=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{(a-1)/30+0.001:.4f}','-i',path,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    return np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W,3)
def lin(c): c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def Y(x): l=lin(np.asarray(x,np.float32)); return l[...,0]*0.2126+l[...,1]*0.7152+l[...,2]*0.0722
cr=lambda p,q:(max(p,q)+0.05)/(min(p,q)+0.05)
o={}
for name,a,n in [('glow',1504,10),('arrowheads',2896,12),('shimmer',3926,13)]:
    A=grab(V1,a,n);B=grab(V2,a,n);rows=[]
    for i in range(min(len(A),len(B))):
        d=np.abs(B[i].astype(np.int16)-A[i].astype(np.int16)).max(-1); m=d>60
        if m.sum()<5: rows.append([a+i,int(m.sum())]); continue
        ys,xs=np.nonzero(m); x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max()
        pad=6; sl=(slice(max(0,y0-pad),y1+pad+1),slice(max(0,x0-pad),x1+pad+1))
        ring=~(np.abs(B[i][sl].astype(np.int16)-A[i][sl].astype(np.int16)).max(-1)>8)
        bg=B[i][sl][ring]; La=float(np.median(Y(B[i][m]))); Lo=float(np.median(Y(A[i][m]))); Lb=float(np.median(Y(bg))) if len(bg) else float('nan')
        rows.append([a+i,int(m.sum()),[int(x0),int(y0),int(x1),int(y1)],round(float(xs.mean()),1),round(float(ys.mean()),1),np.median(B[i][m],0).astype(int).tolist(),np.median(A[i][m],0).astype(int).tolist(),np.median(bg,0).astype(int).tolist() if len(bg) else None,round(cr(La,Lb),2),round(cr(Lo,Lb),2)])
    o[name]=rows
    print(name); [print('  ',r) for r in rows]
json.dump(o,open('pic3.json','w'),indent=1)
