import json, os, re, sys
from collections import Counter
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ,"work/u4-occlusion-audit"))
import audit as A
meta=json.load(open(os.path.join(PROJ,"unit4-build/dump/v3.json")))
keys,types=meta["keys"],meta["types"]
roles={k:A.classify(k,types[k])[0] for k in keys}
print("census",dict(sorted(Counter(roles.values()).items())),"sum",len(keys))
# drawn counts per role
_,mw,pres,col,ch=A.load_dump(os.path.join(PROJ,"unit4-build/dump"),"v3")
drawn=A.drawn_mask(mw,pres,col)
for r in sorted(set(roles.values())):
    ks=[k for k in keys if roles[k]==r]
    d=[k for k in ks if drawn[:,keys.index(k)].any()]
    print(r,"keys",len(ks),"drawn-any",len(d))
# boat-name bearing keys not occluder/target
outside=[]
for k in keys:
    low=k.lower()
    if any(b in low for b in A.BOATS) and roles[k] in ("near-miss","other"):
        outside.append((k,types[k],roles[k],int(drawn[:,keys.index(k)].sum())))
print("boat-name keys near-miss/other count_outside",len(outside))
for x in outside: print(" outside",x)
# Model/Fleet/Tag/Card/Rim/Ink/Leader prefixes by role
for tok in ("Model","Fleet","Tag","Card","Rim","Ink","Leader","Grid","Parallel","Principal","division","notch","Spindle","Radial","Major"):
    c=Counter(roles[k] for k in keys if tok.lower() in k.lower())
    print("token",tok,dict(c))
# drawn near-miss/other MESH with boat/grid-ish tokens: potential occluders
pot=[(k,types[k],roles[k],int(drawn[:,keys.index(k)].sum())) for k in keys
     if roles[k] in ("near-miss","other") and types[k]=="MESH"
     and any(t in k.lower() for t in ("model","fleet","hull","boat","grid","parallel","principal","division","axis","notch","spindle","radial"))]
print("potential drawn mesh occluders unjudged",len([p for p in pot if p[3]>0]))
for p in pot:
    if p[3]>0: print(" pot",p)
# unseen plants through classify + episodes_for (live judge)
import numpy as np
for name,typ in [("Model | Canoe","MESH"),("Fleet | Speedboats","MESH"),("rim | canoe","MESH"),
                 ("Rim|canoe","MESH"),("Ink|canoe","FONT"),("Leader thread|canoe","MESH"),
                 ("B037 | Parallel to speed","MESH"),("Grid | speed","MESH"),("Tag | canoe","FONT")]:
    print("plant classify",name,typ,A.classify(name,typ))
def ep(trect,td,orect,od,opx=None,n=40):
    tr=np.tile(np.array(trect,float),(n,1)); orr=np.tile(np.array(orect,float),(n,1))
    px=np.tile(np.array(opx,float),(n,1,1)) if opx is not None else None
    rows,ref=A.episodes_for("T","target-card",tr,np.full(n,td),np.ones(n,bool),np.ones(n,bool),
                            "O","occluder-boat",orr,np.full(n,od),np.ones(n,bool),np.ones(n,bool),1,px)
    return rows,ref
print("live-judge FULL",ep((100,100,200,160),5,(90,90,210,170),3,[(90,90),(210,90),(210,170),(90,170)]))
print("live-judge behind",ep((100,100,200,160),3,(90,90,210,170),5,[(90,90),(210,90),(210,170),(90,170)]))
print("live-judge diagonal-line hull vs bbox",ep((100,100,200,160),5,(0,0,1280,720),3,[(0,700),(1280,0),(1280,10),(0,710)]))
print("live-judge NaN",ep((100,100,200,160),float('nan'),(90,90,210,170),3))
print("live-judge brief 29f FULL sustained flag",ep((100,100,200,160),5,(90,90,210,170),3,[(90,90),(210,90),(210,170),(90,170)],n=29))
