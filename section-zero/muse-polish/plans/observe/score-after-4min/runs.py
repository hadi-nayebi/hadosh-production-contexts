import numpy as np, json, sys
sys.path.insert(0,'.'); from match import feats, ncc_scan, load
F=feats(load("cut")); S=feats(load("score")); fps=20
t0,t1,wl,st=[float(a) for a in sys.argv[1:5]]
rows=[]; t=t0
while t+wl<=t1:
    w=F[int(t*fps):int((t+wl)*fps)]; r=ncc_scan(w,S); k=int(np.argmax(r))
    rows.append((t,round(t-k/fps,2),float(r[k]))); t+=st
# runs of consistent offset (cut - score), tolerance 0.15 s
runs=[]; cur=None
for t,off,c in rows:
    if cur and abs(off-cur['off'])<=0.15: cur['end']=t+wl; cur['n']+=1; cur['c'].append(c)
    else:
        if cur: runs.append(cur)
        cur={'start':t,'end':t+wl,'off':off,'n':1,'c':[c]}
runs.append(cur)
good=[r for r in runs if r['n']>=3]
for r in good: print(f"cut {r['start']:7.1f}-{r['end']:7.1f}  score {r['start']-r['off']:7.1f}-{r['end']-r['off']:7.1f}  offset {r['off']:+8.2f}  n={r['n']:3d} ncc_med={np.median(r['c']):.2f}")
json.dump([{k:(v if k!='c' else float(np.median(v))) for k,v in r.items()} for r in good],open(sys.argv[5],"w"))
