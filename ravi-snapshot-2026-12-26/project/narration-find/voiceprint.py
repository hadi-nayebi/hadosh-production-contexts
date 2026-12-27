import sys,subprocess,numpy as np
def load(f,ss=None,t=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+(['-t',str(t)] if t else [])+['-i',f,'-ac','1','-ar','16000','-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32)
def feats(x):
    fl=400;hop=160;n=(len(x)-fl)//hop
    fr=np.stack([x[i*hop:i*hop+fl] for i in range(n)])*np.hanning(fl)
    e=(fr**2).mean(1); keep=e>np.percentile(e,60)*0.3; keep&= e>1e-6
    fr=fr[keep]
    # f0 by autocorr
    f0=[]
    for w in fr[::3]:
        ac=np.correlate(w,w,'full')[fl-1:]; lo,hi=16000//300,16000//70
        i=lo+np.argmax(ac[lo:hi]); 
        if ac[i]>0.4*ac[0]: f0.append(16000/i)
    S=np.abs(np.fft.rfft(fr,512))**2
    # mel-ish log bands 40
    edges=np.geomspace(80,7600,41); fq=np.fft.rfftfreq(512,1/16000)
    B=np.stack([S[:,(fq>=edges[i])&(fq<edges[i+1])].sum(1) for i in range(40)],1)
    L=np.log(B+1e-10); c=np.fft.irfft(L,axis=1)[:,1:14] # cepstrum-ish
    return np.median(f0) if f0 else 0, c.mean(0), L.mean(0)
res={}
for f in sys.argv[1:]:
    p=f.split('@'); x=load(p[0],*( [float(p[1]),float(p[2])] if len(p)>1 else []))
    res[f]=feats(x)
names=list(res)
for n in names: print(f"{n.split('/')[-1]:40s} F0 {res[n][0]:.0f}")
print('cosine of spectral profile (mean-removed):')
for i in names:
    row=[]
    for j in names:
        a=res[i][2]-res[i][2].mean(); b=res[j][2]-res[j][2].mean()
        row.append(f"{a@b/np.linalg.norm(a)/np.linalg.norm(b):.2f}")
    print(f"{i.split('/')[-1][:28]:28s}",' '.join(row))
