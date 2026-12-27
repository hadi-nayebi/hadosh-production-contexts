"""Per-update check after the batch render: per frame, mean abs diff of v2 segment vs v1 source (yuv420p luma+chroma)."""
import subprocess as sp, numpy as np, os, json
P=os.path.expanduser('~/workspace/projects/section-zero-blender/'); W=P+'unit3-ravi-v1/'; W2=P+'unit3-ravi-v2/'
FS=1280*720*3//2
segs=[]
for line in open(W+'scripts/render_full.sh'):
    p=line.split()
    if len(p)==4 and p[0][0]=='f' and p[1].isdigit(): segs.append((W+'work/seg/full/%s.mp4'%p[0],int(p[1]),int(p[2])))
def frames(f,i0,n):
    r=sp.run(['ffmpeg','-v','error','-i',f,'-vf','select=between(n\\,%d\\,%d)'%(i0,i0+n-1),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(n,FS)
def v1(a,b):
    f,s,e=[x for x in segs if x[1]<=a<=x[2]][0]; assert b<=e
    i0=a-s; n=b-a+1
    r=sp.run(['ffmpeg','-v','error','-threads','2','-ss','%.6f'%((i0-2)/30),'-i',f,'-vf','select=between(n\\,2\\,%d)'%(n+1),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(n,FS)
res={}
for name,a,b in [('s1',1508,1536),('s2',2905,3012),('s3',3958,3994)]:
    new=frames(W2+'work/seg/%s.mp4'%name,0,b-a+1); old=v1(a,b)
    d=np.abs(new.astype(np.int16)-old.astype(np.int16))
    res[name]={a+i:[round(float(d[i].mean()),3),int((d[i]>12).sum())] for i in range(b-a+1)}
json.dump(res,open(W2+'logs/seg_check.json','w'))
for k,v in res.items():
    print(k,' '.join('%d:%.2f/%d'%(f,m,c) for f,(m,c) in v.items()))
