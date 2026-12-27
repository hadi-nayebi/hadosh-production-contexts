import subprocess, numpy as np, json
W,H=1280,720
def fr(p,i):
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',p,'-vf',f'select=eq(n\\,{i})','-fps_mode','passthrough','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(H,W,3).astype(np.int16)
P='/home/hatch/workspace/projects/section-zero-blender/'
v1=fr(P+'unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4',4083); v2=fr(P+'unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4',4083)
st=P+'unit3-ravi-v1/work/stitch/U2FINAL-U3v1-U4.mp4'
s_last=fr(st,2748+4083); s_u4=fr(st,2748+4084)
d=np.abs(v2-v1).max(-1); ys,xs=np.nonzero(d>30)
o={'v2_vs_v1_last': {'max':int(d.max()),'n_gt8':int((d>8).sum()),'n_gt30':int((d>30).sum()),'bbox':[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None},
 'stitch_v1last_vs_v1file':int(np.abs(s_last-v1).max(-1).mean()*1000)/1000,
 'u3v1_to_u4_step_mean':round(float(np.abs(s_u4-s_last).mean()),3),
 'u3v2_to_u4_step_mean':round(float(np.abs(s_u4-v2).mean()),3),
 'u3v2_to_u4_n_gt30':int((np.abs(s_u4-v2).max(-1)>30).sum()),'u3v1_to_u4_n_gt30':int((np.abs(s_u4-s_last).max(-1)>30).sum())}
if len(xs): o['v2_rgb_med']=np.median(v2[d>30],0).tolist(); o['v1_rgb_med']=np.median(v1[d>30],0).tolist()
print(o); json.dump(o,open('lastframe.json','w'))
