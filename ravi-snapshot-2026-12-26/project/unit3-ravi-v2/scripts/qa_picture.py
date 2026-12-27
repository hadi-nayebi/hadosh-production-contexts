import subprocess as sp, numpy as np, json
P='/home/hatch/workspace/projects/section-zero-blender/'
def dec(f): 
    r=sp.run(['ffmpeg','-v','error','-threads','2','-i',f,'-vf','scale=160:90:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=sp.PIPE,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,90,160).astype(np.int16)
a=dec(P+'unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4'); b=dec(P+'unit3-ravi-v2/deliver/Unit-03-Ravi-v2-PICTURE-ONLY.mp4')
d=np.abs(a-b).mean((1,2)); ch=[int(i)+1 for i in np.nonzero(d>0.6)[0]]
runs=[];
for f in ch:
    if runs and f==runs[-1][1]+1: runs[-1][1]=f
    else: runs.append([f,f])
step=np.abs(np.diff(b,axis=0)).mean((1,2)); stepa=np.abs(np.diff(a,axis=0)).mean((1,2))
res=dict(frames_v1=len(a),frames_v2=len(b),mean_luma_v1=round(float(a.mean()),3),mean_luma_v2=round(float(b.mean()),3),changed_runs_v2_frames=runs,max_diff_outside=round(float(np.delete(d,[f-1 for f in ch]).max()),3),
 new_big_steps=[int(i+1) for i in np.nonzero((step>8)&(stepa<=8))[0]])
json.dump(res,open(P+'unit3-ravi-v2/deliver/QA-picture.json','w'),indent=1); print(res)
