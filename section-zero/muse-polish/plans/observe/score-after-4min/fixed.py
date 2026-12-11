import numpy as np, sys
sys.path.insert(0,'.'); from match import feats, load
F=feats(load("cut")); S=feats(load("score")); fps=20; W=60
def ncc(a,b):
    a=(a-a.mean(0))/(a.std(0)+1e-9); b=(b-b.mean(0))/(b.std(0)+1e-9); return float((a*b).mean())
offs=[0.0,0.2,-1.267,-2.9,-4.4,14.733,187.2,392.35,393.5,531.65]
rng=np.random.default_rng(1)
print("cut window | best fixed offset (ncc) | null p95 from 40 random offsets")
for t in range(236,736,6):
    w=F[t*fps:t*fps+W]
    res=[]
    for o in offs:
        s=int((t-o)*fps)
        if 0<=s and s+W<=len(S): res.append((ncc(w,S[s:s+W]),o))
    nulls=[]
    for _ in range(40):
        s=rng.integers(0,len(S)-W); nulls.append(ncc(w,S[s:s+W]))
    b=max(res) if res else (float('nan'),None)
    p95=np.percentile(nulls,95)
    print(f"{t:4d}  {b[1]!s:>7} {b[0]:.2f}  null95={p95:.2f} {'*' if b[0]>p95+0.15 else ''}")
