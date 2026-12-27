import sys,os,json
import numpy as np
P=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0,P+"/unit3-build")
from check_label_inframe import load_dump
u2=load_dump(P+"/unit2-build/dump","gen")
keys=u2["keys"];types=u2["types"]
fonts=[k for k in keys if types.get(k)=="FONT"]
print(len(fonts),"fonts")
for n in fonts:
    j=keys.index(n); m=np.asarray(u2["mw"][:,j],float); p=np.asarray(u2["pres"][:,j])
    fr=np.where(p==1)[0]
    if not len(fr): continue
    sc=np.linalg.norm(m[fr,:,0],axis=1)
    full=fr[sc>=0.95*sc.max()]
    print(f"{n!r:40s} pres {fr.min()+1}-{fr.max()+1} n={len(fr)} scale {sc.min():.4f}-{sc.max():.4f} full n={len(full)} {full.min()+1 if len(full) else None}-{full.max()+1 if len(full) else None}")
