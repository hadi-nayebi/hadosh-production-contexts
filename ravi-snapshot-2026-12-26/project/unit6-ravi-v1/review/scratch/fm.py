import numpy as np, json
v=np.memmap('v1.gray',np.uint8,'r').reshape(-1,180,320).astype(np.float32) if False else np.memmap('v1.gray',np.uint8,'r').reshape(-1,180,320)
c=np.memmap('c16.gray',np.uint8,'r').reshape(-1,180,320)
def V(o): return v[o-1].astype(np.float32)          # out frame o (1-based)
def C(f): return c[f+1].astype(np.float32)          # Cut16 local F (1-based) assuming offset 2
def mp(f):  # orig->out
    if f<=365: return f
    if f<=1613: return f+17
    if f>=1625: return f+6
    return None
res={}
for f in [30,200,350,500,900,1300,1600,1700,2000,2200,2340]:
    o=mp(f); row={}
    for d in [-10,-1,0,1,10]:
        if 1<=f+d<=2340: row[d]=round(float(np.abs(V(o)-C(f+d)).mean()),3)
    row['bshift']=round(float(V(o).mean()-C(f).mean()),3)
    res[f]=row
print(json.dumps(res,indent=0))
