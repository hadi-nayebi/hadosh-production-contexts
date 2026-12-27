# new delivered movie vs pre-leader movie: frame count, per-frame diff, seams (+-10 frames), audio hashes
import subprocess as sp, numpy as np, json, hashlib
D='/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/deliver/'
NEW=D+'Unit-06-Ravi-v1.mp4'; OLD=D+'Unit-06-Ravi-v1-pre-leader.mp4'; FS=1280*720
def pipe(p): return sp.Popen(['ffmpeg','-v','error','-threads','1','-i',p,'-f','rawvideo','-pix_fmt','gray','-'],stdout=sp.PIPE)
a,b=pipe(NEW),pipe(OLD); diff=[];step=[];bri=[];prev=None
while True:
    ra=a.stdout.read(FS); rb=b.stdout.read(FS)
    if len(ra)<FS or len(rb)<FS: assert len(ra)<FS and len(rb)<FS,'length mismatch'; break
    x=np.frombuffer(ra,np.uint8).astype(np.int16); y=np.frombuffer(rb,np.uint8).astype(np.int16)
    diff.append((float(np.abs(x-y).mean()),int(np.abs(x-y).max()))); bri.append(float(x.mean()))
    if prev is not None: step.append(float(np.abs(x-prev).mean()))
    prev=x
n=len(diff); ch=[i+1 for i,(m,mx) in enumerate(diff) if mx>0]
out=dict(frames=n, changed_first_last_count=[ch[0],ch[-1],len(ch)] if ch else None)
ins=range(1916,1950)   # output frames of the re-rendered 1910-1943 segment
out['inside_mean_diff']={i:round(diff[i-1][0],3) for i in ins}
out['outside_max_mean_diff']=round(max(diff[i][0] for i in range(n) if i+1 not in ins),3)
for s in (1916,1950):
    nb=[step[i-2] for i in range(s-10,s+11) if i!=s]; 
    out['seam_%d'%s]=dict(step=round(step[s-2],3),neighbours_median=round(float(np.median(nb)),3),neighbours_max=round(max(nb),3),
        bright_shift_vs_neighbours=round(abs((bri[s-1]-bri[s-2])-np.median([bri[i]-bri[i-1] for i in range(s-11,s+10) if i!=s-1])),3))
def ah(p): return hashlib.sha256(sp.run(['ffmpeg','-v','error','-i',p,'-map','0:a','-f','s16le','-'],capture_output=True,check=True).stdout).hexdigest()[:16]
out['audio']={f:ah(D+f) for f in ('Unit-06-Ravi-v1.mp4','Unit-06-Ravi-v1-musicA-compare.mp4')}
def vh(p): return hashlib.sha256(sp.run(['ffmpeg','-v','error','-i',p,'-map','0:v','-c','copy','-f','data','-'],capture_output=True,check=True).stdout).hexdigest()[:16]
out['video_stream_B_eq_A']=vh(NEW)==vh(D+'Unit-06-Ravi-v1-musicA-compare.mp4')
json.dump(out,open('verify.json','w'),indent=1); print(json.dumps(out))
