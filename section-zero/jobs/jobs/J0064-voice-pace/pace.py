import sys,subprocess,numpy as np
def load(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
for f,n in zip(sys.argv[1::2],sys.argv[2::2]):
    n=int(n);a=load(f);fr=320
    e=np.array([20*np.log10(np.sqrt(np.mean(a[i:i+fr]**2))+1e-9) for i in range(0,len(a)-fr,fr)])
    pk=e.max(); out=[]
    for th in (40,50):
        idx=np.where(e>pk-th)[0]; sp=(idx[-1]-idx[0]+1)*fr/16000
        # internal pauses >=0.15s
        v=(e>pk-th).astype(int)[idx[0]:idx[-1]+1]; runs=[];c=0
        for x in v:
            if x==0:c+=1
            else:
                if c*fr/16000>=0.15: runs.append(c*fr/16000)
                c=0
        out.append((sp,n/sp,sum(runs),n/(sp-sum(runs))))
    print(f"{f.split('/')[-1]:34s} words {n:2d} file {len(a)/16000:5.2f}  span40 {out[0][0]:.2f}s {out[0][1]:.2f} w/s (art {out[0][3]:.2f})  span50 {out[1][0]:.2f}s {out[1][1]:.2f} w/s pauses {out[1][2]:.2f}s art {out[1][3]:.2f}")
