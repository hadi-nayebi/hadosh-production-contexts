import numpy as np, json, sys
sys.path.insert(0,'.'); from match import feats, ncc_scan, load
sr=8000; x=load("cut"); fr=0.1
n=int(len(x)/(sr*fr)); db=20*np.log10(np.sqrt((x[:n*800].reshape(n,-1)**2).mean(1))+1e-9)
# music-only candidates: 2.5 s runs where every frame is between -52 and -30 dB and median < -36 (no speech)
L=25; wins=[]; i=0
while i+L<n:
    s=db[i:i+L]
    if s.max()<-30 and s.min()>-56 and np.median(s)<-36: wins.append(i*fr); i+=L
    else: i+=2
F=feats(x); S=feats(load("score")); fps=20
out=[]
for t in wins:
    w=F[int(t*fps):int((t+2.5)*fps)]; r=ncc_scan(w,S); k=int(np.argmax(r))
    out.append((round(t,1),round(k/fps,2),round(float(r[k]),3),round(float(np.median(db[int(t/fr):int(t/fr)+L])),1)))
json.dump(out,open("gaps_score.json","w"))
for o in out: print(*o)
