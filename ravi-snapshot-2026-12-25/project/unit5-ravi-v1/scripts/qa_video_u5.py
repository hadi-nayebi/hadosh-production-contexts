import subprocess as sp, numpy as np, json, os
P=os.path.expanduser('~/workspace/projects/section-zero-blender/'); W=P+'unit5-ravi-v1/'
def dec(path, ss=None, n=None):
    a=['ffmpeg','-nostdin','-v','error']+(['-ss',ss] if ss else [])+['-i',path]+(['-frames:v',str(n)] if n else [])+['-vf','scale=160:90','-f','rawvideo','-pix_fmt','gray','-']
    return np.frombuffer(sp.run(a,capture_output=True).stdout,'u1').reshape(-1,90,160).astype(np.int16)
v=dec(W+'deliver/Unit-05-Ravi-v1.mp4')
c=dec(P+'cut16-build/out/Direction-Units-01-06-Cut-16.mp4', ss='%.4f'%(10157/30), n=3075)
# map v1 output frame -> source unit frame
src=[]
for f in range(1,3076):
    src.append(f)
    if f==821: src+= [821]*6
    if f==1439: src+= [1439]*4
assert len(src)==len(v)==3085, (len(src),len(v),len(c))
d=np.array([np.abs(v[i]-c[src[i]-1]).max() for i in range(3085)])
m=np.array([v[i].mean() for i in range(3085)])
changed=[(401,437),(458,486),(124,145),(628,670),(650,700),(1020,1070),(2430,2455),(2479,2512),(2533,2595),(2586,2645),(2640,2680)]
inch=lambda f:any(a<=f<=b for a,b in changed)
big=[(i+1,src[i],int(d[i])) for i in range(3085) if d[i]>40 and not inch(src[i])]
dup=[i+1 for i in range(1,3085) if np.abs(v[i]-v[i-1]).max()==0]
out=dict(frames=len(v),black_frames=int((m<8).sum()),mean_luma_v1=round(float(m.mean()),2),mean_luma_cut16=round(float(c.mean()),2),
 unexpected_big_diffs_outside_changed=big[:40],n_unexpected=len(big),
 max_diff_unchanged=int(max(d[i] for i in range(3085) if not inch(src[i]))),
 exact_duplicate_runs=len(dup), dup_frames_sample=dup[:60],
 last_frame_diff_vs_cut16=int(d[-1]))
json.dump(out,open(W+'deliver/QA-video.json','w'),indent=1); print(json.dumps(out))
