"""Each rendered segment's first and last frame are UNCHANGED frames (padding): compare them with the same frames of the
Cut 16 film (yuv420p) to prove the re-render matches the published picture (no tone step or shift at segment seams)."""
import subprocess as sp, numpy as np, json, os
P=os.path.expanduser('~/workspace/projects/section-zero-blender/'); W=P+'unit3-ravi-v1/'
FILM=P+'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'
def frame(f, idx, ss=None):
    cmd=['ffmpeg','-v','error']+(['-ss','%.5f'%((idx-2)/30)] if ss else [])+['-i',f,'-vf','select=eq(n\\,%d)'%(2 if ss else idx),'-fps_mode','passthrough','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
    return np.frombuffer(sp.run(cmd,stdout=sp.PIPE,check=True).stdout,np.uint8).reshape(720,1280,3).astype(float)
res=[]
for line in open(W+'scripts/render_segments.sh'):
    p=line.split()
    if len(p)==4 and p[0][0]=='r' and p[1].isdigit():
        n,a,b=p[0],int(p[1]),int(p[2]); seg=W+'work/seg/%s.mp4'%n
        if not os.path.exists(seg): continue
        for loc,i in ((a,0),(b,b-a)):
            x=frame(seg,i); y=frame(FILM,4104+loc-1,ss=True); d=np.abs(x-y)
            r=dict(seg=n,frame=loc,mean_abs=round(d.mean(),3),mean_signed=round((x-y).mean(),3),p99=float(np.percentile(d,99)),max=float(d.max()))
            res.append(r); print(r,flush=True)
json.dump(res,open(W+'logs/seam_check.json','w'),indent=1)
