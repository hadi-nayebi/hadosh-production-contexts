"""out = locked + (FIX1crop - FINALcrop) inside per-frame box, decoded from locked joined Units 1-2 v2 (yuv->rgb only for the delta region).
Works in YUV: decode locked frames as raw yuv420p, convert delta (rgb) to yuv and add, so untouched pixels keep their exact locked YUV."""
import json,os,sys,subprocess,numpy as np
from PIL import Image
A,B=int(sys.argv[1]),int(sys.argv[2]); fixd,find,src,start_idx,count,out=sys.argv[3:9]
start_idx=int(start_idx); count=int(count)  # GOP: locked frame index range [start_idx, start_idx+count)
W,H=1280,720
boxes=json.load(open(sys.argv[9])) if len(sys.argv)>9 else None
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'select=between(n\\,{start_idx}\\,{start_idx+count-1})','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=subprocess.PIPE)
enc=open(out,'wb')
fs=W*H*3//2; stats=[]
def rgb2yuv(r,g,b):  # BT.601 limited (ffmpeg default for yuv420p untagged)
    y=16+ (65.481*r+128.553*g+24.966*b)/255
    u=128+(-37.797*r-74.203*g+112.0*b)/255
    v=128+(112.0*r-93.786*g-18.214*b)/255
    return y,u,v
for k in range(count):
    buf=dec.stdout.read(fs); assert len(buf)==fs,(k,len(buf))
    fr=start_idx+k+1  # 1-based unit frame (joined index+1)
    lf=fr-OFFSET if (OFFSET:=int(os.environ.get('OFFSET','0'))) else fr
    if A<=lf<=B:
        p1=os.path.join(fixd,'%04d.png'%lf); p0=os.path.join(find,'%04d.png'%lf)
        if os.path.exists(p1) and os.path.exists(p0):
            a=np.asarray(Image.open(p1).convert('RGB')).astype(np.float64); b=np.asarray(Image.open(p0).convert('RGB')).astype(np.float64)
            d=a-b
            if np.abs(d).max()>0:
                Y=np.frombuffer(buf[:W*H],np.uint8).reshape(H,W).astype(np.float64)
                U=np.frombuffer(buf[W*H:W*H*5//4],np.uint8).reshape(H//2,W//2).astype(np.float64)
                V=np.frombuffer(buf[W*H*5//4:],np.uint8).reshape(H//2,W//2).astype(np.float64)
                dy=(65.481*d[...,0]+128.553*d[...,1]+24.966*d[...,2])/255
                du=(-37.797*d[...,0]-74.203*d[...,1]+112.0*d[...,2])/255
                dv=(112.0*d[...,0]-93.786*d[...,1]-18.214*d[...,2])/255
                ds=lambda x: x.reshape(H//2,2,W//2,2).mean((1,3))
                Y=np.clip(np.rint(Y+dy),16,235); U=np.clip(np.rint(U+ds(du)),16,240); V=np.clip(np.rint(V+ds(dv)),16,240)
                buf=Y.astype(np.uint8).tobytes()+U.astype(np.uint8).tobytes()+V.astype(np.uint8).tobytes()
                stats.append([lf,int((np.abs(d).max(2)>0).sum())])
        elif os.path.exists(p1) or os.path.exists(p0): raise SystemExit(f'only one render for frame {lf}')
        else: stats.append([lf,'nobox'])
    enc.write(buf)
enc.close(); dec.wait()
json.dump(stats,open(out+'.stats.json','w'))
print('composited',len(stats),'nobox',sum(1 for s in stats if s[1]=='nobox'))
