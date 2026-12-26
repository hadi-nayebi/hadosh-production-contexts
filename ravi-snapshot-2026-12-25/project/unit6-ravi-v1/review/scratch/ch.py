import numpy as np
exec(open('fm.py').read().split('res={}')[0])
rngs=[(48,103),(212,300),(454,476),(980,1004),(1034,1071),(1102,1134),(1240,1262),(1538,1560),(1910,1943),(2015,2039),(2246,2298)]
for a,b in rngs:
    ds=[(f,float(np.abs(V(mp(f))-C(f)).max()),float(np.abs(V(mp(f))-C(f)).mean())) for f in range(a,b+1)]
    big=[d for d in ds if d[1]>20]
    print(a,b,'max',max(d[1] for d in ds),'frames>20:',len(big), (big[0][0],big[-1][0]) if big else '')
