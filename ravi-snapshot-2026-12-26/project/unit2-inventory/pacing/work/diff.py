import subprocess, numpy as np, sys
def diffs(path, w=160, h=90):
    p=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',path,'-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True)
    a=np.frombuffer(p.stdout,np.uint8).reshape(-1,h,w).astype(np.int16)
    d=np.abs(np.diff(a,axis=0))
    return a.shape[0], d.mean(axis=(1,2)), (d>10).mean(axis=(1,2))
for name,path in [('u1','../../../unit1-final/Unit-01-Ravi-FINAL.mp4'),('u2','../../../unit2-final/Unit-02-FINAL.mp4')]:
    n,m,c=diffs(path); np.save(name+'-dmean.npy',m); np.save(name+'-dfrac.npy',c)
    print(name,n,'mean pct',np.percentile(m,[5,25,50,75,95]).round(3),'frac>10 pct',np.percentile(c,[5,25,50,75,95]).round(4))
