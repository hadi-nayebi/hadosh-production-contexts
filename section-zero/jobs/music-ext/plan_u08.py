import numpy as np, itertools, json
S=np.load('bars_S.npy')
def seam(a,b):
    s=[]
    if b<S.shape[0]: s.append(S[a-1,b])
    if a>=2: s.append(S[a-2,b-1])
    return float(np.mean(s))
best=[]
# U08: start with bars 1..L1 (workshop opening, L1>=8), then at most one more phrase segment [a,b], then ending bar 69.
for N in (12,13):
  for L1 in range(8,N+1):
    rest=N-L1
    if rest==0:
        best.append((1-seam(69,L1)+(0 if L1%4==0 else .6), N, [[1,L1]])); continue
    for a in range(1,69):
        b=a+rest-1
        if b>68: continue
        c=(1-seam(a,L1))+(0 if (a%4==1 and L1%4==0) else .6)+(1-seam(69,b))+(0 if b%4==0 else .6)+.25
        best.append((c,N,[[1,L1],[a,b]]))
best.sort(key=lambda r:r[0])
for r in best[:8]: print(round(r[0],3), r[1], r[2])
